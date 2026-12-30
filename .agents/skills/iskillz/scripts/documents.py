"""Markdown section selection, provenance-aware links and unchanged source passages."""
import posixpath
import re
from collections import Counter
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit

from markdown_it import MarkdownIt
from markdown_it.rules_inline import image, link

from docsource import Error

# MkDocs tabs indent text by four spaces, including fenced code.
TAB = re.compile(r'^===\+?\s+"([^"]+)"\s*$', re.M)
FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n(?=[\w.-]+:).*?^(?:---|\.\.\.)[ \t]*\r?$", re.M | re.S)
MD = MarkdownIt("commonmark")
TABBED_MD = MarkdownIt("commonmark").disable("code")


def parse(text, env=None):
    # A YAML header can otherwise become a long Setext heading. Keep line offsets
    # intact for section extraction and link edits on the original document.
    if header := FRONTMATTER.match(text):
        text = "\n" * header[0].count("\n") + text[header.end():]
    parser = TABBED_MD if TAB.search(text) else MD
    return parser.parse(text, env)


def slug(title):
    return re.sub(r"[^\w-]", "", re.sub(r"\s+", "-", title.lower().strip())) or "section"


def sections(tokens):
    """Heading paths stay stable when unrelated sections are inserted."""
    stack, counts = [], Counter()
    for i, t in enumerate(tokens):
        if t.type == "heading_open":
            level = int(t.tag[1])
            title = tokens[i + 1].content
        elif t.type == "paragraph_open" and (tab := TAB.fullmatch(tokens[i + 1].content)):
            level, title = 7, tab[1]
        else:
            continue
        while stack and stack[-1][0] >= level:
            stack.pop()
        key = "/".join([s[1] for s in stack] + [slug(title)])
        counts[key] += 1
        if counts[key] > 1:
            key += f"~{counts[key]}"
        stack.append((level, key.rsplit("/", 1)[-1]))
        yield key, level, title, t.map[0]


def excerpt(text, keep):
    """Retain selected headings and descendants, in source order, plus used definitions."""
    if not keep:
        return text
    lines = text.splitlines(keepends=True)
    env = {}
    heads = list(sections(parse(text, env)))
    unknown = set(keep) - {h[0] for h in heads}
    if unknown:
        raise Error(f"unknown sections: {sorted(unknown)}")
    chunks = []
    for i, (key, _, _, start) in enumerate(heads):
        if any(key == k or key.startswith(k + "/") for k in keep):
            end = heads[i + 1][3] if i + 1 < len(heads) else len(lines)
            chunks.append("".join(lines[start:end]))
    body = "".join(chunks)
    for label, ref in env.get("references", {}).items():
        definition = "".join(lines[slice(*ref["map"])])
        if definition not in body and f"[{label}]" in body.upper():
            body += "\n" + definition
    return "<!-- Excerpt from source documentation. -->\n\n" + body


def local(url):
    return bool(url) and not re.match(r"^(?:[a-zA-Z][\w+.-]*:|//)", url)


def relative_target(src, url):
    path = unquote(urlsplit(url).path)
    if not path:
        return src
    return posixpath.normpath(posixpath.join(posixpath.dirname(src), path))


def _capture(rule):
    """Record the exact inline destination span on the Markdown token."""
    def wrapped(state, silent):
        start, size, maximum = state.pos, len(state.tokens), state.posMax
        ok = rule(state, silent)
        if ok and not silent:
            label = start + (2 if rule is image else 1)
            end = state.md.helpers.parseLinkLabel(state, label - 1, rule is link)
            if state.src[end + 1:end + 2] == "(":
                pos = end + 2
                while pos < maximum and state.src[pos].isspace():
                    pos += 1
                dest = state.md.helpers.parseLinkDestination(state.src, pos, maximum)
                if dest.ok:
                    angle = int(state.src[pos] == "<")
                    token = next(t for t in state.tokens[size:] if t.type in ("image", "link_open"))
                    token.meta["span"] = (pos + angle, dest.pos - angle)
        return ok
    return wrapped


for parser in (MD, TABBED_MD):
    parser.inline.ruler.at("link", _capture(link))
    parser.inline.ruler.at("image", _capture(image))


def destinations(text):
    """Yield (start, end, URL) without serializing Markdown or matching code examples."""
    env = {}
    tokens = parse(text, env)
    lines = text.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    for t in tokens:
        if t.type != "inline" or not t.map:
            continue
        for child in t.children or []:
            if "span" not in child.meta:
                continue
            start, end = child.meta["span"]
            # The block parser strips list/blockquote prefixes and indentation.
            row = t.map[0] + t.content.count("\n", 0, start)
            line_start = t.content.rfind("\n", 0, start) + 1
            line = t.content[line_start:].split("\n", 1)[0]
            col = lines[row].find(line)
            if col >= 0:
                base = offsets[row] + col - line_start
                yield base + start, base + end, child.attrGet("href") or child.attrGet("src")
    for ref in env.get("references", {}).values():
        first, last = ref["map"]
        block = text[offsets[first]:offsets[last]]
        m = re.search(r"\]:\s*<?", block)
        if m:
            pos = m.end() - int(m.group().endswith("<"))
            dest = MD.helpers.parseLinkDestination(block, pos, len(block))
            if dest.ok:
                angle = int(block[pos] == "<")
                yield offsets[first] + pos + angle, offsets[first] + dest.pos - angle, ref["href"]


def source_parts(plan, key):
    if plan.get("source_roots"):
        source, _, path = key.partition("/")
        return source, path
    return "", key


def source_path(plan, key):
    source, path = source_parts(plan, key)
    base = Path(plan.get("source_roots", {}).get(source, plan["docs_dir"])).resolve()
    target = (base / path).resolve()
    if not target.is_relative_to(base):
        raise Error(f"source outside docs directory: {key}")
    return target


def source_text(plan, key):
    return excerpt(source_path(plan, key).read_text(encoding="utf-8"),
                   plan.get("sections", {}).get(key))


def upstream(info, target, asset):
    if page := info.get("pages", {}).get(target):
        return page
    base = info.get("asset_url") if asset else None
    base = base or info.get("base_url")
    if not base:
        return None
    if info.get("format") == "sphinx rst" and target.endswith(".md"):
        target = target[:-3] + ".rst"
    return urljoin(base, quote(target, safe="/-._~"))


def anchors(text):
    ids = {slug(h[2]) for h in sections(parse(text))}
    return ids | set(re.findall(r"""(?:id|name)=["']([^"']+)["']""", text))


def rewrite(text, src, files, plan, retained, warnings):
    """Resolve in the original document's directory, then link a sibling or upstream."""
    source, path = source_parts(plan, src)
    info = plan.get("provenance", {}).get(source, {})
    edits = []
    for start, end, url in destinations(text):
        if not local(url):
            continue
        parts = urlsplit(url)
        target = relative_target(path, url)
        key = f"{source}/{target}" if source else target
        omitted = (key in retained and parts.fragment
                   and unquote(parts.fragment) not in retained[key])
        if not parts.path and not omitted:
            continue
        if key in files and not omitted:
            value = quote(posixpath.basename(files[key]))
        else:
            value = upstream(info, target, not target.lower().endswith((".md", ".rst", ".html")))
            if not value:
                warnings.append(f"{src}: no upstream URL for {url}")
                continue
        edits.append((start, end, value + url[len(parts.path):]))
    for start, end, value in sorted(edits, reverse=True):
        text = text[:start] + value + text[end:]
    return text
