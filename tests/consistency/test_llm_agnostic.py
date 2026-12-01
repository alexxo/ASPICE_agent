"""Layer 2 — the framework names no LLM to run a session, and no secret outside
its one folder.

Every independent session starts with the command the person names in a
.env (tools/start_session_tool.py): no rulebook, prompt, tool or guide may
start one with a given agent's command or restrict it with a given tool's
flags, and the reviewer token lives in ~/.aspice_agent_secrets only. The
changelog records history and is left out; so is the line of the upgrade that
moves the token from its old folder, and an example setting in a .env, where
one agent's command is the person's choice like any other.
"""

import pytest

pytestmark = pytest.mark.layer2

EXCLUDE = (".venv", ".git", "node_modules", ".pytest_cache", "tests")
SUFFIXES = (".md", ".py", ".yml", ".yaml")

FORBIDDEN = ("claude -p", "allowedTools", "aspice_agent_reviewer_bot_token")
HISTORY = ("docs/CHANGELOG.md",)
UPGRADE = "mv ~/.aspice_agent_reviewer_bot_token ~/.aspice_agent_secrets/"


def test_no_session_is_tied_to_one_llm(repo_root):
    found = []
    for path in sorted(repo_root.rglob("*")):
        inner = path.relative_to(repo_root)
        name = inner.as_posix()
        if path.suffix not in SUFFIXES or not path.is_file() or name in HISTORY:
            continue
        if any(part in EXCLUDE for part in inner.parts):
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if UPGRADE in line or line.lstrip().startswith("QF_COMMAND_TO_START_"):
                continue
            found += [f"{name}:{number}: {word}" for word in FORBIDDEN if word in line]
    assert not found, "\n".join(found)


def test_every_prompt_asking_for_yaml_states_the_quoting_rule(repo_root):
    """An unquoted value with ': ' is no YAML, and a session's answer is lost (FB-4)."""
    asking = [
        p
        for p in sorted((repo_root / "agent").glob("*_prompt.md"))
        if "YAML list, nothing before or after it" in p.read_text(encoding="utf-8")
    ]
    assert len(asking) >= 4
    silent = [p.name for p in asking if "in double quotes" not in p.read_text(encoding="utf-8")]
    assert not silent, f"prompts without the quoting rule: {silent}"


def test_the_stories_prompt_says_how_to_cite_another_designs_decision(repo_root):
    """FB-6: 'decision:status-mapper D1' broke review.v1; the form is one word."""
    import re

    text = (repo_root / "agent" / "describe_design_prompt.md").read_text(encoding="utf-8")
    assert "`decision:status-mapper/D1`" in text
    schema = (repo_root / "contracts" / "review_contract.v1.schema.json").read_text()
    source = r"^(message|unit|decision):\S+$"
    assert json_pattern(source) in schema
    assert re.match(source, "decision:status-mapper/D1")


def json_pattern(pattern: str) -> str:
    """The pattern as a JSON string spells it."""
    return pattern.replace("\\", "\\\\")
