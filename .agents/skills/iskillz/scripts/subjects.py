"""Subject discovery and scoped inputs for independent, resumable builds."""
import hashlib
import itertools
import json
import os
import re

from docsource import Error
from documents import excerpt, parse, sections

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Error(f"cannot read {path}: {exc}") from exc


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def identifier(text):
    return re.sub("[^a-z0-9]+", "-", text.lower()).strip("-") or "docs"


def pages(tree):
    if tree.get("path"):
        yield tree
    for child in tree.get("children", []):
        yield from pages(child)


def coverage(child, docs, catalog):
    """Share the limited preview space across pages, including the last one."""
    titles = [catalog["documents"][key]["title"] for key in docs]
    if len(docs) <= 3:
        headings = [[h[3:] for h in p["headings"] if h.startswith("## ")]
                    for p in pages(child)]
        titles.extend(h for row in itertools.zip_longest(*headings) for h in row if h)
    summary = ""
    for label in dict.fromkeys(titles):
        if len(summary) + len(label) > 235:
            return (summary or label[:235]) + "…"
        summary += (", " if summary else "") + label
    return summary


def discover(out, sources):
    """Use navigation groups first and present standalone pages separately."""
    catalog = {"sources": {}, "subjects": [], "documents": {}}
    groups, standalone = [], []
    names, ids = set(), set()
    for source, taxonomy in sources.items():
        root = taxonomy["tree"]
        catalog["sources"][source] = root["title"]
        for page in pages(root):
            key = source + "/" + page["path"]
            catalog["documents"][key] = {k: page[k] for k in ("title", "lines", "sections")}
        for child in [*root["children"], dict(root, children=[])]:
            docs = list(dict.fromkeys(source + "/" + p["path"] for p in pages(child)))
            if not docs:
                continue
            title = child["title"]
            label = identifier(title)
            sid = source + ":" + label
            i = 1
            while sid in ids:
                i += 1
                sid = f"{source}:{label}-{i}"
            ids.add(sid)
            product = identifier(root["title"])
            name = (product if label == product else f"{product}-{label}")[:64].rstrip("-")
            if name in names:
                stem = name[:48].rstrip("-")
                name = f"{stem}-{source}"
                for suffix in itertools.count(2):
                    if name not in names:
                        break
                    name = f"{stem}-{source}-{suffix}"
            names.add(name)
            group = bool(child["children"]) or not root["children"]
            (groups if group else standalone).append({
                "id": sid, "name": name, "title": title, "documents": docs,
                "coverage": coverage(child, docs, catalog), "standalone": not group})
    catalog["subjects"] = groups + standalone
    lines = ["# Subjects", ""]
    if len(sources) > 1:
        lines += [f"- {sid} — {title}" for sid, title in catalog["sources"].items()] + [""]
    for i, sub in enumerate(catalog["subjects"], 1):
        if i == len(groups) + 1:
            lines += ["", "## Standalone pages", ""]
        sub["number"] = i
        count = len(sub["documents"])
        unit = "page" if count == 1 else "pages"
        lines += [f"{i}. **{sub['title']}** (`{sub['id']}`, {count} {unit}) "
                  f"→ `{sub['name']}` — {sub['coverage']}"]
    save(out / "subjects.json", catalog)
    (out / "subjects.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return catalog


def options(catalog):
    return {key: sub for sub in catalog["subjects"] for key in (sub["id"], str(sub["number"]))}


def by_id(catalog, ids):
    choices = options(catalog)
    skills = []
    for key in ids:
        if key not in choices:
            raise Error(f"unknown subject {key!r}: see subjects.md")
        sub = choices[key]
        skills.append({"name": sub["name"], "subjects": [sub["id"]]})
    return {"skills": skills}


def strings(values):
    return isinstance(values, list) and all(isinstance(v, str) and v.strip() for v in values)


def primary(catalog, scope):
    choices = options(catalog)
    return {path: [] for sid in scope["subjects"] for path in choices[sid]["documents"]}


def validate(catalog, selection):
    """Enforce document allowlists. Natural-language constraints are resolved by the agent."""
    scopes = selection.get("skills") if isinstance(selection, dict) else None
    if not scopes or not isinstance(scopes, list):
        raise Error("selection requires a nonempty skills array")
    names = set()
    choices = options(catalog)
    for scope in scopes:
        if not isinstance(scope, dict):
            raise Error("each skill selection must be an object")
        name = scope.get("name")
        if not isinstance(name, str) or not NAME.fullmatch(name) or len(name) > 64 or name in names:
            raise Error(f"invalid or duplicate skill name {name!r}")
        names.add(name)
        unknown = set(scope) - {"name", "subjects", "include", "exclude", "instructions",
                                "documents", "support", "package_version"}
        if unknown:
            raise Error(f"{name}: unknown scope fields {sorted(unknown)}")
        ids = scope.get("subjects")
        if not strings(ids) or not ids or any(sid not in choices for sid in ids):
            raise Error(f"{name}: choose valid subject IDs from subjects.json")
        scope["subjects"] = [choices[sid]["id"] for sid in ids]
        for field in ("include", "exclude"):
            if not strings(scope.get(field, [])):
                raise Error(f"{name}: {field} must be a list of strings")
        if {s.strip().casefold() for s in scope.get("include", [])} & {
                s.strip().casefold() for s in scope.get("exclude", [])}:
            raise Error(f"{name}: clarify conflicting include and exclude instructions")
        for field in ("instructions", "package_version"):
            if not isinstance(scope.get(field, ""), str):
                raise Error(f"{name}: {field} must be a string")
        allowed = primary(catalog, scope)
        for field in ("documents", "support"):
            docs = scope.get(field, {})
            if not isinstance(docs, dict) or (field == "documents" and field in scope and not docs):
                raise Error(f"{name}: {field} must map document IDs to section ID arrays")
            for key, keep in docs.items():
                doc = catalog["documents"].get(key)
                if not doc or (field == "documents" and key not in allowed):
                    raise Error(f"{name}: {key} outside selected subjects or unknown")
                if not strings(keep) or set(keep) - set(doc["sections"]):
                    raise Error(f"{name}: invalid section selection for {key}: {keep}")
        if scope.get("support", {}).keys() & allowed.keys():
            raise Error(f"{name}: use documents for primary pages, support for other pages")
    return scopes


def scope_prompt(catalog, scope):
    """Only needed when a caller supplied prose without a document selection."""
    keys = primary(catalog, scope)
    docs = {key: catalog["documents"][key] for key in keys}
    return (
        "Resolve this user's scope into a JSON object mapping selected document IDs to "
        "arrays of heading IDs. Return only that mapping. Omit irrelevant pages. An empty "
        "array keeps a whole page. On mixed pages select only relevant heading subtrees "
        "and exclude dedicated unwanted sections. Incidental mentions may stay. "
        "If ambiguous ask the user before answering.\n"
        + json.dumps(scope, ensure_ascii=False) + "\n" + json.dumps(docs, ensure_ascii=False))


def feature_terms(text):
    """Give the planner a bounded sample of package extras, aliases and API names."""
    patterns = [
        r"\b[\w.-]+\[[\w,-]+\]",
        r"\b[a-z]+(?: [a-z]+)? \([a-z]{4,}\)",
        r"\b[A-Z][a-z]+[A-Z]{2,}\b",
        r"\b[A-Z][a-z]+(?:[A-Z][a-z]+)+\b",
    ]
    return list(dict.fromkeys(t for p in patterns for t in re.findall(p, text)))[:8]


def archive_output(out, name):
    """Keep retired skills available for comparison, outside the active output folder."""
    workspace = out / "builds" / name
    skill = out / "skills" / name
    if not (workspace / "taxonomy.json").is_file() or not (skill / "SKILL.md").is_file():
        return
    for i in itertools.count(1):
        dest = workspace / "previous" / f"skill-{i}"
        if not dest.exists():
            dest.mkdir(parents=True)
            skill.rename(dest / name)
            return


def prepare(out, catalog, sources, scope):
    """Build a filtered planning taxonomy. Archive stale answers instead of reusing them."""
    workspace = out / "builds" / scope["name"]
    workspace.mkdir(parents=True, exist_ok=True)
    roots, provenance, pages_in_scope = {}, {}, []
    docs = scope["documents"] | scope.get("support", {})
    for key, keep in docs.items():
        sid, _, rel = key.partition("/")
        tax = sources[sid]
        folder = (out / "sources" / sid / tax["docs_dir"]).resolve()
        src = (folder / rel).resolve()
        if not src.is_relative_to(folder) or not src.is_file():
            raise Error(f"invalid source document: {key}")
        roots[sid] = os.path.relpath(folder, workspace.resolve())
        info = tax.get("provenance", {})
        if info:
            provenance[sid] = info
        doc = catalog["documents"][key]
        content = excerpt(src.read_text(encoding="utf-8"), keep)
        heads = [("Tab " if level == 7 else "#" * level + " ") + title
                 for _, level, title, _ in sections(parse(content)) if level <= 3 or level == 7]
        pages_in_scope.append({"title": doc["title"], "path": key, "headings": heads,
                               "terms": feature_terms(content),
                               "lines": len(content.splitlines()),
                               "support": key in scope.get("support", {}),
                               "sha256": hashlib.sha256(content.encode()).hexdigest()})
    taxonomy = {"docs_dir": ".", "source_roots": roots, "provenance": provenance,
                "scope": scope, "sections": {k: v for k, v in docs.items() if v},
                "tree": {"title": scope["name"], "path": None, "children": pages_in_scope}}
    path = workspace / "taxonomy.json"
    # A new repository commit alone doesn't invalidate writing for unchanged passages.
    if path.exists() and (read(path) | {"provenance": provenance}) != taxonomy:
        archive_output(out, scope["name"])
        archive = workspace / "previous"
        i = 1
        while (archive / str(i)).exists():
            i += 1
        archive = archive / str(i)
        archive.mkdir(parents=True)
        for entry in ("answers", "prompts", "plan.json", "plan.md", "taxonomy.json"):
            if (workspace / entry).exists():
                (workspace / entry).rename(archive / entry)
    save(path, taxonomy)
    return workspace
