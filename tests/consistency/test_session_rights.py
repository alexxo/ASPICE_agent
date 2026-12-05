"""Layer 2 — the command lines of QUICKSTART step 8 start every session, and the
reviewer's line allows every framework tool its runbook runs.

The lines are what the person copies into the two .env files: a line the
launcher cannot read, or a reviewer line missing a tool the runbook names,
stops the sessions of every product that follows the guide.
"""

import re

import pytest

from tools.start_session_tool import SESSIONS, command_for, read_env

pytestmark = pytest.mark.layer2

PERMISSIONS = "--permission-mode dontAsk"


def _lines(repo_root, tmp_path):
    """The step 8 lines, as the launcher reads them from a .env."""
    text = (repo_root / "QUICKSTART.md").read_text(encoding="utf-8")
    step = text.split("### Step 8")[1].split("### Step 9")[0]
    claude = step.split("**With Claude Code**")[1].split("**With another LLM**")[0]
    env = tmp_path / ".env"
    env.write_text("\n".join(re.findall(r"^QF_COMMAND_TO_START_\S+=.*$", claude, re.M)))
    return read_env(env)


def _models(repo_root):
    """The models file QUICKSTART step 8 shows: it fills each line's {model}."""
    import yaml

    text = (repo_root / "QUICKSTART.md").read_text(encoding="utf-8")
    block = text.split("```yaml\nmodels:", 1)[1].split("```", 1)[0]
    return yaml.safe_load("models:" + block)["models"]


def test_the_models_file_of_the_guide_follows_its_contract(repo_root):
    from tools.validate_contract_tool import validate

    assert validate({"models": _models(repo_root)}, "llm_models_config") == []


def test_every_session_starts_from_the_lines_and_none_is_unrestricted(repo_root, tmp_path):
    values = _lines(repo_root, tmp_path)
    for session in SESSIONS:
        argv = command_for(session, values, "QUICKSTART step 8", _models(repo_root))("<prompt>")
        assert "<prompt>" in argv and PERMISSIONS in " ".join(argv), session
    fallbacks = {fallback for _, fallback in SESSIONS.values()}
    assert all("--allowedTools" not in values[name] for name in fallbacks)  # read-only


def test_no_session_runs_the_persons_own_hooks(repo_root, tmp_path):
    """FB-8: --setting-sources user loads the person's hooks, which run as shell
    commands outside the listed rights; every line turns them off."""
    values = _lines(repo_root, tmp_path)
    for session in SESSIONS:
        argv = command_for(session, values, "QUICKSTART step 8", _models(repo_root))("<prompt>")
        assert argv[argv.index("--settings") + 1] == '{"disableAllHooks":true}', session


def test_the_reviewer_may_run_every_framework_tool_of_its_runbook(repo_root, tmp_path):
    allowed = command_for(
        "reviewer", _lines(repo_root, tmp_path), "QUICKSTART step 8", _models(repo_root)
    )("p")[-1]
    runbook = (repo_root / "agent/run_reviewer_agent.md").read_text(encoding="utf-8")
    tools = set(re.findall(r"python <framework>/(\S+\.py)", runbook))
    assert tools
    missing = [t for t in sorted(tools) if f"Bash(python */.framework/{t} *)" not in allowed]
    assert not missing, missing


def test_the_reviewer_may_run_every_gh_command_of_its_runbook(repo_root, tmp_path):
    """FB-77: a line allows a command by its start, so a variable in front of
    `gh` was refused and no pull request was reviewed."""
    allowed = command_for(
        "reviewer", _lines(repo_root, tmp_path), "QUICKSTART step 8", _models(repo_root)
    )("p")[-1]
    starts = re.findall(r"Bash\((gh [^)*]*)\*\)", allowed)
    runbook = (repo_root / "agent/run_reviewer_agent.md").read_text(encoding="utf-8")
    commands = re.findall(r"`([^`]*\bgh [^`]*)`", runbook)
    assert commands
    refused = [c for c in commands if not any(c.startswith(s) for s in starts)]
    assert not refused, refused


def test_the_coder_may_run_every_git_command_of_its_prompt(repo_root, tmp_path):
    """FB-82: a command the prompt names but the line refuses is refused without a word."""
    allowed = command_for(
        "coder", _lines(repo_root, tmp_path), "QUICKSTART step 8", _models(repo_root)
    )("p")[-1]
    prompt = (repo_root / "agent/write_unit_code_prompt.md").read_text(encoding="utf-8")
    commands = set(re.findall(r"`(git [a-z]+)`", prompt))
    assert commands
    refused = [c for c in sorted(commands) if f"Bash({c} *)" not in allowed]
    assert not refused, refused
