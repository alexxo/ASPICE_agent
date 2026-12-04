"""agent/count_retries_tool.py — first run plus 3 retries, then the architect."""

from agent.count_retries_tool import MAX_RETRIES, decide, record_attempt, reset

PASS = [{"gate": "check_glossary_gate", "result": "pass", "findings": []}]
AUTH = "src/auth_service/test_lockout.py"


def _fail(n, file="f.md"):
    finding = {
        "gate": "check_glossary_gate",
        "rule": "UNDEFINED_TERM",
        "file": file,
        "line": n,
        "message": f"attempt {n}",
    }
    return [{"gate": "check_glossary_gate", "result": "fail", "findings": [finding]}]


def test_three_retries_are_allowed():
    assert MAX_RETRIES == 3


def test_each_component_counts_its_own_attempts(tmp_path):
    """Stages 5 and 6: one stuck component reaches the architect alone."""
    for n in range(1, 5):
        record_attempt(tmp_path, "unit_tests", _fail(n, AUTH), "auth-service")
    record_attempt(tmp_path, "unit_tests", _fail(1, "src/billing/test_bill.py"), "billing")
    stuck = decide(tmp_path, "unit_tests", "auth-service")
    assert stuck["decision"] == "escalate" and stuck["component"] == "auth-service"
    assert "component auth-service" in (tmp_path / stuck["escalation_report"]).read_text()
    assert decide(tmp_path, "unit_tests", "billing")["decision"] == "retry"
    assert decide(tmp_path, "unit_tests")["decision"] == "run"  # the stage's own count: none
    reset(tmp_path, "unit_tests", "auth-service")
    assert decide(tmp_path, "unit_tests", "auth-service")["decision"] == "run"
    assert decide(tmp_path, "unit_tests", "billing")["attempts"] == 1


def test_a_component_is_judged_by_its_own_findings_alone(tmp_path):
    """FB-8: the others' tests, not built yet, never fail a built component."""
    others = _fail(1, "src/status_mapper/test_map.py")
    assert record_attempt(tmp_path, "unit_construction", others, "auth-service") == 1
    assert decide(tmp_path, "unit_construction", "auth-service")["decision"] == "pass"
    record_attempt(tmp_path, "unit_construction", _fail(2, AUTH) + others, "auth-service")
    attempt = _logged(tmp_path, "unit_construction/auth-service", 2)
    assert [f["file"] for gate in attempt for f in gate["findings"]] == [AUTH]


def test_a_gate_that_broke_still_fails_a_component(tmp_path):
    broken = [{"gate": "check_glossary_gate", "result": "fail", "findings": []}]
    record_attempt(tmp_path, "unit_construction", broken, "auth-service")
    assert decide(tmp_path, "unit_construction", "auth-service")["decision"] == "retry"


def _logged(root, folder, number):
    import json

    return json.loads((root / ".qf/attempts" / folder / f"attempt-{number}.json").read_text())


def test_a_passing_attempt_passes(tmp_path):
    record_attempt(tmp_path, "requirements", PASS)
    assert decide(tmp_path, "requirements")["decision"] == "pass"


def test_failures_are_retried_until_three_retries_are_used(tmp_path):
    for n in range(1, 4):
        record_attempt(tmp_path, "requirements", _fail(n))
        state = decide(tmp_path, "requirements")
        assert (state["decision"], state["retries_left"]) == ("retry", 4 - n)


def test_the_fourth_failure_escalates_with_every_attempt(tmp_path):
    for n in range(1, 5):
        record_attempt(tmp_path, "requirements", _fail(n))
    state = decide(tmp_path, "requirements")
    assert (state["decision"], state["attempts"]) == ("escalate", 4)
    report = (tmp_path / state["escalation_report"]).read_text()
    assert all(f"attempt {n}" in report for n in range(1, 5))


def test_a_retry_that_passes_ends_the_loop(tmp_path):
    record_attempt(tmp_path, "requirements", _fail(1))
    record_attempt(tmp_path, "requirements", PASS)
    state = decide(tmp_path, "requirements")
    assert (state["decision"], state["attempts"]) == ("pass", 2)


def test_attempts_are_logged_under_qf(tmp_path):
    record_attempt(tmp_path, "requirements", _fail(1))
    assert (tmp_path / ".qf/attempts/requirements/attempt-1.json").is_file()


def test_reset_starts_a_new_round(tmp_path):
    record_attempt(tmp_path, "requirements", _fail(1))
    reset(tmp_path, "requirements")
    assert decide(tmp_path, "requirements")["attempts"] == 0


def test_a_stage_number_and_its_id_share_one_counter(tmp_path, capsys):
    from agent.count_retries_tool import main

    record_attempt(tmp_path, "diagram", _fail(1))
    assert main(["decide", "--stage", "1", "--root", str(tmp_path)]) == 0
    assert '"attempts": 1' in capsys.readouterr().out
    assert main(["decide", "--stage", "nine", "--root", str(tmp_path)]) == 2


def test_passing_attempts_do_not_use_up_the_budget(tmp_path):
    for _ in range(3):
        record_attempt(tmp_path, "diagram", PASS)
    assert decide(tmp_path, "diagram")["retries_left"] == MAX_RETRIES
    record_attempt(tmp_path, "diagram", _fail(4))
    state = decide(tmp_path, "diagram")
    assert (state["decision"], state["retries_left"]) == ("retry", MAX_RETRIES)


def test_a_pass_starts_a_new_round(tmp_path):
    for n in range(1, 4):
        record_attempt(tmp_path, "diagram", _fail(n))
    record_attempt(tmp_path, "diagram", PASS)
    for n in range(5, 9):
        record_attempt(tmp_path, "diagram", _fail(n))
    state = decide(tmp_path, "diagram")
    assert (state["decision"], state["attempts"]) == ("escalate", 8)
    report = (tmp_path / state["escalation_report"]).read_text()
    assert "attempt 5" in report and "attempt 3" not in report


def test_a_retry_names_each_finding_in_one_line(tmp_path, capsys, monkeypatch):
    """D132 B: what to fix comes with the decision; the session needs no second look."""
    import io
    import json

    from agent.count_retries_tool import main

    gates = _fail(3)
    gates[0]["findings"][0]["message"] = "x" * 300
    doc = {"result": "fail", "gates": gates}
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(doc)))
    assert main(["record", "--stage", "architecture", "--root", str(tmp_path)]) == 0
    state = json.loads(capsys.readouterr().out)
    assert state["decision"] == "retry"
    (line,) = state["findings"]
    assert line.startswith("- check_glossary_gate UNDEFINED_TERM f.md:3 — xxx")
    assert line.endswith("…") and len(line) < 220
