"""agent/run_gates_tool.py — runs a stage's gates and collects their findings."""

import ast
import json
import subprocess
import sys

import pytest
from product_builder import STACK, approve_checkpoint, baseline_requirements, build_product

from agent.read_stages_tool import stage
from agent.run_gates_tool import GATES_DIR, RUN_ALONE, passed, reached_gates, run_gates
from tools.validate_contract_tool import validate

GATES = ("check_requirements_contract_gate", "check_glossary_gate")


def test_a_passing_product_passes(product):
    results = run_gates(product, GATES)
    assert [r["gate"] for r in results] == list(GATES)
    assert passed(results)


def test_the_results_keep_the_order_asked_for(product):
    gates = ("check_glossary_gate", "verify_test_first_gate", "check_requirements_contract_gate")
    assert [r["gate"] for r in run_gates(product, gates)] == list(gates)


def test_a_kept_result_is_not_run_again(product, monkeypatch):
    import agent.run_gates_tool as tool

    ran, real = [], tool._run
    monkeypatch.setattr(tool, "_run", lambda root, gate: ran.append(gate) or real(root, gate))
    kept = {}
    first = run_gates(product, GATES, kept)
    again = run_gates(product, ("check_glossary_gate", "verify_test_first_gate"), kept)
    assert sorted(ran) == sorted([*GATES, "verify_test_first_gate"])  # each once
    assert again[0] is first[1]
    assert set(kept) == {*GATES, "verify_test_first_gate"}


def _called(tree) -> set[str]:
    return {
        c.func.id if isinstance(c.func, ast.Name) else c.func.attr
        for c in ast.walk(tree)
        if isinstance(c, ast.Call) and isinstance(c.func, ast.Name | ast.Attribute)
    }


def test_every_gate_that_runs_the_products_commands_runs_alone(repo_root):
    """They write the commands' results and keep the runs, so never two at once:
    every gate that calls run_command, directly or through a framework tool."""
    calls: dict[str, set[str]] = {}
    for path in [*repo_root.glob("tools/*.py"), *repo_root.glob("agent/*.py")]:
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.FunctionDef) and node.name != "main":
                calls.setdefault(node.name, set()).update(_called(node))
    runners = {"run_command"}
    while more := {n for n, called in calls.items() if called & runners} - runners:
        runners |= more
    running = {
        p.stem for p in GATES_DIR.glob("*/*_gate.py") if _called(ast.parse(p.read_text())) & runners
    }
    assert running == RUN_ALONE


def test_findings_are_collected(tmp_path):
    reqs = baseline_requirements()
    reqs["login"][0]["size"] = "XXL"
    root = build_product(tmp_path, requirements=reqs)
    results = run_gates(root, GATES)
    assert not passed(results)
    assert results[0]["findings"][0]["rule"] == "SCHEMA_VIOLATION"


def test_a_missing_gate_fails_closed(product):
    (result,) = run_gates(product, ["check_nothing_gate"])
    assert result["result"] == "fail"
    assert result["findings"][0]["rule"] == "GATE_MISSING"
    assert validate(result, "findings") == []


def test_a_crashing_gate_fails_closed(product, tmp_path, monkeypatch):
    import agent.run_gates_tool as tool

    gates = tmp_path / "gates" / "swe"
    gates.mkdir(parents=True)
    (gates / "check_crash_gate.py").write_text("raise SystemExit(7)\n")
    monkeypatch.setattr(tool, "GATES_DIR", tmp_path / "gates")
    (result,) = run_gates(product, ["check_crash_gate"])
    assert result["findings"][0]["rule"] == "GATE_CRASHED"


@pytest.mark.parametrize(
    "script",
    [
        'print(\'{"not": "findings"}\')\nraise SystemExit(1)\n',  # JSON that is not findings.v1
        'print(\'{"gate": "check_odd_gate", "result": "pass", "findings": []}\')\n'
        "raise SystemExit(3)\n",  # valid output, unexpected exit code
    ],
)
def test_output_that_is_not_a_gate_result_fails_closed(product, tmp_path, monkeypatch, script):
    import agent.run_gates_tool as tool

    gates = tmp_path / "gates" / "swe"
    gates.mkdir(parents=True)
    (gates / "check_odd_gate.py").write_text(script)
    monkeypatch.setattr(tool, "GATES_DIR", tmp_path / "gates")
    (result,) = run_gates(product, ["check_odd_gate"])
    assert result["findings"][0]["rule"] == "GATE_CRASHED"


def test_runs_a_stage_as_a_command(repo_root, product):
    run = subprocess.run(
        [
            sys.executable,
            str(repo_root / "agent/run_gates_tool.py"),
            "--root",
            str(product),
            "--stage",
            "requirements",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert run.returncode == 0, run.stderr
    report = json.loads(run.stdout)
    assert report["result"] == "pass"
    assert [g["gate"] for g in report["gates"]] == list(stage("requirements").gates)


def test_gates_after_a_checkpoint_run_only_once_it_is_approved(tmp_path):
    root = build_product(tmp_path, stack=STACK)
    architecture = stage("architecture")
    assert reached_gates(root, architecture) == architecture.gates
    approve_checkpoint(root, 3)
    assert reached_gates(root, architecture) == architecture.built_gates


def test_a_stage_is_named_by_its_id_or_its_number():
    assert stage("1") == stage("diagram")
    assert stage("10").id == "configuration_management"


def test_an_unknown_stage_gets_a_message_not_a_traceback(tmp_path, capsys):
    from agent.run_gates_tool import main

    assert main(["--root", str(tmp_path), "--stage", "nine"]) == 2
    err = capsys.readouterr().err
    assert "No stage 'nine'" in err and "1 diagram" in err


def test_brief_lines_name_gate_rule_place_and_a_cut_message():
    """D132 B: --brief gives one line per finding, every finding, long messages cut."""
    from agent.run_gates_tool import brief, cut_note

    findings = [
        {"gate": "g", "rule": "R1", "file": "a.py", "line": 7, "message": "short\nmessage"},
        {"gate": "g", "rule": "R2", "file": "b.py", "line": None, "message": "y" * 200},
    ]
    lines = cut_note(brief(findings))
    assert lines[:2] == ["findings: 2", "- g R1 a.py:7 — short message"]
    assert lines[2].startswith("- g R2 b.py — yyy") and lines[2].endswith("…")
    assert len(lines[2].split(" — ", 1)[1]) == 160
    assert lines[3].startswith("(messages cut at 160 characters")
