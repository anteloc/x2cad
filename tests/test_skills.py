"""The skills in skills/ are installed in other projects, so they must not depend on this one."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
SKILLS = sorted(ROOT.glob("skills/*/SKILL.md"))


def test_the_drawing_skills_are_published():
    names = {
        "x2cad-architecture",
        "x2cad-bricks",
        "x2cad-drafting",
        "x2cad-dsl",
        "x2cad-photo",
        "x2cad-survey",
    }
    assert {skill.parent.name for skill in SKILLS} == names


@pytest.mark.parametrize("skill", SKILLS, ids=lambda skill: skill.parent.name)
def test_a_skill_works_outside_this_repository(skill):
    text = skill.read_text()
    assert f"\nname: {skill.parent.name}\n" in text
    assert len(text.split()) <= 800
    for doc in [skill, *skill.parent.glob("references/*.md")]:
        if doc != skill:
            assert f"references/{doc.name}" in text
        check_links(skill, doc)


def check_links(skill, doc):
    text = doc.read_text()
    # `uv run --extra` takes the extras of the project it runs in, which are not x2cad's.
    assert "--extra" not in text
    for name in re.findall(r"`(x2cad-[a-z]+)`", text):
        assert ROOT / "skills" / name / "SKILL.md" in SKILLS
    for ref in re.findall(r"`(references/[\w.-]+\.md)`", text):
        assert (skill.parent / ref).is_file()
    for link in re.findall(r"\]\(([^)]+)\)", text):
        if "://" in link:
            continue
        path, _, anchor = link.partition("#")
        target = (doc.parent / path).resolve() if path else doc
        assert target in SKILLS or (
            target.parent == skill.parent / "references" and target.is_file()
        ), f"{link} is not installed with the skills"
        headings = re.findall(r"^#+ (.+)$", target.read_text(), re.MULTILINE)
        slugs = {re.sub(r"[^\w -]", "", h).strip().lower().replace(" ", "-") for h in headings}
        assert not anchor or anchor in slugs, f"{link} has no such heading"


def test_agents_find_the_published_skills_in_this_repository():
    for skill in SKILLS:
        assert (ROOT / ".agents/skills" / skill.parent.name / "SKILL.md").samefile(skill)


def test_the_bricks_skill_has_the_current_examples():
    # Copies, as people get only the folder of the skill, and agents should not fetch code.
    copies = sorted((ROOT / "skills/x2cad-bricks/examples").iterdir())
    assert [copy.name for copy in copies] == ["brick-townhouse.py", "piston-engine.py", "tree.ldr"]
    for copy in copies:
        (original,) = ROOT.glob(f"examples/*/{copy.name}")
        assert copy.read_bytes() == original.read_bytes(), f"Copy {original} to {copy}"


def test_install_hints_do_not_point_to_pypi():
    # x2cad is not published there, so the name could belong to another package.
    for path in [ROOT / "README.md", *SKILLS, *ROOT.glob("src/x2cad/*.py")]:
        assert not re.search(r"(install|add) ['\"]?x2cad(?!\[[^]]+\] @ git)", path.read_text())
