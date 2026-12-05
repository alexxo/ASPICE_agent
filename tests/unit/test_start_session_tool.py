"""tools/start_session_tool.py — any LLM, and a session sees only what its role may read."""

import json
import shlex
import sys
from pathlib import Path

import pytest
from product_builder import (
    QF,
    build_python_product,
    commit_all,
    install_plugins,
    ledger_rows,
    write_all_code,
    write_all_tests_and_stubs,
)

from tools import start_session_tool
from tools.read_product_config_tool import read_product_config
from tools.start_session_tool import (
    SessionError,
    command_for,
    labelled,
    read_env,
    session_env,
    unwrap,
)
from tools.write_cost_ledger_tool import costs_folder


def test_a_env_file_is_read_as_names_and_values(tmp_path):
    env = tmp_path / ".env"
    env.write_text(
        "# the author's sessions\n\n"
        "QF_COMMAND_TO_START_AUTHOR_SESSIONS=claude -p {prompt}\n"
        "export OPENAI_API_KEY='sk-test'\n"
        'QUOTED="a b"\n'
        "not a setting\n"
    )
    assert read_env(env) == {
        "QF_COMMAND_TO_START_AUTHOR_SESSIONS": "claude -p {prompt}",
        "OPENAI_API_KEY": "sk-test",
        "QUOTED": "a b",
    }
    assert read_env(tmp_path / "missing.env") == {}


@pytest.mark.parametrize(
    "line", ["QF_COSTS_DIR=/a b", "export QF_COSTS_DIR='/a b'", ' QF_COSTS_DIR = "/a b"']
)
def test_the_ledger_folder_is_read_as_the_sessions_read_it(tmp_path, monkeypatch, line):
    """The status line cannot import this tool (the standard library only):
    its own reading of QF_COSTS_DIR gives what read_env gives."""
    monkeypatch.delenv("QF_COSTS_DIR", raising=False)
    (tmp_path / ".env").write_text(f"# costs\n{line}\n")
    assert costs_folder(tmp_path) == read_env(tmp_path / ".env")["QF_COSTS_DIR"] == "/a b"


def test_a_session_takes_its_own_command_else_its_sides():
    values = {
        "QF_COMMAND_TO_START_AUTHOR_SESSIONS": "claude -p {prompt}",
        "QF_COMMAND_TO_START_TESTER_SESSION": "codex exec --model gpt-5 {prompt}",
    }
    prompt = "Write the 'tests' of component auth-service"
    tester = command_for("tester", values, ".env")(prompt)
    assert tester == ["codex", "exec", "--model", "gpt-5", prompt]  # one argument, quotes kept
    assert command_for("coder", values, ".env")("go") == ["claude", "-p", "go"]


def test_no_llm_is_the_default():
    with pytest.raises(SessionError) as err:
        command_for("clarify", {}, "the product's .env")
    said = str(err.value)
    assert "QF_COMMAND_TO_START_AUTHOR_SESSIONS" in said and "the product's .env" in said
    with pytest.raises(SessionError, match="no {prompt}"):
        command_for("reviewer", {"QF_COMMAND_TO_START_REVIEW_SESSIONS": "gemini"}, "~/.env")


MODELS = {
    "models": {
        task: f"model-of-{task}"
        for task in (
            "orchestrator",
            "clarify",
            "tester",
            "coder",
            "reviewer",
            "describe_tests",
            "describe_design",
            "expect_cases",
            "approver_bot",
        )
    }
}


def test_each_task_takes_its_model_from_the_one_file(tmp_path):
    """D6 A: llm_models_config.yaml names every task's model; {model} is filled."""
    import yaml

    from tools.start_session_tool import read_llm_models

    (tmp_path / "llm_models_config.yaml").write_text(yaml.safe_dump(MODELS))
    models = read_llm_models(tmp_path)
    values = {"QF_COMMAND_TO_START_AUTHOR_SESSIONS": "claude --model {model} -p {prompt}"}
    tester = command_for("tester", values, ".env", models)("go")
    assert tester == ["claude", "--model", "model-of-tester", "-p", "go"]
    assert command_for("coder", values, ".env", models)("go")[2] == "model-of-coder"


def test_a_model_slot_and_the_file_go_together():
    """No model guessed: a slot without the file, or the file without a slot, stops."""
    models = MODELS["models"]
    with pytest.raises(SessionError, match="no llm_models_config.yaml"):
        command_for("coder", {"QF_COMMAND_TO_START_CODER_SESSION": "c -m {model} {prompt}"}, "e")
    with pytest.raises(SessionError, match="names no {model}") as err:
        command_for("coder", {"QF_COMMAND_TO_START_CODER_SESSION": "c {prompt}"}, "e", models)
    assert "model-of-coder" in str(err.value)


def test_the_models_file_is_read_as_merged_on_a_branch(tmp_path):
    """The person's side reads the file from the default branch: a change on a branch
    does not reach it before the merge."""
    import subprocess

    import yaml

    from product_builder import commit_all

    from tools.start_session_tool import read_llm_models

    subprocess.run(["git", "init", "-q", "-b", "main", str(tmp_path)], check=True)
    (tmp_path / "llm_models_config.yaml").write_text(yaml.safe_dump(MODELS))
    commit_all(tmp_path, "the models")
    subprocess.run(["git", "-C", str(tmp_path), "checkout", "-q", "-b", "weaker"], check=True)
    weaker = {"models": {**MODELS["models"], "reviewer": "a-small-model"}}
    (tmp_path / "llm_models_config.yaml").write_text(yaml.safe_dump(weaker))
    commit_all(tmp_path, "a weaker reviewer")
    assert read_llm_models(tmp_path)["reviewer"] == "a-small-model"
    assert read_llm_models(tmp_path, "main")["reviewer"] == "model-of-reviewer"
    assert read_llm_models(tmp_path, "no-such-branch") is None


def test_a_models_file_that_breaks_its_contract_stops(tmp_path):
    from tools.start_session_tool import read_llm_models

    (tmp_path / "llm_models_config.yaml").write_text("models:\n  coder: gpt-5\n")
    with pytest.raises(SessionError, match="breaks llm_models_config.v1"):
        read_llm_models(tmp_path)


def test_the_keys_reach_the_session_and_the_tokens_never_do(monkeypatch):
    monkeypatch.setenv("QF_HOST_TOKEN", "reviewer-token")
    monkeypatch.setenv("GH_TOKEN", "gh-token")
    env = session_env({"OPENAI_API_KEY": "sk-test", "QF_HOST_TOKEN": "in-the-env-file"})
    assert env["OPENAI_API_KEY"] == "sk-test"
    assert "QF_HOST_TOKEN" not in env and "GH_TOKEN" not in env


def test_a_session_carries_its_kind_stage_and_pull_request_for_the_cost_dashboard():
    tab = {"OTEL_RESOURCE_ATTRIBUTES": "qf.scope=product,qf.session=watcher"}
    assert labelled(tab, "reviewer", 41)["OTEL_RESOURCE_ATTRIBUTES"] == (
        "qf.scope=product,qf.session=watcher,"
        "qf.kind=reviewer,qf.stage=quality_assurance,qf.pr=41"
    )
    assert labelled({}, "coder")["OTEL_RESOURCE_ATTRIBUTES"] == (
        "qf.kind=coder,qf.stage=unit_construction"
    )


@pytest.mark.parametrize("found", ["wp_publisher", "started-by-hand"])
def test_a_session_is_labelled_with_its_own_product_whatever_a_env_file_says(tmp_path, found):
    product = tmp_path / "Create_00_Input_excel"
    product.mkdir()
    attributes = f"qf.scope=product,qf.product={found},qf.session=watcher"
    tab = {"OTEL_RESOURCE_ATTRIBUTES": attributes}
    assert labelled(tab, "reviewer", 7, product)["OTEL_RESOURCE_ATTRIBUTES"] == (
        "qf.scope=product,qf.session=watcher,qf.product=Create_00_Input_excel,"
        "qf.kind=reviewer,qf.stage=quality_assurance,qf.pr=7"
    )


RESULT = {
    "type": "result",
    "is_error": False,
    "result": "```yaml\n- question: What is a failed attempt?\n```",
    "total_cost_usd": 0.84,
    "modelUsage": {
        "claude-sonnet-5-5": {
            "inputTokens": 3,
            "outputTokens": 400,
            "cacheReadInputTokens": 9000,
            "cacheCreationInputTokens": 1200,
            "costUSD": 0.84,
        }
    },
}


def test_claudes_result_object_is_read_as_its_answer_and_other_output_as_it_is():
    assert unwrap(json.dumps(RESULT)) == (RESULT["result"], RESULT)
    warned = "a warning\n" + json.dumps(RESULT) + "\n"
    assert unwrap(warned)[0] == "a warning\n" + RESULT["result"]
    assert unwrap("plain answer\n") == ("plain answer\n", None)
    assert unwrap('{"type": "other"}') == ('{"type": "other"}', None)


# ── the sessions, played by a script standing in for the LLM ────────────────

PYTHON = shlex.quote(sys.executable)

TESTER = """
import os, pathlib, sys
prompt = sys.argv[1]
files = sorted(p.as_posix() for p in pathlib.Path('.').rglob('*') if p.is_file())
code = [f for f in files if f.startswith('src/') and not pathlib.Path(f).name.startswith('test_')]
assert not code, code  # no code file, also where the code exists
assert 'src/auth_service/test_check_credentials.py' in files  # the tests are there
assert '.env' not in files
assert 'QF_HOST_TOKEN' not in os.environ and os.environ['OPENAI_API_KEY'] == 'sk-test'
assert 'component auth-service' in prompt
rules = [w.rstrip('.') for w in prompt.split() if w.startswith('.qf/sessions/rules/')]
assert len(rules) == 4 and all(pathlib.Path(r).is_file() for r in rules), rules
pathlib.Path('src/auth_service/test_lock_account.py').write_text('# @unit[lock-account]\\n')
pathlib.Path('src/auth_service/lock_account.py').write_text('# @unit[lock-account]\\n')
pathlib.Path('src/auth_service/check_credentials.py').write_text('# a stub over the code\\n')
pathlib.Path('src/auth_service/test_open_session.py').unlink()
pathlib.Path('src/web_app/test_other.py').write_text('# another component\\n')
pathlib.Path('README.md').write_text('changed')
print('tests written')
"""


@pytest.fixture
def built(tmp_path):
    """A product with its code and tests committed: stage 5 comes back after the code."""
    root = build_python_product(tmp_path / "product")
    install_plugins(root)
    write_all_tests_and_stubs(root)
    write_all_code(root)
    (root / ".gitignore").write_text((root / ".gitignore").read_text() + ".env\n")
    commit_all(root, "feat: the units REQ-0047")
    return root


def _session(root, tmp_path, script, monkeypatch):
    (tmp_path / "llm.py").write_text(script)
    (root / ".env").write_text(
        f"QF_COMMAND_TO_START_AUTHOR_SESSIONS={PYTHON} {tmp_path / 'llm.py'} {{prompt}}\n"
        "OPENAI_API_KEY=sk-test\n"
    )
    monkeypatch.setenv("QF_HOST_TOKEN", "reviewer-token")
    monkeypatch.setattr(start_session_tool, "prove_coder", lambda config: {})  # its own tests


def test_the_tester_never_sees_the_code_and_only_its_files_come_back(
    built, tmp_path, monkeypatch, capsys
):
    _session(built, tmp_path, TESTER, monkeypatch)
    code_before = (built / "src/auth_service/check_credentials.py").read_text()
    args = ["--session", "tester", "--component", "auth-service", "--root", str(built)]
    assert start_session_tool.main(args) == 1  # it wrote what its role may not
    report = json.loads(capsys.readouterr().out)
    assert report["brought_back"] == [
        "src/auth_service/lock_account.py",  # the stub of a new unit
        "src/auth_service/test_lock_account.py",
        "src/auth_service/test_open_session.py",  # a retired test, removed
    ]
    assert report["refused"] == ["README.md", "src/web_app/test_other.py"]
    assert report["skipped"] == ["src/auth_service/check_credentials.py"]
    assert (built / "src/auth_service/check_credentials.py").read_text() == code_before
    assert (built / "src/auth_service/lock_account.py").is_file()
    assert not (built / "src/auth_service/test_open_session.py").exists()
    assert not (built / "src/web_app/test_other.py").exists()
    assert "tests written" in (built / ".qf/sessions/tester-auth-service.log").read_text()


def test_a_tester_writing_only_its_files_ends_clean(built, tmp_path, monkeypatch, capsys):
    clean = TESTER.split("pathlib.Path('src/auth_service/check_credentials.py')")[0]
    _session(built, tmp_path, clean + "print('tests written')\n", monkeypatch)
    args = ["--session", "tester", "--component", "auth-service", "--root", str(built)]
    assert start_session_tool.main(args) == 0
    assert json.loads(capsys.readouterr().out)["refused"] == []


CLARIFIER = """
import pathlib, sys
allowed = sys.argv[2:]
files = sorted(p.as_posix() for p in pathlib.Path('.').rglob('*') if p.is_file())
assert files and all(any(f.startswith(a) for a in allowed) for f in files), files
assert all(f in sys.argv[1] for f in files), files  # FB-93: every file named, none guessed
assert sys.argv[1].startswith('Check these: REQ-0047 criterion 1')
print('```yaml')
print('- question: What is a failed attempt?')
print('```')
"""


def test_clarify_sees_the_requirements_glossary_and_diagrams_only(
    built, tmp_path, monkeypatch, capsys
):
    paths = QF["paths"]
    allowed = " ".join(paths[k] for k in ("requirements_dir", "glossary_file", "diagrams_dir"))
    _session(built, tmp_path, CLARIFIER, monkeypatch)
    env = (built / ".env").read_text().replace("{prompt}", "{prompt} " + allowed)
    (built / ".env").write_text(env)
    args = ["--session", "clarify", "--task", "Check these: REQ-0047 criterion 1"]
    assert start_session_tool.main([*args, "--root", str(built)]) == 0
    report = json.loads(capsys.readouterr().out)
    questions = built / report["questions"]
    assert questions.read_text() == "- question: What is a failed attempt?\n"


def test_a_clarify_answer_that_is_no_list_of_questions_fails(built, tmp_path, monkeypatch, capsys):
    """FB-93: a session that found nothing answered in prose, and the run looked
    done; an empty list, no question at all, is an answer."""
    _session(built, tmp_path, "print('I could not list the folder.')\n", monkeypatch)
    args = ["--session", "clarify", "--task", "Check these", "--root", str(built)]
    assert start_session_tool.main(args) == 1
    assert "no list of questions" in json.loads(capsys.readouterr().out)["problem"]
    _session(built, tmp_path, "print('[]')\n", monkeypatch)
    assert start_session_tool.main(args) == 0


CODER = """
import pathlib, sys
assert pathlib.Path.cwd().resolve() == pathlib.Path(sys.argv[2]).resolve()
prompt = sys.argv[1]
assert 'component web-app' in prompt and 'derive_unit_code_plugin/SKILL.md' in prompt
print('code written')
"""


def test_the_coder_works_in_the_product(built, tmp_path, monkeypatch, capsys):
    _session(built, tmp_path, CODER, monkeypatch)
    env = (built / ".env").read_text().replace("{prompt}", "{prompt} " + str(built))
    (built / ".env").write_text(env)
    args = ["--session", "coder", "--component", "web-app", "--root", str(built)]
    assert start_session_tool.main(args) == 0
    assert "code written" in (built / ".qf/sessions/coder-web-app.log").read_text()


def test_the_coder_runs_the_stack_in_the_products_toolchain(built, tmp_path, monkeypatch):
    """FB-80: the coder runs the stack's checks and suites, so the toolchain the
    product's .env names is first on its PATH."""
    script = CODER + "import os\nassert os.environ['PATH'].split(os.pathsep)[0].endswith('tc')\n"
    _session(built, tmp_path, script, monkeypatch)
    env = (built / ".env").read_text().replace("{prompt}", "{prompt} " + str(built))
    (built / ".env").write_text(env + "QF_PATH_TO_PRODUCT_TOOLCHAIN=tc\n")
    args = ["--session", "coder", "--component", "web-app", "--root", str(built)]
    assert start_session_tool.main(args) == 0


def test_without_a_command_nothing_starts(built, capsys):
    args = ["--session", "tester", "--component", "auth-service", "--root", str(built)]
    assert start_session_tool.main(args) == 2
    assert "QF_COMMAND_TO_START_AUTHOR_SESSIONS" in capsys.readouterr().err
    assert not (Path(built) / ".qf/sessions").exists()


RETRY = """
import pathlib, sys
assert 'retry' in sys.argv[1] and '.qf/sessions/findings.md' in sys.argv[1]
assert '20 expected cases have no test' in pathlib.Path('.qf/sessions/findings.md').read_text()
print('tests written')
"""


def test_a_retry_hands_the_tester_the_reviewers_findings(built, tmp_path, monkeypatch, capsys):
    """FB-78: the findings sit under .qf/reviews/, which the tester's copy of
    the head never holds."""
    _session(built, tmp_path, RETRY, monkeypatch)
    (built / ".qf/reviews").mkdir(parents=True)
    (built / ".qf/reviews/32-de9697f-findings.md").write_text("20 expected cases have no test\n")
    args = ["--session", "tester", "--component", "auth-service", "--root", str(built)]
    findings = ["--findings", ".qf/reviews/32-de9697f-findings.md"]
    assert start_session_tool.main([*args, *findings]) == 0
    assert json.loads(capsys.readouterr().out)["brought_back"] == []  # the findings stay out


def test_a_retry_names_the_findings_to_the_coder(built, tmp_path, monkeypatch, capsys):
    script = CODER + "assert 'retry' in prompt and '.qf/reviews/f.md' in prompt\n"
    _session(built, tmp_path, script, monkeypatch)
    env = (built / ".env").read_text().replace("{prompt}", "{prompt} " + str(built))
    (built / ".env").write_text(env)
    (built / ".qf/reviews").mkdir(parents=True)
    (built / ".qf/reviews/f.md").write_text("finding\n")
    args = ["--session", "coder", "--component", "web-app", "--findings", ".qf/reviews/f.md"]
    assert start_session_tool.main([*args, "--root", str(built)]) == 0


def test_a_retry_hands_the_tester_the_coders_report(built, tmp_path, monkeypatch, capsys):
    """FB-83: a test the coder holds wrong, or a lint error in a test file, goes
    back to the tester through the same file."""
    script = RETRY.replace("20 expected cases have no test", "E501 in test_publish_page.py:17")
    _session(built, tmp_path, script, monkeypatch)
    (built / ".qf/sessions").mkdir(parents=True)
    (built / ".qf/sessions/coder-auth-service.log").write_text("E501 in test_publish_page.py:17\n")
    args = ["--session", "tester", "--component", "auth-service", "--root", str(built)]
    findings = ["--findings", ".qf/sessions/coder-auth-service.log"]
    assert start_session_tool.main([*args, *findings]) == 0


def test_a_findings_file_that_is_not_there_starts_nothing(built, tmp_path, monkeypatch, capsys):
    _session(built, tmp_path, RETRY, monkeypatch)
    args = ["--session", "tester", "--component", "auth-service", "--findings", "nowhere.md"]
    assert start_session_tool.main([*args, "--root", str(built)]) == 2
    assert "No findings file" in capsys.readouterr().err


def test_each_session_adds_its_cost_to_the_ledger(built, tmp_path, monkeypatch, capsys):
    """Claude's result object: the answer is read as text, the cost is kept."""
    script = (
        "import json, os\n"
        "assert 'qf.kind=clarify,qf.stage=requirements' in os.environ['OTEL_RESOURCE_ATTRIBUTES']\n"
        f"print(json.dumps({RESULT!r}))\n"
    )
    _session(built, tmp_path, script, monkeypatch)
    costs = tmp_path / "costs"
    (built / ".env").write_text((built / ".env").read_text() + f"QF_COSTS_DIR={costs}\n")
    args = ["--session", "clarify", "--task", "Check these", "--root", str(built)]
    assert start_session_tool.main(args) == 0
    assert (built / ".qf/sessions/clarify.yaml").read_text() == (
        "- question: What is a failed attempt?\n"
    )
    (row,) = ledger_rows(costs)
    shown = ("product", "pr", "branch", "stage", "kind", "llm", "model", "cost_usd", "timed_out")
    assert {k: row[k] for k in shown} == {
        "product": "product",  # no origin: the folder's name
        "pr": None,
        "branch": "feature/REQ-0047-lockout",
        "stage": "requirements",
        "kind": "clarify",
        "llm": Path(sys.executable).name,  # the command's first word
        "model": "claude-sonnet-5-5",
        "cost_usd": 0.84,
        "timed_out": 0,
    }
    assert row["cache_read_tokens"] == 9000 and row["seconds"] >= 0


def test_without_a_costs_folder_no_ledger_is_written(built, tmp_path, monkeypatch, capsys):
    _session(built, tmp_path, CODER, monkeypatch)
    env = (built / ".env").read_text().replace("{prompt}", "{prompt} " + str(built))
    (built / ".env").write_text(env)
    monkeypatch.delenv("QF_COSTS_DIR", raising=False)
    args = ["--session", "coder", "--component", "web-app", "--root", str(built)]
    assert start_session_tool.main(args) == 0
    assert not list(tmp_path.rglob("costs.sqlite"))


def test_the_tester_is_told_where_its_components_requirements_are(built):
    """FB-13: a session may read files but not list a folder; the requirement
    files need not be named after the requirements they hold."""
    told = start_session_tool._requirement_files(read_product_config(built), "auth-service")
    assert "Component auth-service meets REQ-0047" in told
    files = told.split(" are in ")[1].rstrip(".").split()
    assert files and all((built / f).is_file() and f.endswith(".md") for f in files)
    assert start_session_tool._requirement_files(read_product_config(built), "nothing") == ""


def test_a_coder_whose_work_fails_the_stack_exits_with_the_problem(
    built, tmp_path, monkeypatch, capsys
):
    """FB-20 of Create_00: the launcher runs the stack's commands after the coder,
    whatever the session could run itself."""
    _session(built, tmp_path, CODER, monkeypatch)
    proven = {"lint": "passed", "unit": "exit 1"}
    monkeypatch.setattr(start_session_tool, "prove_coder", lambda config: proven)
    env = (built / ".env").read_text().replace("{prompt}", "{prompt} " + str(built))
    (built / ".env").write_text(env)
    args = ["--session", "coder", "--component", "web-app", "--root", str(built)]
    assert start_session_tool.main(args) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["proven_by_the_launcher"] == proven
    assert "unit (exit 1)" in report["problem"]


def test_the_launcher_proves_the_coders_work_with_the_stacks_commands(built):
    from tools.read_product_config_tool import read_product_config

    config = read_product_config(built)
    assert set(start_session_tool.prove_coder(config).values()) == {"passed"}
    (built / "src" / "web_app" / "signin_form.py").write_text(
        "# @unit[signin-form]\nimport os\n\n\ndef run(value):\n    return value + 1\n"
    )
    assert start_session_tool.prove_coder(config)["lint"] == "exit 1"
