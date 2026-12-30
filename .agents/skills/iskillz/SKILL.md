---
name: iskillz
license: AGPL-3.0
description: >
  Builds independently installable agent skills from one or more documentation
  sites, Git repositories or local folders. Discovers subjects, lets the user
  choose and refine each skill's coverage, then generates and validates focused
  SKILL.md files, optional task guides and linked source documents. Use when
  asked to create skills from API, SDK or library docs, package or install a
  generated skill, or learn a large unfamiliar API for a project that lacks a
  suitable skill.
---

# Build skills from documentation

Build one skill per subject the user selects. Each skill works on its own.

Run `python3 <skill-dir>/scripts/skilltree.py` with Python 3.11+ from any
directory. Use `python` on Windows. The script installs missing dependencies
into `~/.cache/iskillz/venv` on first use. All commands support `--json`.

## Build for a project

1. Check for an existing skill first. If you identified a need for a new
   skill yourself, ask before starting. Choose the documentation version
   matching the project. Prefer a published site for generated Sphinx APIs.
2. Run `build` in a fresh temporary workspace outside the project. Supply
   one or more sources in a stable order. Add `--project DIR` or
   `--to SKILLS_DIR` when installation is requested.
3. **Show the subject catalog and collect the user's choices before planning.**
   Explain what each proposed skill would cover. Identify the source when
   titles repeat. Include standalone pages separately. Ask which subjects to
   build and what to include, exclude, split, merge or rename in each.
   Honor choices already given. Never default to building every subject.
4. Save the choices using `select` below. Repeat the same `build` command.
   For each `pending` prompt, read it and write the requested answer to the
   path at its end. Repeat until all selected skills pass validation. You do
   the planning and writing. Do not pass `--agent` yourself.
5. Inspect each skill against the user's scope, especially exclusions, the
   activation description, unresolved links and size warnings. Report the
   resulting skill paths and any installation destinations. Agents may need
   a new session to discover installed skills. To use one immediately, read
   its `SKILL.md` and follow the relevant link.

```bash
python3 <skill-dir>/scripts/skilltree.py build SOURCE_1 SOURCE_2 -o work
python3 <skill-dir>/scripts/skilltree.py subjects -o work
python3 <skill-dir>/scripts/skilltree.py select 1 3 -o work
python3 <skill-dir>/scripts/skilltree.py build SOURCE_1 SOURCE_2 -o work
```

## Refine each selection

For custom choices write a selection file and run
`select --file choices.json -o work` instead of selecting by number.
Use subject IDs and document paths from `work/subjects.json`. Preserve the
user's exact instructions. Use separate entries to split a subject and
multiple subject IDs in one entry to merge. Give each skill a distinct name.

For example, the user selects API Reference and excludes C functions and
memory ownership. Keep the classes and options catalogs and only the
constants and data structures sections from the C API page.

```json
{
  "skills": [{
    "name": "moonshine-api-reference",
    "subjects": ["source-1:api-reference"],
    "instructions": "Exclude C functions and memory ownership.",
    "include": ["Classes", "Options", "Constants", "Data structures"],
    "exclude": ["C functions", "Memory ownership"],
    "documents": {
      "source-1/api/classes.md": [],
      "source-1/api/options.md": [],
      "source-1/api/c-api.md": ["c-api/constants", "c-api/data-structures"]
    }
  }]
}
```

- `documents` lists permitted primary pages. An empty array keeps the whole
  page. Section IDs keep a heading and its descendants, including any
  language tabs. Select only the relevant subtrees of mixed documents.
  Incidental mentions in retained passages are fine. Omit dedicated
  coverage of excluded material throughout the skill.
- If you leave out `documents`, plain selections use the subject's pages.
  Refinements in prose produce a scope-resolution prompt before planning.
  Ask the user only if their constraints conflict or are ambiguous.
- Add optional `support` using the same mapping for necessary pages outside
  the subject. Consider installation, licensing or comparisons that inform
  a decision. Keep support within scope. Set `package_version` only when
  verified against the package source.
- `build --selection choices.json` accepts an explicit selection in advance.
  Even a command-line `--agent "COMMAND"` build waits for user selection
  when none is supplied. The external command reads prompts on stdin and
  returns answers on stdout.

## Workspace and retries

| Command | Behavior |
| --- | --- |
| `fetch SOURCE` | Read Markdown or other text URLs directly. Convert HTML and local reStructuredText with bundled pandoc. |
| `map ROOT.md` | Read navigation or crawl Markdown links. Save taxonomy JSON and Mermaid. |
| `subjects` | Redisplay the numbered catalog from `build`. |
| `select IDS...` | Save the selection for the next build. |
| `plan` | Follow [planning](references/planning.md) to group selected docs into tasks. |
| `generate` | Follow [writing](references/writing.md) for the root and necessary guides. |
| `check DIR` | Validate metadata, size, one-hop navigation, paths and source links. |
| `package DIR` | Check and zip one skill with its top-level folder. |
| `install DIR_OR_ZIP` | Copy one skill to `--to` or `--project`. Existing installs require `--force`. |

`build` accepts local files or folders, Git repositories, GitHub/GitLab
tree or blob URLs, HTML sites and direct text URLs. Markdown and explicit
`llms.txt` indexes follow same-host links breadth-first, trying `.md` for
extensionless links. The crawl stays under the index's matching directory
when linked (for example `cookbooks.md` → `cookbooks/`), otherwise under its
parent directory. Use `--max-pages 1` for a single page. Other plain text
URLs supply one document. Use `--ref` and `--path` for Git,
`--max-pages` for sites (default 500), `--refresh` to refetch remote sources,
and `--base-url` for a local docs directory's upstream URL. Source flags
apply to all sources. Prefer versioned URLs for different releases.

Each source has a taxonomy under `work/sources/source-N/`. Show the user
`subjects.md` and the relevant `plan.md` diagrams. Each skill's plan,
prompts and answers live under `work/builds/NAME/`. Edit `answers/plan.json`
and the Markdown answers there for lasting corrections. Changed scopes or
inputs archive stale answers under `previous/`. Rebuild only with the same
sources in the same order. Keep the workspace until outputs are saved.

`generate -o work/builds/NAME --only TOPIC` requests a fresh guide. Use the
skill name for the root. `--redo` re-requests all answers for the command.
Standalone `fetch`, `map`, `plan` and `generate` also support the original
single-skill workspace format. Direct generation reads `plan.json`.

Outputs under `work/skills/NAME/` are rebuilt from scratch. Source-free
groups are headings. Short pages and catalogs usually open directly.
`references/docs/` keeps source text with repaired destinations, labeled
excerpts and numbered contents for long pages. The root links every file.
For unresolved source links, supply an upstream URL or include the missing
document when appropriate. Fix broken generated navigation before packaging.

`--project` installs into each existing agent directory in the project
(`.agents`, `.claude`, `.codex`, `.gemini`, `.opencode`, `.qwen`).
If none exists, use `--to DIR/.agents/skills` or the agent's equivalent.

See [adding tools](references/adding-tools.md) to extend the CLI.
