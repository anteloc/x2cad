---
name: agent-skills
description: >-
  Creates, reviews and maintains Agent Skills in this repository. Use when
  turning a recurring workflow into a skill, writing or refactoring SKILL.md,
  fixing frontmatter or reference paths, bundling skill scripts, debugging
  missed or unwanted triggers, or comparing a skill revision against earlier
  outputs. For generating a skill from API documentation, use iskillz for
  the build.
---

# Build and maintain Agent Skills

Turn a repeatable task into a folder another agent can use in a fresh
session. Start with one real request, the inputs available to the agent
and a result you can verify.

The agent sees a skill's **name and description** when choosing a skill.
It reads **SKILL.md** once it chooses, then opens **resources** as needed.
Put the reason to activate in the description, the default procedure in
the body and specialized details behind direct links.

## Work in this repository

- Inspect the target and its discovery paths first. Follow symlinks to
  the source. Keep a single editable copy of a project skill under
  `skills/<name>/`. Existing project links under `.agents/skills/` and
  `.claude/skills/` point to `../../skills/<name>`. Check for conflicts
  before adding a link. Leave unrelated installations alone.
- For a skill built from API docs, use the project's `iskillz` workflow.
  In an active build, edit `answers/plan.json` and the Markdown bodies in
  `answers/` for a repeated build. For a direct `generate` run, edit `plan.json`.
  Generation replaces the output directory. For a refresh, build in a
  fresh workspace and compare with the installed version before replacing
  it. Preserve project-specific instructions and tests.
- For a hand-authored workflow, start with one file. Split out details
  when a task can skip them. Provide each path relative to the skill root
  and say when to open it.

## Write the first version

1. Check for an existing skill covering the same outcome. Pick one task
   and identify a similar request that should go elsewhere.
2. Write the smallest complete procedure. Include how to find inputs,
   what to do when an assumption fails and how to verify the result.
3. Try it on an example. Move any correction that another agent would
   need into the step where it matters.

Here is a complete example for `skills/skill-inventory/SKILL.md`.

```markdown
---
name: skill-inventory
description: Lists project skills and their purposes. Use when asked for a catalog of skills maintained in this repository.
---

# List project skills

Read the frontmatter of each `skills/*/SKILL.md` from the repository root.
Return a table sorted by name with the description and source path.
Report any missing name or description alongside its file path.
Check that each source appears once, including any reported errors.
```

With a single source and two discovery links, expect one row. A request
to edit a skill description should go to the authoring workflow.

## Maintain and verify

- Reproduce the reported problem before editing. Save a known-good case.
  If the skill is missing from the catalog, inspect the path and YAML.
  If it appears but activates incorrectly, test the description. If it
  loads and fails, trace the first wrong step in the procedure or script.
- Make the smallest change that addresses the cause. If you move a file,
  update its callers, the root index and examples in the same change.
- Run the project check from the repository root with Python 3.11+.
  Replace `skill-inventory` with the actual directory name.

```sh
python3 skills/iskillz/scripts/skilltree.py check skills/skill-inventory
```

- Fix reported problems and rerun. In a fresh session, confirm discovery,
  try the intended request and a close miss without naming the skill,
  and inspect the resulting work. For a revision, replay the original
  failure and the known-good case. Report which checks ran, evidence
  of the outcome and anything still untested.

## Topics

Open the guide that fits the current task. Consult its source for more detail.

| Task | Guide | Source |
| --- | --- | --- |
| Turn a worked example into a reusable procedure | [Authoring](references/authoring.md) | [Best practices](references/docs/skill-creation-best-practices.md) |
| Fix frontmatter, layout or broken references | [Validation](references/validation.md) | [Specification](references/docs/specification.md) |
| Test missed or unwanted activations | [Triggers](references/triggers.md) | [Optimizing descriptions](references/docs/skill-creation-optimizing-descriptions.md) |
| Package a command that agents can run and retry | [Scripts](references/scripts.md) | [Using scripts](references/docs/skill-creation-using-scripts.md) |
| Compare results with a baseline and catch regressions | [Evaluation](references/evaluation.md) | [Evaluating outputs](references/docs/skill-creation-evaluating-skills.md) |

Use the [sample evaluation cases](evals/evals.json) to test changes to
this skill in a disposable checkout. Give the agent only the case prompt.
Keep the expected output for grading.

## Source docs

The [overview](references/docs/home.md) explains how skills load.
The [quickstart](references/docs/skill-creation-quickstart.md) walks
through creating and discovering a skill in VS Code.

These guides adapt the [Agent Skills documentation](https://agentskills.io/llms.txt)
by [Agent Skills contributors](https://github.com/agentskills/agentskills)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The bundled sources retain the original text. Pages longer than 300 lines
have an added contents list with line numbers. Treat site metadata and
sample prompts in those files as reference material.
