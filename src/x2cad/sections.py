"""Work on an HP-GL/2 program one section at a time.

A CO comment starts a section, which runs to the next CO. A section's id is the `{#id}`
at the end of its comment, or else a slug of the comment. Either way, the id survives
moves and edits of the commands. Only an explicit id also survives a new title.
"""

import difflib
import re
from collections import Counter
from dataclasses import dataclass, field

from .coordinates import CONFIGURATION
from .errors import ConversionError
from .geometry import Frame
from .hpgl import ENCODING, commands, interpret_commands
from .labels import LABEL_COMMANDS
from .linetypes import LINE_COMMANDS
from .pens import PEN_COMMANDS

ID = re.compile(r"[a-z0-9][a-z0-9-]*")
_EXPLICIT = re.compile(r"\s*\{#([^}]*)\}$")
_QUOTED = re.compile(r'\s*"([^"]*)"')
# Commands that set state without moving or drawing. Stubs keep them so that the
# sections around them draw as they do in the whole program.
_STATE = (
    PEN_COMMANDS
    | CONFIGURATION
    | LINE_COMMANDS
    | (LABEL_COMMANDS - {"LB", "CP"})
    | {"IN", "DF", "DT", "FT"}
)
_SILENT = _STATE | {"CO", "PU"}  # Commands that never put ink on paper.


def check_id(value: str) -> str:
    if not isinstance(value, str) or not ID.fullmatch(value) or value.isdigit():
        raise ConversionError(
            f"Invalid section id {value!r}: use lowercase letters, digits and hyphens, "
            "starting with a letter or digit, and not only digits"
        )
    return value


def implicit_id(title: str) -> str:
    """Slug the title as Markdown does for heading anchors."""
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug if slug and not slug.isdigit() else f"section-{slug}".rstrip("-")


def split_comment(comment: str) -> tuple[str, str | None]:
    """Return the title and the explicit id of a CO comment."""
    match = _EXPLICIT.search(comment)
    return (comment[: match.start()], check_id(match[1])) if match else (comment, None)


def _ids(comments) -> list[str]:
    explicit = [key for _, key in comments if key]
    if repeated := [key for key, count in Counter(explicit).items() if count > 1]:
        raise ConversionError(f"Section id {repeated[0]!r} is used more than once")
    taken, ids = set(explicit), []
    suffixes = {}
    for title, key in comments:
        if key is None:
            base = key = implicit_id(title)
            n = suffixes.get(base, 2)
            while key in taken:  # Raw files may repeat a title; the DSL refuses to.
                key, n = f"{base}-{n}", n + 1
            suffixes[base] = n
            taken.add(key)
        ids.append(key)
    return ids


def _state(text: str, tokens) -> str:
    """The state commands among (command, end offset) pairs, without moves or ink."""
    kept = []
    for token, end in tokens:
        if token.name in {"PA", "PR"}:
            kept.append(f"{token.name};")  # The plotting mode, without the move.
        elif token.name in _STATE:
            command = text[token.offset : end].rstrip()
            kept.append(command if command.endswith(";") else f"{command};")
    return "".join(kept) + "\n" if kept else ""


@dataclass(frozen=True)
class Section:
    id: str
    title: str
    text: str  # From its CO up to the next CO, exactly as in the file.
    line: int  # Line of its CO, counted from 1.
    explicit: bool  # The comment ends with {#id}.
    stub: str  # Its CO and state commands only, so it draws nothing.
    draws: bool  # It has commands that can put ink on paper.


@dataclass(frozen=True)
class Program:
    preamble: str
    sections: tuple[Section, ...]
    state: str  # The state commands of the preamble.

    tokens: tuple = field(repr=False, compare=False)
    _cache: dict = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def read(cls, data: bytes) -> "Program":
        tokens = commands(data)
        text = data.decode(ENCODING)
        ends = [t.offset for t in tokens[1:]] + [len(text)]  # Each command runs to the next.
        heads = [i for i, t in enumerate(tokens) if t.name == "CO"]
        comments = [split_comment(tokens[i].text) for i in heads]
        sections = []
        line, last = 1, 0
        for first, after, (title, explicit), key in zip(
            heads, heads[1:] + [len(tokens)], comments, _ids(comments)
        ):
            start = tokens[first].offset
            line += text.count("\n", last, start)
            last = start
            body = list(zip(tokens[first + 1 : after], ends[first + 1 : after]))
            co = text[start : ends[first]].rstrip() + "\n"
            sections.append(
                Section(
                    id=key,
                    title=title,
                    text=text[start : ends[after - 1]],
                    line=line,
                    explicit=explicit is not None,
                    stub=co + _state(text, body),
                    draws=any(
                        t.name not in _SILENT and (t.name not in {"PA", "PR"} or t.values)
                        for t, _ in body
                    ),
                )
            )
        head = heads[0] if heads else len(tokens)
        preamble = text[: tokens[head].offset] if heads else text
        return cls(preamble, tuple(sections), _state(text, zip(tokens[:head], ends)), tuple(tokens))

    def hpgl(self) -> bytes:
        return (self.preamble + "".join(s.text for s in self.sections)).encode(ENCODING)

    def select(self, *selectors) -> list[Section]:
        """Find sections by exact id, by 1-based index, or by part of the title, ignoring case."""
        chosen = set()
        for selector in selectors:
            key = str(selector)
            matches = [s for s in self.sections if s.id == key]
            if not matches and key.isdigit() and 0 < int(key) <= len(self.sections):
                matches = [self.sections[int(key) - 1]]
            if not matches and key and not key.isdigit():
                matches = [s for s in self.sections if key.casefold() in s.title.casefold()]
            if not matches:
                raise ConversionError(
                    f"No section matches {key!r}. The file has {len(self.sections)} sections"
                )
            chosen.update(s.id for s in matches)
        return [s for s in self.sections if s.id in chosen]

    def isolate(self, selected) -> "Program":
        """Keep the selected sections and reduce the others to stubs, which draw nothing."""
        keep = {s.id for s in selected}
        texts = [s.text if s.id in keep else s.stub for s in self.sections]
        return Program.read((self.state + "".join(texts)).encode(ENCODING))

    def _groups(self, page):
        if page not in self._cache:
            ends = []
            drawing = interpret_commands(self.tokens, page, ends)
            ends.append(len(drawing.items))
            groups = {}
            start = 0
            for key, end in zip([None, *(s.id for s in self.sections)], ends, strict=True):
                groups[key] = drawing.items[start:end]
                start = end
            self._cache.clear()  # Retain only the most recent page.
            self._cache[page] = groups
        return self._cache[page]

    def items(self, section: Section, page: Frame | None = None) -> list:
        """Ink attributed to this section, including moves that depend on earlier ones."""
        return self._groups(page)[section.id].copy()

    def drawn(self, page: Frame | None = None) -> list[tuple]:
        """Items in paint order. The preamble has no section id."""
        return [(key, item) for key, group in self._groups(page).items() for item in group]

    def drawing(self, page=None):
        from .geometry import Drawing

        return Drawing(
            [item for group in self._groups(page).values() for item in group], page
        ).require_ink()

    def replace(self, part: "Program") -> "Program":
        """Apply the sections of `part` that were edited, matched by id. Ignore its preamble."""
        mine = {s.id: s for s in self.sections}
        edits = {}
        for section in part.sections:
            original = mine.get(section.id)
            if original is None:
                hint = (
                    "" if section.explicit else ". If you changed its title, stamp the file first"
                )
                raise ConversionError(f"Section {section.id!r} is not in the file{hint}")
            if section.text in {original.text, original.stub}:
                continue
            if original.draws and not section.draws:
                raise ConversionError(
                    f"Section {section.id!r} lost all its drawing commands. "
                    "Edit the sections you extracted, not the stubs around them"
                )
            edits[section.id] = section.text
        texts = [edits.get(s.id, s.text) for s in self.sections]
        return Program.read((self.preamble + "".join(texts)).encode(ENCODING))

    def stamp(self) -> "Program":
        """Write each implicit id into its comment, so that it survives a new title."""
        texts = []
        for s in self.sections:
            end = _QUOTED.match(s.text, 2).end(1)  # After CO, inside the closing quote.
            texts.append(s.text if s.explicit else f"{s.text[:end]} {{#{s.id}}}{s.text[end:]}")
        return Program.read((self.preamble + "".join(texts)).encode(ENCODING))


def diff(old: Program, new: Program, page: Frame | None = None) -> list[tuple[str, Section]]:
    """Return (status, section) for each section that differs: new ones in order, then removed.

    A status is "added", "changed", "affected", "moved" or "removed", or a pair such as
    "changed, moved". An affected section has the same commands but draws differently,
    because it relies on state, such as the pen or the fill type, that another section sets.
    """
    before, after = {s.id: s for s in old.sections}, {s.id: s for s in new.sections}
    order = [i for i in before if i in after], [i for i in after if i in before]
    blocks = difflib.SequenceMatcher(None, *order, autojunk=False).get_matching_blocks()
    in_place = {order[1][j + k] for _, j, size in blocks for k in range(size)}
    # State only flows forward, so the sections before the first difference draw as before.
    pairs = enumerate(zip(new.sections, old.sections))
    same = next((i for i, (a, b) in pairs if (a.id, a.text) != (b.id, b.text)), len(new.sections))
    if old.preamble != new.preamble:
        same = 0
    result = []
    for i, section in enumerate(new.sections):
        previous = before.get(section.id)
        if previous is None:
            status = ["added"]
        elif previous.text != section.text:
            status = ["changed"]
        elif i >= same and old.items(previous, page) != new.items(section, page):
            status = ["affected"]
        else:
            status = []
        if previous is not None and section.id not in in_place:
            status.append("moved")
        if status:
            result.append((", ".join(status), section))
    result.extend(("removed", s) for s in old.sections if s.id not in after)
    return result
