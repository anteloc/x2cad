#!/usr/bin/env python3
"""Turn documentation into independent skills for user-selected subjects.

Pipeline. Every step reads and writes files in the --out workspace, so you can
stop, inspect or hand-edit between steps:

  fetch SOURCE  get the docs as markdown (local, git, website, text URL)
                -> fetch/ with the root doc (see docsource.py)
  map ROOT.md   crawl the docs        -> taxonomy.json, taxonomy.md (mermaid)
  subjects      show available subjects after build
  select IDS    choose subjects or load --file with refined scopes
  plan          agent groups docs     -> plan.json, plan.md (mermaid)
  generate      agent writes topics   -> <skill-name>/SKILL.md + references/
  check DIR     validate a skill (skills-ref, one SKILL.md, paths one hop away)
  package DIR   zip a skill into an installer (DIR.zip)
  install SRC   install a skill (directory or .zip) into a skills directory
                or into a project's agent skill directories (--project)
  build SOURCE...  fetch, map, select, build and check each skill (+ install)

The judgment steps (plan, generate) need an agent. By default that is the
agent running this script: the step writes each task as a prompt file under
<out>/prompts/ (saying where the answer goes, in <out>/answers/), stops, and
lists what is pending; the agent writes the answers and runs the same command
again. On the command line, pass --agent "<command>" (e.g. --agent "claude -p")
to have the script pipe each prompt to that agent and save its answers itself.
Answers are reused on later runs (--redo asks again). The agent instructions
are references/planning.md and references/writing.md either way.
"""

import argparse
import hashlib
import itertools
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import zipfile
from argparse import Namespace
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

sys.dont_write_bytecode = True  # no __pycache__ inside installed skills (often committed)

import bootstrap  # noqa: E402

bootstrap.ensure()  # plain Python: installs the dependencies below on first run

import yaml  # noqa: E402
import subjects  # noqa: E402
from documents import (anchors, parse, local, relative_target, rewrite, sections,  # noqa: E402
                       source_path, source_text)  # noqa: E402
from skills_ref import validate  # noqa: E402

from docsource import Error, MkdocsLoader, fetch as fetch_docs, git_info  # noqa: E402

REFS = Path(__file__).resolve().parent.parent / "references"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_LINES = 500  # Agent Skills guidance for a SKILL.md body
MAX_TOKENS = 5000  # same, estimated at 4 characters a token
TOPIC_DESC_MAX = 200  # a topic description is one line of SKILL.md's topic index
TOC_MIN_LINES = 300  # verbatim docs longer than this get a contents list on top
ROOT_TARGET = 2000
GUIDE_TARGET = 1200
DOCS = "references/docs"  # verbatim copies of the source docs
# A references/ file named from the skill root, in backticks: how topic guides name
# other files. (scripts/ and assets/ are left out: docs often name their own repo's.)
PATH_RE = re.compile(r"`(references/[\w./-]+\.\w+)`")

# --------------------------------------------------------------------------
# Markdown helpers
# --------------------------------------------------------------------------

def parse_md(text: str) -> tuple[list[str], list[str]]:
    """Return the h1-h3 headings and the link targets of a markdown text."""
    return headings_and_links(parse(text))


def headings_and_links(tokens):
    headings, links = [], []
    for i, tok in enumerate(tokens):
        if tok.type == "heading_open" and tok.tag in ("h1", "h2", "h3"):
            headings.append("#" * int(tok.tag[1]) + " " + tokens[i + 1].content)
        links += [c.attrs["href"] for c in tok.children or [] if c.type == "link_open"]
    return headings, links


def heading_lines(text: str) -> list[tuple[int, str, int]]:
    """Return (level, title, line number) for the h2 and h3 headings of a markdown text."""
    tokens = parse(text)
    return [(int(tok.tag[1]), tokens[i + 1].content, tok.map[0] + 1)
            for i, tok in enumerate(tokens)
            if tok.type == "heading_open" and tok.tag in ("h2", "h3")]


def is_local(href: str) -> bool:
    return local(href) and not href.startswith("#")


def mermaid(tree: dict, label) -> str:
    """Render a {..., "children": [...]} tree as a mermaid flowchart."""
    ids = itertools.count()
    lines = ["```mermaid", "graph LR"]

    def walk(node, parent=None):
        nid = f"n{next(ids)}"
        text = label(node).replace('"', "#quot;")
        lines.append(f'  {nid}["{text}"]')
        if parent:
            lines.append(f"  {parent} --> {nid}")
        for child in node.get("children", []):
            walk(child, nid)

    walk(tree)
    return "\n".join(lines + ["```"])


# --------------------------------------------------------------------------
# fetch: get the docs as markdown (see docsource.py)
# --------------------------------------------------------------------------

def cmd_fetch(args) -> dict:
    return fetch_docs(args.source, Path(args.out), ref=args.ref, path=args.path,
                      refresh=args.refresh, max_pages=args.max_pages)


# --------------------------------------------------------------------------
# map: crawl docs into a taxonomy tree
# --------------------------------------------------------------------------

def doc_node(docs_dir: Path, rel: str, title: str | None = None) -> dict:
    path = (docs_dir / rel).resolve()
    if not path.is_relative_to(docs_dir) or not path.is_file():
        raise Error(f"missing or invalid document: {rel}")
    text = path.read_text(encoding="utf-8")
    tokens = parse(text)
    headings, links = headings_and_links(tokens)
    keys = [h[0] for h in sections(tokens)]
    h1 = next((h[2:] for h in headings if h.startswith("# ")), Path(rel).stem)
    return {"title": title or h1, "path": rel, "lines": len(text.splitlines()),
            "headings": headings, "sections": keys, "links": links, "children": []}


def nav_nodes(items: list, docs_dir: Path, skip: str) -> list[dict]:
    """Turn a mkdocs `nav:` list into taxonomy nodes (sections have path None)."""
    nodes = []
    for item in items:
        title, value = next(iter(item.items())) if isinstance(item, dict) else (None, item)
        if isinstance(value, list):
            nodes.append({"title": title, "path": None,
                          "children": nav_nodes(value, docs_dir, skip)})
        elif value != skip and is_local(value):
            node = doc_node(docs_dir, value, title)
            del node["links"]
            nodes.append(node)
    return nodes


def crawl_links(docs_dir: Path, root_rel: str) -> dict:
    """Breadth-first walk of local .md links; a doc's parent is where it was first linked."""
    tree = doc_node(docs_dir, root_rel)
    queue, seen = [tree], {root_rel}
    while queue:
        node = queue.pop(0)
        for href in node.pop("links"):
            if not is_local(href):
                continue
            target = (docs_dir / relative_target(node["path"], href)).resolve()
            if not target.is_relative_to(docs_dir) or target.suffix != ".md" or not target.is_file():
                continue
            rel = target.relative_to(docs_dir).as_posix()
            if rel.startswith("..") or rel in seen:
                continue
            seen.add(rel)
            child = doc_node(docs_dir, rel)
            node["children"].append(child)
            queue.append(child)
    return tree


def find_mkdocs(root: Path) -> Path | None:
    for d in root.parents:
        for name in ("mkdocs.yml", "mkdocs.yaml"):
            if (d / name).is_file():
                return d / name
    return None


def build_taxonomy(root: Path) -> dict:
    """Prefer the mkdocs nav (the authors' own hierarchy); fall back to links."""
    if not root.is_file():
        raise Error(f"root doc not found: {root}")
    cfg = find_mkdocs(root)
    if cfg:
        conf = yaml.load(cfg.read_text(encoding="utf-8"), Loader=MkdocsLoader) or {}
        docs_dir = (cfg.parent / conf.get("docs_dir", "docs")).resolve()
        if conf.get("nav") and docs_dir in root.parents:
            rel = root.relative_to(docs_dir).as_posix()
            tree = doc_node(docs_dir, rel)
            del tree["links"]
            tree["children"] = nav_nodes(conf["nav"], docs_dir, skip=rel)
            return {"docs_dir": docs_dir, "source": f"mkdocs nav ({cfg.name})", "tree": tree}
    docs_dir = root.parent
    return {"docs_dir": docs_dir, "source": "markdown links",
            "tree": crawl_links(docs_dir, root.name)}


def group_markdown_variants(tree):
    """Keep a page and a same-titled nested variant together when both are in the index."""
    children = tree["children"]
    by_path = {page["path"]: page for page in children}
    for page in children.copy():
        parent = by_path.get(Path(page["path"]).parent.as_posix() + ".md")
        if parent and parent["title"] == page["title"]:
            children.remove(page)
            parent["children"].append(page)


def cmd_map(args) -> dict:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    taxonomy = build_taxonomy(Path(args.root).resolve())
    fetch = out / "fetch" / "fetch.json"
    fetched = subjects.read(fetch)["result"] if fetch.is_file() else {}
    if fetched and Path(fetched["root"]).resolve() != Path(args.root).resolve():
        fetched = {}
    if fetched.get("format") == "markdown":
        group_markdown_variants(taxonomy["tree"])
    info = fetched.get("provenance")
    if info is None:
        info = git_info(taxonomy["docs_dir"])
    if fetched.get("format"):
        info["format"] = fetched["format"]
    if base := getattr(args, "base_url", None):
        if not re.match(r"^https?://[^/]+", base):
            raise Error("--base-url must be an HTTP(S) documentation directory")
        info["base_url"] = base.rstrip("/") + "/"
        info.pop("asset_url", None)
    if info:
        taxonomy["provenance"] = info
    # Stored relative to the workspace so it can be moved or committed.
    taxonomy["docs_dir"] = os.path.relpath(taxonomy["docs_dir"], out.resolve())
    (out / "taxonomy.json").write_text(json.dumps(taxonomy, indent=2) + "\n")
    diagram = mermaid(taxonomy["tree"], lambda n: n["title"] + (
        f"<br/><small>{n['path']} · {n['lines']} lines</small>" if n["path"] else ""))
    (out / "taxonomy.md").write_text(
        f"# Docs taxonomy\n\nSource: {taxonomy['source']}\n\n{diagram}\n")
    return {"taxonomy": str(out / "taxonomy.json"), "diagram": str(out / "taxonomy.md")}


# --------------------------------------------------------------------------
# Agent plumbing
# --------------------------------------------------------------------------

def ask(agent: str, prompt: str) -> str:
    """Send a prompt to a CLI agent on stdin; return its stdout."""
    try:
        result = subprocess.run(shlex.split(agent), input=prompt,
                                capture_output=True, text=True)
    except FileNotFoundError:
        raise Error(f"agent command not found: {agent!r} (set --agent)")
    if result.returncode:
        raise Error(f"agent exited {result.returncode}: {result.stderr.strip()[-800:]}")
    return result.stdout.strip()


def answer(out: Path, rel: str, prompt, what: str, agent: str | None,
           redo: bool) -> str | None:
    """The answer to a prompt: saved, from --agent, or None after writing the prompt.

    A callable prompt is evaluated only on a cache miss.\n    rel names the task (e.g. "plan.json", "<skill>/<sub>.md"): its answer lives
    in <out>/answers/<rel>, its prompt in <out>/prompts/<rel without suffix>.md.
    """
    ans = out / "answers" / rel
    if ans.is_file() and not redo:
        return ans.read_text(encoding="utf-8")
    if callable(prompt):
        prompt = prompt()
    ans.parent.mkdir(parents=True, exist_ok=True)
    if agent:
        text = ask(agent, prompt)
        ans.write_text(text + "\n", encoding="utf-8")
        return text
    ans.unlink(missing_ok=True)
    prompt_file = out / "prompts" / Path(rel).with_suffix(".md")
    prompt_file.parent.mkdir(parents=True, exist_ok=True)
    prompt_file.write_text(prompt + f"""

# Where your answer goes

Write {what}, and nothing else, to this file:

    {ans.resolve()}
""", encoding="utf-8")
    return None


def pending_note(cmd: str) -> str:
    return (f"read each pending prompt, write its answer where it says, then run `{cmd}` "
            "again (prompts are independent: hand them to subagents in parallel if you can)")


def unfence(text: str) -> str:
    """Drop a code fence wrapping the whole answer, which agents sometimes add."""
    m = re.fullmatch(r"```[\w-]*\n(.*)\n```", text.strip(), re.DOTALL)
    return m.group(1) if m else text


def walk(node: dict, parent: Path = Path(), ancestors: tuple = ()):
    """Yield (node, plan path, ancestor nodes) depth-first; the root has no ancestors.

    The plan path (e.g. moonshine-voice/reference/classes) names the node's
    prompt and answer files.
    """
    if (not isinstance(node, dict) or not isinstance(node.get("name"), str)
            or not isinstance(node.get("description"), str)
            or not subjects.strings(node.get("sources", []))
            or not isinstance(node.get("children", []), list)):
        raise Error(f"invalid node under {parent}: expected name, description, sources and optional children")
    here = parent / node["name"]
    yield node, here, ancestors
    for child in node.get("children", []):
        yield from walk(child, here, ancestors + (node,))


def topic_file(name: str) -> str:
    """Where a topic's guide lives, from the skill root."""
    return f"references/{name}.md"


def doc_file(src: str, plan=None) -> str:
    """Keep the source prefix only when combining multiple docsets."""
    if plan and len(plan.get("source_roots", {})) == 1:
        src = src.partition("/")[2]
    return f"{DOCS}/{src.replace('/', '-')}"


# --------------------------------------------------------------------------
# plan: agent groups docs into topics
# --------------------------------------------------------------------------

def load_plan(out: Path) -> dict:
    """Read plan.json, resolving docs_dir (stored relative to the workspace)."""
    plan_file = out / "plan.json"
    if not plan_file.is_file():
        raise Error(f"{plan_file} not found: run `plan` first")
    plan = subjects.read(plan_file)
    plan["docs_dir"] = str((out / plan["docs_dir"]).resolve())
    for key, path in plan.get("source_roots", {}).items():
        plan["source_roots"][key] = str((out / path).resolve())
    if not plan.get("provenance") and not plan.get("source_roots"):
        plan["provenance"] = {"": git_info(Path(plan["docs_dir"]))}
    return plan


def plan_problems(plan: dict) -> list[str]:
    problems, topics, copies = [], set(), {}
    scope = plan.get("scope")
    if scope and plan["skill"].get("name") != scope["name"]:
        problems.append(f"expected selected skill name {scope['name']}")
    if scope and plan.get("sections", {}) != {
        k: v for k, v in (scope["documents"] | scope.get("support", {})).items() if v
    }:
        problems.append("section selection differs from the saved scope")
    for node, here, ancestors in walk(plan["skill"]):
        name = node.get("name", "")
        if not NAME_RE.fullmatch(name) or len(name) > 64:
            problems.append(f"{here}: bad name {name!r} (lowercase-hyphen, max 64)")
        limit = TOPIC_DESC_MAX if ancestors else 1024
        if not 0 < len(node.get("description", "")) <= limit:
            problems.append(f"{here}: description must be 1-{limit} characters")
        if len(ancestors) > 2:
            problems.append(f"{here}: too deep (topics and one level of sub-topics only): "
                            "merge it into its parent or make it a topic")
        if ancestors:
            sources = node.get("sources", [])
            if not sources and not node.get("children"):
                problems.append(f"{here}: a topic needs sources or children")
            if node.get("kind", "task") not in ("task", "reference"):
                problems.append(f"{here}: kind must be task or reference")
            if "guide" in node and (type(node["guide"]) is not bool or not sources):
                problems.append(f"{here}: guide must be a Boolean on a sourced topic")
            if name == plan["skill"]["name"]:
                problems.append(f"{here}: topic name matches skill name")
            if name == "docs":
                problems.append(f"{here}: the name 'docs' is reserved for {DOCS}/")
            elif name in topics:
                problems.append(f"{here}: duplicate topic name {name!r} (names are unique "
                                "across the whole tree: each one is a file in references/)")
            topics.add(name)
        for src in node.get("sources", []):
            if scope and src not in scope["documents"] and src not in scope.get("support", {}):
                problems.append(f"{here}: source outside selected scope: {src}")
                continue
            if not source_path(plan, src).is_file():
                problems.append(f"{here}: source not found: {src}")
            dest = doc_file(src, plan)
            if copies.setdefault(dest, src) != src:
                problems.append(f"{here}: sources {copies[dest]} and {src} would both "
                                f"be copied to {dest}")
    if scope and not set(copies.values()).intersection(scope["documents"]):
        problems.append("plan must use at least one primary document")
    return problems


def cmd_plan(args) -> dict:
    out = Path(args.out)
    taxonomy_file = out / "taxonomy.json"
    if not taxonomy_file.is_file():
        raise Error(f"{taxonomy_file} not found: run `map` first")
    taxonomy = subjects.read(taxonomy_file)
    scope = taxonomy.get("scope")

    def prompt():
        tree = taxonomy["tree"]
        if scope:
            tree = [{k: v for k, v in doc.items() if k != "sha256"}
                    for doc in tree["children"]]
        return "\n\n".join([
            (REFS / "planning.md").read_text(),
            scope_instructions(scope),
            "# Taxonomy to plan from",
            json.dumps(tree, ensure_ascii=False),
        ])

    text = answer(out, "plan.json", prompt, "the JSON object of the skill plan",
                  args.agent, args.redo)
    if text is None:
        return {"pending": [str(out / "prompts" / "plan.md")], "next": pending_note("plan")}
    try:
        skill = json.loads(text[text.find("{"):text.rfind("}") + 1])
    except json.JSONDecodeError as exc:
        raise Error(f"the plan answer ({out / 'answers' / 'plan.json'}) is not a JSON "
                    f"object ({exc}); fix or delete it:\n{text[:800]}")
    plan = {k: taxonomy[k] for k in ("docs_dir", "source_roots", "scope", "sections")
            if k in taxonomy}
    plan["skill"] = skill
    if metadata := taxonomy.get("provenance"):
        plan["provenance"] = metadata if scope else {"": metadata}
    if not isinstance(skill, dict):
        raise Error("plan answer must be a skill object")
    if version := (scope or {}).get("package_version") or skill.get("package_version"):
        plan["package_version"] = version
    (out / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")
    problems = plan_problems(load_plan(out))
    if problems:
        return {"problems": problems}
    sizes = {page["path"]: page["lines"] for page in subjects.pages(taxonomy["tree"])}
    labels = {}
    for node, _, ancestors in walk(skill):
        _, target = route(node, ancestors, plan, sizes)
        name = node["name"]
        labels[name] = f"<b>{name}</b><br/><small>{target or 'Index heading'}</small>"
    diagram = mermaid(skill, lambda n: labels[n["name"]])
    (out / "plan.md").write_text(f"# Skill plan\n\n{diagram}\n")
    return {"plan": str(out / "plan.json"), "diagram": str(out / "plan.md"),
            "problems": problems}


# --------------------------------------------------------------------------
# generate: agent writes SKILL.md and one guide per topic
# --------------------------------------------------------------------------


def scope_instructions(scope):
    if not scope:
        return ""
    return ("Respect this user's scope throughout, including triggers, examples and navigation. "
            "Use the exact skill name. Exclude dedicated coverage of excluded material even "
            "if relevant source passages mention it. Supporting pages do not expand scope.\n"
            + json.dumps({k: scope[k] for k in ("name", "instructions", "include", "exclude")
                          if k in scope}, ensure_ascii=False))


def version_note(plan):
    notes = []
    if version := plan.get("package_version"):
        notes.append(f"Package `{version}`")
    for sid, info in plan.get("provenance", {}).items():
        if commit := info.get("commit"):
            label = info.get("repository", "").split("/")[-1] or sid or "Docs"
            notes.append(f"{label} `{commit[:12]}` ({info['date']})")
        elif url := info.get("source"):
            notes.append(f"[Documentation]({url})")
    return " · ".join(notes)


def verbatim(text: str) -> str:
    """Prepend a complete contents list to long documents and excerpts."""
    if len(text.splitlines()) <= TOC_MIN_LINES or not (heads := heading_lines(text)):
        return text
    offset = len(heads) + 3
    lines = ["<!-- Generated contents. Numbers are lines in this file. -->"]
    lines += [f"{'  ' * (level - 2)}- {line + offset}: {title}" for level, title, line in heads]
    lines += ["<!-- Source starts below. -->", ""]
    return "\n".join(lines) + "\n" + text


def md_link(label, path):
    return f"[{label}]({quote(path)})"


def route(node, ancestors, plan, sizes):
    """Choose one destination for prompts, plan diagrams, navigation and generation."""
    if not ancestors:
        return "root", "SKILL.md"
    sources = node.get("sources", [])
    if not sources:
        return "groups", None
    catalog = node.get("kind") == "reference" or (
        "kind" not in node and ancestors[-1]["name"] in ("reference", "api-reference"))
    direct = len(sources) == 1 and (catalog or sizes.get(sources[0], 51) <= 50)
    if node.get("guide", not direct):
        return "guides", topic_file(node["name"])
    return "direct", doc_file(sources[0], plan)


class Layout:
    """Resolve all destinations before creating any prompts or rendering any files."""

    def __init__(self, plan):
        self.plan = plan
        self.root = plan["skill"]
        self.nodes = list(walk(self.root))
        self.files = {src: doc_file(src, plan) for n, _, _ in self.nodes for src in n.get("sources", [])}
        self.docs = {src: source_text(plan, src) for src in self.files}
        sizes = {src: len(text.splitlines()) for src, text in self.docs.items()}
        self.routes = {}
        self.writers = []
        self.counts = {"guides": 0, "direct": 0, "groups": 0}
        self.budgets = {}
        for node, here, ancestors in self.nodes:
            name, sources = node["name"], node.get("sources", [])
            kind, self.routes[name] = route(node, ancestors, plan, sizes)
            if kind != "root":
                self.counts[kind] += 1
                if kind != "guides":
                    continue
                size = sum(len(self.docs[src]) for src in sources)
                self.budgets[name] = min(GUIDE_TARGET * 4, int(0.4 * size))
            self.writers.append((node, here, ancestors))
        self.index = self.render_index()
        self.note = version_note(plan)
        self.budgets[self.root["name"]] = max(
            0, ROOT_TARGET * 4 - len(self.root_body("")) - 2)

    def entry(self, node):
        dest = self.routes[node["name"]]
        label = md_link(node["name"], dest) if dest else node["name"]
        docs = [md_link(Path(src).stem, self.files[src]) for src in node.get("sources", [])
                if self.files[src] != dest]
        return f"- {label} — {node['description']}" + (" · " + ", ".join(docs) if docs else "")

    def render_index(self):
        parts = []
        topics = self.root.get("children", [])
        if topics:
            parts += ["## Topics", ""]
            parts.extend(self.entry(t) for t in topics if self.routes[t["name"]])
            for t in topics:
                if children := t.get("children"):
                    parts += ["", f"### {t['name']}", ""]
                    parts.extend(self.entry(child) for child in children)
        if sources := self.root.get("sources"):
            parts += ["", "## Source docs", ""]
            parts.extend("- " + md_link(Path(s).stem, self.files[s]) for s in sources)
        if any(len(t.splitlines()) > TOC_MIN_LINES for t in self.docs.values()):
            parts += ["", "Use the numbered contents in long documents to read one section."]
        return "\n".join(parts).strip()

    def root_body(self, body):
        return "\n\n".join(filter(None, (body.strip(), self.note, self.index))) + "\n"

    def prompt(self, node, ancestors):
        name = node["name"]
        target = self.routes[name]
        lines = [(REFS / "writing.md").read_text(), scope_instructions(self.plan.get("scope")),
                 f"Write `{target}` for {self.root['name']}. {node['description']}",
                 f"Body budget: {self.budgets[name]} characters. Index and source links are automatic.",
                 "Available destinations (only these files exist):"]
        for other, _, parents in self.nodes:
            if parents and (file := self.routes[other["name"]]):
                lines.append(f"- {other['name']} → {file}")
        lines.extend(f"- {key} → {path}" for key, path in self.files.items())
        for src in node.get("sources", []):
            lines.extend([f'<doc path="{src}">', self.docs[src], "</doc>"])
        if not node.get("sources"):
            lines.append("Use only the scope and topic descriptions below. Keep this root brief.")
            lines.append(self.index)
        return "\n".join(lines)

    def topic(self, node, body):
        parts = [body.strip()]
        if children := node.get("children"):
            parts.append("## Related topics\n\n" + "\n".join(
                f"- `{self.routes[c['name']]}` — {c['description']}" for c in children))
        parts.append("## Source docs\n\n" + "\n".join(
            f"- `{self.files[s]}`" for s in node["sources"]))
        return "\n\n".join(parts) + "\n"

    def write(self, bodies, out, warnings):
        dest = out / self.root["name"]
        retained = {src: anchors(self.docs[src]) for src in self.plan.get("sections", {})
                    if src in self.docs}
        output = {self.files[src]: verbatim(rewrite(text, src, self.files, self.plan,
                                                   retained, warnings))
                  for src, text in self.docs.items()}
        for node, here, ancestors in self.writers:
            name = node["name"]
            body = unfence(bodies[here]).strip()
            if ancestors:
                output[self.routes[name]] = self.topic(node, body)
                if len(body) > self.budgets[name]:
                    warnings.append(f"{name}: {len(body)} characters, target {self.budgets[name]}. "
                                    "Keep only decisions, pitfalls and differences.")
            else:
                front = yaml.safe_dump({k: node[k] for k in ("name", "description")},
                                       sort_keys=False, allow_unicode=True, width=10**6)
                root_body = self.root_body(body)
                output["SKILL.md"] = f"---\n{front}---\n\n{root_body}"
                if len(root_body) > ROOT_TARGET * 4:
                    warnings.append(f"SKILL.md: about {len(root_body)//4} tokens, "
                                    f"target {ROOT_TARGET}. Shorten examples or descriptions.")
        if dest.exists():
            shutil.rmtree(dest)
        (dest / DOCS).mkdir(parents=True)
        for path, content in output.items():
            (dest / path).write_text(content, encoding="utf-8")
        return {"root_tokens": len(root_body) // 4,
                "guide_tokens": sum(len(output[self.routes[n["name"]]]) for n, _, a
                                    in self.writers if a) // 4,
                "documents": len(self.docs)}


def cmd_generate(args) -> dict:
    out = Path(args.out)
    plan = load_plan(out)
    if problems := plan_problems(plan):
        return {"problems": problems}
    layout = Layout(plan)
    if unknown := set(args.only or ()) - {n["name"] for n, _, _ in layout.writers}:
        raise Error(f"no writable body for {', '.join(sorted(unknown))}: "
                    "choose the root or a generated guide")
    lengths = {}

    def job(item):
        node, here, ancestors = item
        redo = node["name"] in args.only if args.only else args.redo

        def prompt():
            value = layout.prompt(node, ancestors)
            lengths[here] = len(value)
            return value

        try:
            body = answer(out, f"{here}.md", prompt, "the markdown body of this file",
                          args.agent, redo)
        except Error as exc:
            return "problem", here, f"{here}: {exc}"
        if body is None:
            return "pending", here, str(out / "prompts" / f"{here}.md")
        if not body.strip():
            return "problem", here, f"{here}: empty answer"
        return "answered", here, body

    with ThreadPoolExecutor(args.jobs if args.agent else 1) as pool:
        results = list(pool.map(job, layout.writers))
    destination = out.parent.parent / "skills" if plan.get("scope") and out.parent.name == "builds" else out
    stats = layout.counts | {"prompt_chars": sum(lengths.values())}
    result = {"skill": str(destination / plan["skill"]["name"]), "stats": stats,
              "warnings": [], "problems": [v for kind, _, v in results if kind == "problem"]}
    if pending := [v for kind, _, v in results if kind == "pending"]:
        return result | {"pending": pending, "next": pending_note("generate")}
    if not result["problems"]:
        stats.update(layout.write({here: body for _, here, body in results}, destination,
                                  result["warnings"]))
        result["topics"] = len(layout.nodes) - 1
    return result


# --------------------------------------------------------------------------
# check / install
# --------------------------------------------------------------------------


def skill_files(root: Path, folder: str) -> list[Path]:
    """The files under <root>/<folder>, hidden ones (.DS_Store, ...) left out."""
    return sorted(p for p in (root / folder).rglob("*") if p.is_file() and not any(
        part.startswith(".") for part in p.relative_to(root).parts))


def check_tree(root: Path, warnings=None) -> list[str]:
    """Problems that keep a directory from being one spec-compliant skill.

    One SKILL.md, within the size limits, from which every file in references/
    is one hop away. Links in SKILL.md and `references/...` paths in it and in
    the topic guides (references/*.md) must exist; topic guides name files from
    the skill root, in backticks, not with links.
    Unresolved bundled source links are advisory.
    """
    if warnings is None:
        warnings = []
    skill_md = root / "SKILL.md"
    if not skill_md.is_file():
        return [f"{root}: no SKILL.md"]
    problems = [f"{root}: {e}" for e in validate(root.resolve())]
    problems += [f"{p}: one SKILL.md per skill (agents load only the root one): "
                 "make it a file in references/" for p in sorted(root.rglob("SKILL.md"))
                 if p != skill_md]
    text = skill_md.read_text(encoding="utf-8")
    if (n := len(text.splitlines())) > MAX_LINES:
        problems.append(f"{skill_md}: {n} lines (keep under {MAX_LINES})")
    body = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.DOTALL)
    if (tokens := len(body) // 4) > MAX_TOKENS:
        problems.append(f"{skill_md}: body is about {tokens} tokens (keep under {MAX_TOKENS}: "
                        "shorten the root body or the topic descriptions)")

    def paths(md: Path, text: str, links: bool) -> set[Path]:
        """Check the local paths a file names; return the ones that exist."""
        found = set()
        for href in parse_md(text)[1]:
            if not is_local(href):
                continue
            target = unquote(urlsplit(href).path)
            if not target:
                continue
            if not links:
                problems.append(f"{md}: link {href}: name files by their path from the skill "
                                "root, in backticks (`references/...`)")
            elif (md.parent / target).resolve().is_relative_to(root.resolve()) and (md.parent / target).exists():
                found.add((md.parent / target).resolve())
            else:
                problems.append(f"{md}: broken link {href}")
        for path in PATH_RE.findall(text):
            if (root / path).resolve().is_relative_to(root.resolve()) and (root / path).is_file():
                found.add((root / path).resolve())
            else:
                problems.append(f"{md}: {path} not found")
        return found

    reached = paths(skill_md, text, links=True)
    for ref in skill_files(root, "references"):
        if ref.resolve() not in reached:
            problems.append(f"{ref}: not linked from SKILL.md (every reference must be one "
                            "hop from it)")
        if ref.suffix == ".md" and ref.parent == root / "references":
            paths(ref, ref.read_text(encoding="utf-8"), links=False)
        elif ref.suffix == ".md" and ref.is_relative_to(root / DOCS):
            for token in parse(ref.read_text(encoding="utf-8")):
                for child in token.children or []:
                    url = child.attrGet("href") or child.attrGet("src")
                    if not local(url) or not (path := unquote(urlsplit(url).path)):
                        continue
                    target = (ref.parent / path).resolve()
                    if not target.is_relative_to(root.resolve()) or not target.is_file():
                        warnings.append(f"{ref}: unresolved source link {url}")
    return problems


def cmd_check(args) -> dict:
    root = Path(args.dir)
    warnings = []
    return {"skill": str(root), "references": len(skill_files(root, "references")),
            "problems": check_tree(root, warnings), "warnings": warnings}


def cmd_package(args) -> dict:
    """Zip a skill as <name>/... (the layout skill uploaders and `install` expect)."""
    src = Path(args.dir).resolve()
    warnings = []
    if problems := check_tree(src, warnings):
        return {"problems": problems, "warnings": warnings}
    base = Path(args.output).with_suffix("") if args.output else src.parent / src.name
    archive = shutil.make_archive(str(base), "zip", root_dir=src.parent, base_dir=src.name)
    return {"package": archive, "warnings": warnings}


def zip_skill_name(path: Path) -> str:
    """Name of the single top-level skill directory in a skill zip."""
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
    tops = {n.split("/")[0] for n in names}
    if len(tops) != 1 or f"{next(iter(tops))}/SKILL.md" not in names:
        raise Error(f"{path} is not a skill package (expected one <name>/SKILL.md)")
    return tops.pop()


# Project-local skill directories, by the agent config directory that holds them.
AGENT_DIRS = (".claude", ".agents", ".qwen", ".codex", ".gemini", ".opencode")


def project_skill_dirs(project: Path) -> list[Path]:
    """<project>/<agent-dir>/skills for every agent config directory in the project."""
    if not project.is_dir():
        raise Error(f"project not found: {project}")
    dirs = [project / d / "skills" for d in AGENT_DIRS if (project / d).is_dir()]
    if not dirs:
        raise Error(f"no agent directory ({', '.join(AGENT_DIRS)}) in {project}; "
                    "pass --to <project>/<agent-dir>/skills instead")
    return dirs


def install_one(src: Path, to: Path, force: bool) -> str:
    is_zip = src.suffix == ".zip"
    dest = to / (zip_skill_name(src) if is_zip else src.name)
    if dest.exists():
        if not force:
            raise Error(f"{dest} exists (use --force to replace it)")
        shutil.rmtree(dest)
    to.mkdir(parents=True, exist_ok=True)
    if is_zip:
        shutil.unpack_archive(src, to)  # zipfile drops absolute and ".." paths
    else:
        shutil.copytree(src, dest)
    return str(dest)


def cmd_install(args) -> dict:
    src = Path(args.dir).resolve()
    if src.suffix != ".zip" and not (src / "SKILL.md").is_file():
        raise Error(f"{src} is not a skill (no SKILL.md) nor a .zip package")
    if args.project and args.to:
        raise Error("pass --to or --project, not both")
    if args.project:
        targets = project_skill_dirs(Path(args.project).expanduser().resolve())
    else:
        targets = [Path(args.to or "~/.agents/skills").expanduser()]
    return {"installed": [install_one(src, to, args.force) for to in targets]}



def cmd_subjects(args):
    out = Path(args.out)
    if not (out / "subjects.json").is_file():
        raise Error("run build with your documentation sources first")
    catalog = subjects.read(out / "subjects.json")
    return {"catalog": str(out / "subjects.json"), "sources": catalog["sources"],
            "subjects": catalog["subjects"]}


def cmd_select(args):
    out = Path(args.out)
    catalog = subjects.read(out / "subjects.json")
    if bool(args.ids) == bool(args.file):
        raise Error("choose subject IDs or --file with a selection, not both")
    selection = subjects.read(Path(args.file)) if args.file else subjects.by_id(catalog, args.ids)
    scopes = subjects.validate(catalog, selection)
    subjects.save(out / "selection.json", selection)
    return {"selected": [s["name"] for s in scopes], "next": "repeat build with the same sources"}


def map_sources(args, out, warnings):
    sources = {}
    manifest = out / "sources.json"
    values = [src if "://" in src or src.startswith("git@") else str(Path(src).expanduser().resolve())
              for src in args.source]
    if manifest.exists() and subjects.read(manifest) != values:
        raise Error("workspace belongs to different sources or source order, use a fresh -o")
    out.mkdir(parents=True, exist_ok=True)
    subjects.save(manifest, values)
    for n, value in enumerate(values, 1):
        sid = f"source-{n}"
        work = out / "sources" / sid
        task = Namespace(**(vars(args) | {"source": value, "out": work}))
        fetched = cmd_fetch(task)
        if fetched.get("warnings"):
            warnings.append(f"{sid}: {fetched['warnings']}")
        task.root = fetched["root"]
        cmd_map(task)
        sources[sid] = subjects.read(work / "taxonomy.json")
    return sources


def build_subject(args, out, sources, catalog, scope):
    if "documents" not in scope:
        if any(scope.get(k) for k in ("instructions", "include", "exclude")):
            prompt = subjects.scope_prompt(catalog, scope)
            key = hashlib.sha256(prompt.encode()).hexdigest()[:12]
            path = f"scope/{scope['name']}-{key}"
            text = answer(out, path + ".json", prompt, "the document mapping", args.agent, False)
            if text is None:
                return {"pending": [str(out / "prompts" / (path + ".md"))]}
            try:
                scope["documents"] = json.loads(unfence(text))
            except ValueError as exc:
                raise Error(f"invalid scope answer {path}.json: {exc}") from exc
        else:
            scope["documents"] = subjects.primary(catalog, scope)
    subjects.validate(catalog, {"skills": [scope]})
    workspace = subjects.prepare(out, catalog, sources, scope)
    task = Namespace(**(vars(args) | {"out": workspace}))
    result = cmd_plan(task)
    if result.get("pending") or result.get("problems"):
        return result
    result.update(cmd_generate(task))
    if not result.get("pending") and not result.get("problems"):
        task.dir = result["skill"]
        checked = cmd_check(task)
        result["warnings"].extend(checked["warnings"])
        result["problems"] = checked["problems"]
    return result


def cmd_build(args) -> dict:
    out = Path(args.out)
    warnings = []
    sources = map_sources(args, out, warnings)
    catalog = subjects.discover(out, sources)
    selection_path = out / "selection.json"
    if args.selection:
        cmd_select(Namespace(out=out, ids=[], file=args.selection))
    if not selection_path.exists():
        return cmd_subjects(args) | {
            "selection_required": True, "warnings": warnings,
            "next": "Show subjects.md and ask which skills to build and what to include or "
                    "exclude. Run select with IDs or --file, then repeat build."}
    selection = subjects.read(selection_path)
    scopes = subjects.validate(catalog, selection)
    active = out / "active.json"
    names = [s["name"] for s in scopes]
    if active.exists():
        for name in set(subjects.read(active)) - set(names):
            if NAME_RE.fullmatch(name):
                subjects.archive_output(out, name)
    subjects.save(active, names)
    result = {"builds": {}, "skills": [], "pending": [], "problems": [],
              "warnings": warnings, "stats": {}}
    for scope in scopes:
        name = scope["name"]
        try:
            item = build_subject(args, out, sources, catalog, scope.copy())
        except Error as exc:
            item = {"problems": [str(exc)]}
        result["builds"][name] = item
        for key in ("pending", "problems", "warnings"):
            result[key].extend(item.get(key, []))
        for key, count in item.get("stats", {}).items():
            result["stats"][key] = result["stats"].get(key, 0) + count
        if not item.get("problems") and not item.get("pending"):
            result["skills"].append(item["skill"])
    if result["pending"]:
        result["next"] = pending_note("build")
    if result["problems"] or result["pending"] or not (args.to or args.project):
        return result
    if args.to and args.project:
        raise Error("pass --to or --project, not both")
    targets = project_skill_dirs(Path(args.project).expanduser().resolve()) if args.project else [
        Path(args.to).expanduser().resolve()]
    for target in targets:
        for src in result["skills"]:
            dest = target / Path(src).name
            if (dest.resolve() == Path(src).resolve() or dest.is_symlink()
                    or (dest.exists() and not dest.is_dir())
                    or (target.exists() and not target.is_dir())):
                result["problems"].append(f"invalid install destination: {dest}")
            elif dest.exists() and not args.force:
                result["problems"].append(f"{dest} exists (use --force to replace it)")
    if not result["problems"]:
        result["installed"] = [install_one(Path(src), dest, args.force)
                               for src in result["skills"] for dest in targets]
    return result


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main() -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="emit JSON")
    workspace = argparse.ArgumentParser(add_help=False)
    workspace.add_argument("-o", "--out", default="build",
                           help="workspace directory (default: build)")
    agent = argparse.ArgumentParser(add_help=False)
    agent.add_argument("--agent", metavar="COMMAND",
                       help='agent command that reads a prompt on stdin and prints the answer, '
                       'e.g. "claude -p" (default: none, write prompts for the calling agent)')
    agent.add_argument("--redo", action="store_true",
                       help="ignore saved answers and ask again")
    agent.add_argument("-j", "--jobs", type=int, default=4,
                       help="with --agent: skills written in parallel (default: 4)")

    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(required=True, metavar="command")

    source = argparse.ArgumentParser(add_help=False)
    source_help = "local docs, git repository, HTML site or direct Markdown/text URL"
    source.add_argument("--ref", help="git branch or tag (default: the repo's default branch)")
    source.add_argument("--path", help="docs directory or root .md inside the source")
    source.add_argument("--refresh", action="store_true", help="fetch again instead of reusing <out>/fetch")
    source.add_argument("--max-pages", type=int, default=500,
                        help="HTML or Markdown crawl limit including the start page (default: 500, "
                             "use 1 for a single document)")
    target = argparse.ArgumentParser(add_help=False)
    target.add_argument("--to", help="skills directory (default: ~/.agents/skills)")
    target.add_argument("--project", metavar="DIR", help="install into DIR/<agent-dir>/skills "
                        f"for each agent directory found ({', '.join(AGENT_DIRS)})")
    target.add_argument("--force", action="store_true", help="replace an existing install")

    p = sub.add_parser("fetch", parents=[common, workspace, source],
                       help="get the docs and find the root doc")
    p.add_argument("source", help=source_help)
    p.set_defaults(func=cmd_fetch)

    p = sub.add_parser("map", parents=[common, workspace], help="crawl docs into a taxonomy")
    p.add_argument("root", help="root markdown doc, e.g. docs/index.md")
    p.add_argument("--base-url", help="HTTP(S) docs directory for omitted files")
    p.set_defaults(func=cmd_map)

    p = sub.add_parser("subjects", parents=[common, workspace], help="show subjects from build")
    p.set_defaults(func=cmd_subjects)

    p = sub.add_parser("select", parents=[common, workspace], help="choose subjects for build")
    p.add_argument("ids", nargs="*", help="one or more numbers or IDs from subjects")
    p.add_argument("--file", help="JSON file with refined skill selections")
    p.set_defaults(func=cmd_select)

    p = sub.add_parser("plan", parents=[common, workspace, agent],
                       help="agent plans the skill's topics")
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("generate", parents=[common, workspace, agent],
                       help="agent writes SKILL.md and the topic guides")
    p.add_argument("--only", nargs="+", metavar="NAME",
                   help="(re)write only these topics (the root by the skill's name)")
    p.set_defaults(func=cmd_generate)

    p = sub.add_parser("check", parents=[common], help="validate a skill")
    p.add_argument("dir", help="skill directory (the one holding SKILL.md)")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("package", parents=[common], help="zip a skill into an installer")
    p.add_argument("dir", help="skill directory")
    p.add_argument("-o", "--output", help="zip path (default: <dir>.zip)")
    p.set_defaults(func=cmd_package)

    p = sub.add_parser("install", parents=[common, target], help="install a skill (directory or .zip)")
    p.add_argument("dir", metavar="src", help="skill directory or .zip from `package`")
    p.set_defaults(func=cmd_install)

    p = sub.add_parser("build", parents=[common, workspace, agent, source, target],
                       help="fetch + map + plan + generate + check (+ install with --to/--project)")
    p.add_argument("source", nargs="+", help=source_help)
    p.add_argument("--base-url", help="HTTP(S) docs directory for omitted files")
    p.add_argument("--selection", help="explicit user selection JSON for unattended builds")
    p.set_defaults(func=cmd_build, only=None)

    args = parser.parse_args()
    try:
        result = args.func(args)
    except Error as exc:
        print(f"skilltree: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for key, value in result.items():
            if key == "problems":
                continue
            if key == "subjects":
                print((Path(args.out) / "subjects.md").read_text(encoding="utf-8"))
            elif key == "builds":
                for name, item in value.items():
                    print(f"{name}: {item.get('plan', 'pending')} {item.get('stats', '')}")
            elif isinstance(value, list):
                print(f"{key}:" + "".join(f"\n  {v}" for v in value))
            else:
                print(f"{key}: {value}")
        for problem in result.get("problems", []):
            print(f"problem: {problem}", file=sys.stderr)
    return 1 if result.get("problems") else 0


if __name__ == "__main__":
    sys.exit(main())
