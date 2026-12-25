## Golden Rules (MANDATORY)

Always honour these when coding, documenting and, in general, on everything you will be producing here:

- **MAIN RULE: "works" beats everything else!**
- **KISS:** keep things simple, but not simplistic!
- **DO NOT reinvent the wheel!**
    - Follow **best practices**, in all analysis, design, implementation, testing and documenting.
    - **Ask** for **guidance** if in doubt.
- Make coding and documentation **intuitive:**
    - So **familiar** it's easy to **learn**.
    - So **simple** it's easy to **understand**.
    - So **idiomatic** it shows **how it's done**.
    - So **lean** there is **just what's needed**, no more no less.
- **Annotated for agents to follow:** code should be its own documentation as much as possible, add comments for agents only when required.
- **README.md** landing doc at the repo root:
   - Should **always** be tailored for **human coders**, not for **agents**.
   - Should **never** be edited by agents **unless** stated otherwise.
   - Should be **up to the point**.
   - Should be **didactical**, as if **explained** by a **very experienced coder**.
- **Favor installing** well-known, battle-tested **python packages** vs implementing ad-hoc solutions for common scenarios.
- **Ignore contents of:** folders `gallery/` and `out/`

## Where drawings go

- **`out/`** (untracked): every drawing or schematic you produce. Give each one its own folder holding its script and all its artifacts, such as `out/bank-vault/bank-vault.py`, `out/bank-vault/bank-vault.hgl` and its PNGs.
- **`examples/`**: drawings chosen as examples for agents to follow, one folder each, such as `examples/bank-vault/`. Add one only when asked. To copy or move a result there, copy or move its whole `out/<name>/` folder to `examples/<name>/`.
- **Never follow as examples:** the contents of `out/` and `gallery/`.
- **`tests/fixtures/`**: test data, not examples to follow. Change it only for the tests.

## How to make drawings

- **Schematics from photos:** follow [Schematics from photos](skills/x2cad-photo/SKILL.md#schematics-from-photos): describe the thing very thoroughly first, outline each photo, then combine it all into the final drawing. Use every document given, such as data sheets, and look up published sizes if none has them.
- **LEGO schematics:** a nice schematic soon beats a perfect build. Fix only geometry and stability issues that are obvious and easy, and write no LDraw files unless asked.

## Skills

- **`skills/x2cad-*`**: the skills that people install in their own projects, to use x2cad. They must work there: plain `uv run x2cad` commands without `--extra`, and links only to each other or to full URLs. `.agents/skills/` links to them, so change them only here.
- **`.agents/skills/`**: also has the skills for working on x2cad itself. Never name those `x2cad-*`.
- Run `uv sync --all-extras` once, so that the commands in the skills work in this repository.
