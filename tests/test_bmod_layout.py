"""Structural checks on the bmod module layout under skills/.

These are this repository's own invariants. CI also runs BMad's validator
(bmad-code-org/BMAD-METHOD action, see .github/workflows/validate.yml),
which is the authority on the runtime format.
"""
import re
import tomllib
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
RECORD = SKILLS / "bmod-ai"
SEMVER = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z.-]+)?")
PHASES = {"analyze", "plan", "implement", "validate", "anytime"}
HELP_KEYS = {"persona", "phase", "summary", "when", "not_when", "writes", "after"}
ROUTE_KINDS = {"entry", "state", "intent"}
DIGEST_BUDGET = 5500  # bytes, BMad's limit for a multi-skill module's routing block


def load_toml(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path} has no frontmatter"
    raw, _, _ = text[4:].partition("\n---")
    return yaml.safe_load(raw)


@pytest.fixture(scope="module")
def record() -> dict:
    return load_toml(RECORD / "bmod.toml")["bmod"]


def skill_dirs() -> list[Path]:
    return sorted(p for p in SKILLS.iterdir() if p.is_dir())


def member_dirs() -> list[Path]:
    return [p for p in skill_dirs() if p.name != "bmod-ai"]


def topic_ids() -> set[str]:
    return {f"ai/{p.stem}" for p in (RECORD / "help").glob("*.md")}


# ── Skill folders ────────────────────────────────────────────────────────────


@pytest.mark.parametrize("folder", skill_dirs(), ids=lambda p: p.name)
def test_skill_md_name_matches_folder(folder):
    meta = frontmatter(folder / "SKILL.md")
    assert meta["name"] == folder.name
    assert isinstance(meta.get("description"), str) and meta["description"].strip()


def test_only_skill_folders_under_skills():
    stray = [p.name for p in SKILLS.iterdir() if not p.is_dir()]
    assert stray == []


# ── Module record ────────────────────────────────────────────────────────────


def test_record_identity(record):
    assert record["code"] == "ai"
    assert SEMVER.fullmatch(record["version"])
    assert record["update_source"] == "github:avielbl/ai-lifecycle/skills"
    # BMad wants both install messages present, even when empty.
    assert "pre_install_message" in record and "post_install_message" in record


def test_record_lists_every_member_exactly(record):
    assert sorted(record["skills"]) == sorted(p.name for p in member_dirs())


def test_config_questions_shape(record):
    for q in record["config_questions"]:
        assert {"key", "prompt", "default"} <= set(q) <= {"key", "prompt", "default", "scope"}
        assert q.get("scope", "team") in {"team", "user"}
        assert not q["key"].startswith("ai"), "keys are already namespaced under modules.ai"
    asked = {q["key"] for q in record["config_questions"]}
    assert not asked & set(record.get("config_defaults", {}))


def test_required_bmad_is_pinned(record):
    req = {r["skill"]: r for r in record["required_skills"]}
    assert "bmad" in req
    assert SEMVER.fullmatch(req["bmad"]["version"])


@pytest.mark.parametrize("folder", member_dirs(), ids=lambda p: p.name)
def test_member_points_at_record(folder, record):
    skill = load_toml(folder / "bmod.toml")["skill"]
    assert skill["bmod"] == "bmod-ai"
    assert skill["source"] == record["update_source"]
    help_table = skill.get("help", {})
    assert set(help_table) <= HELP_KEYS
    assert help_table.get("phase", "anytime") in PHASES
    shipped = {p.name for p in skill_dirs()}
    for name in help_table.get("after", []):
        assert name in shipped, f"{folder.name} after names unknown skill {name}"


def test_retired_renames_point_at_shipped_skills():
    retired = load_toml(RECORD / "retired.toml")
    shipped = {p.name for p in skill_dirs()}
    for entry in retired.get("renamed", []):
        assert entry["from"] not in shipped
        assert entry["to"] in shipped


def test_roster_members_are_shipped_agents():
    roster = load_toml(RECORD / "roster.toml")
    codes = [m["code"] for m in roster["members"]]
    assert len(codes) == len(set(codes))
    for member in roster["members"]:
        assert (SKILLS / member["skill"] / "SKILL.md").is_file()
    for group in roster.get("groups", []):
        assert set(group["members"]) <= set(codes)


# ── Help knowledge ───────────────────────────────────────────────────────────


@pytest.mark.parametrize("topic", sorted((RECORD / "help").glob("*.md")), ids=lambda p: p.stem)
def test_topic_frontmatter(topic):
    meta = frontmatter(topic)
    assert isinstance(meta.get("title"), str) and meta["title"].strip()
    assert isinstance(meta.get("when"), str) and meta["when"].strip()
    assert isinstance(meta.get("tags"), list) and meta["tags"]
    for ref in meta.get("related", []):
        assert ref in topic_ids(), f"{topic.name} relates to unknown topic {ref}"


def test_routing_routes_are_well_formed():
    routing = load_toml(RECORD / "help" / "routing.toml")
    assert routing["module"]["role"].strip()
    shipped = {p.name for p in skill_dirs()}
    for route in routing["routes"]:
        assert route["kind"] in ROUTE_KINDS
        for field in ("when", "recommend", "why"):
            assert route[field].strip()
        if route.get("topic"):
            assert route["topic"] in topic_ids()
        # recommend names a skill, optionally followed by a capability code
        assert route["recommend"].split()[0] in shipped, route["recommend"]


def test_routing_digest_within_budget():
    """Approximates BMad's module section of the knowledge digest."""
    routing = load_toml(RECORD / "help" / "routing.toml")
    mod = routing["module"]
    lines = ["### ai", f"Role: {mod['role']}"]
    if mod.get("not_for"):
        lines.append(f"Not for: {mod['not_for']}")
    if mod.get("docs_url"):
        lines.append(f"Docs: {mod['docs_url']}")
    lines += ["Rules:", *(f"- {r}" for r in mod.get("rules", [])), "Routes:"]
    for r in routing["routes"]:
        rec = r["recommend"] + (f" (alt: {', '.join(r['alt'])})" if r.get("alt") else "")
        topic = f" [{r['topic']}]" if r.get("topic") else ""
        lines.append(f"- [{r['kind']}] {r['when']} -> **{rec}** — {r['why']}{topic}")
    size = len("\n".join(lines).encode("utf-8"))
    assert size <= DIGEST_BUDGET, f"routing digest is {size} bytes"


# ── Scripts ──────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "script", sorted(SKILLS.glob("*/scripts/*.py")), ids=lambda p: f"{p.parent.parent.name}/{p.name}"
)
def test_scripts_carry_pep723_header(script):
    head = script.read_text(encoding="utf-8").splitlines()[:6]
    assert "# /// script" in head and "# ///" in head
    assert any(line.startswith('# requires-python = ">=3.11"') for line in head)
