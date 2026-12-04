"""agent/resolve_stage_tool.py — the routing alone, with the gates and the records stood in.

The gates' own rules are their unit tests' to prove, and a real walk through the
stages is the journey's; here the resolver's decisions are checked for every
stage of the flow in milliseconds: which stage is current, and whether its
findings fail, are reported, or wait for a seal.
"""

from types import SimpleNamespace

import pytest

from agent import resolve_stage_tool as resolver
from agent.read_stages_tool import always_gates, flow_stages, host_gates

FLOW = [s.id for s in flow_stages()]


@pytest.fixture
def world(monkeypatch):
    """Every gate passes, every checkpoint is approved and every stage recorded,
    until a test says otherwise."""
    state = SimpleNamespace(
        failing={},  # gate → the rule IDs it reports, or (rule, message) pairs
        unapproved=set(),  # checkpoints without a current approval
        approved_once=set(),  # of those, the ones approved before
        unrecorded=set(),  # stage ids without a stage done record
        changed={},  # stage id → requirements changed since its latest record
        units={},  # stage id → units changed since its latest record
        releasing=False,
        host=True,
        ran=[],
    )

    def run_gates(root, gates, kept=None):
        state.ran += list(gates)
        return [
            {
                "gate": g,
                "result": "fail" if g in state.failing else "pass",
                "findings": [
                    {"rule": r, "file": ".", "line": None, "message": m}
                    for r, m in (
                        f if isinstance(f, tuple) else (f, f) for f in state.failing.get(g, ())
                    )
                ],
            }
            for g in gates
        ]

    def current_approval(config, checkpoint, approves):
        if checkpoint in state.unapproved:
            return None, "no current approval"
        return object(), ""

    monkeypatch.setattr(resolver, "read_product_config", lambda root: SimpleNamespace(root=root))
    monkeypatch.setattr(resolver, "run_gates", run_gates)
    monkeypatch.setattr(resolver, "current_approval", current_approval)
    monkeypatch.setattr(
        resolver, "checkpoint_due", lambda c, approves: approves != "release" or state.releasing
    )
    monkeypatch.setattr(resolver, "ever_approved", lambda c, n, a: n in state.approved_once)
    monkeypatch.setattr(
        resolver,
        "stage_done_record",
        lambda c, sid, n: None if sid in state.unrecorded else object(),
    )
    monkeypatch.setattr(
        resolver, "requirements_changed", lambda c, sid, n: state.changed.get(sid, [])
    )
    monkeypatch.setattr(resolver, "units_changed", lambda c, sid, n: state.units.get(sid, []))
    monkeypatch.setattr(
        resolver,
        "read_architecture",
        lambda c: SimpleNamespace(meets={"publisher": ["REQ-0146"], "scheduler": ["REQ-0001"]}),
    )
    monkeypatch.setattr(resolver, "pending", lambda c: ["1.0.0"] if state.releasing else [])
    monkeypatch.setattr(resolver, "host_configured", lambda: state.host)
    return state


def _resolve(tmp_path):
    return resolver.resolve_stage(tmp_path)


def test_with_everything_passing_the_flow_is_complete(world, tmp_path):
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == (None, "complete")
    assert state["done"] == FLOW


@pytest.mark.parametrize(("checkpoint", "stage"), [(1, "diagram"), (2, "requirements")])
def test_an_unapproved_checkpoint_stops_its_stage(world, tmp_path, checkpoint, stage):
    world.unapproved = {checkpoint}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == (stage, "awaiting_checkpoint")


def test_the_stack_approval_comes_before_the_component_gates(world, tmp_path):
    world.unapproved = {3}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("architecture", "awaiting_checkpoint")
    stage = next(s for s in flow_stages() if s.id == "architecture")
    assert not set(stage.gates_after_checkpoint) & set(world.ran)
    assert {g["gate"] for g in state["not_run"]} >= set(stage.gates_after_checkpoint)


@pytest.mark.parametrize("stage", ["detailed_design", "unit_construction", "software_verification"])
def test_the_current_stage_reports_its_findings(world, tmp_path, stage):
    earlier = set()
    for s in flow_stages():
        if s.id == stage:
            break
        earlier |= {*s.gates, *s.gates_after_checkpoint}
    gate = next(
        g for g in next(s for s in flow_stages() if s.id == stage).gates if g not in earlier
    )
    world.failing = {gate: ["SOME_RULE"]}
    world.unrecorded = {stage}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == (stage, "in_progress")
    assert state["findings"] == [] and [f["rule"] for f in state["reported"]] == ["SOME_RULE"]


def test_a_finished_stage_that_breaks_fails(world, tmp_path):
    world.failing = {"verify_code_to_design_link_gate": ["UNIT_OUTSIDE_COMPONENT"]}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("unit_construction", "gates_failing")


def test_a_stage_approved_once_stays_enforced(world, tmp_path):
    world.failing = {"check_requirements_contract_gate": ["MISSING_FIELD"]}
    world.unapproved, world.approved_once = {2}, {2}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("requirements", "gates_failing")


def test_while_a_release_is_proposed_every_stage_is_enforced(world, tmp_path):
    world.failing = {"verify_log_events_gate": ["MISSING_LOG_TEST"]}
    world.unrecorded = {"integration_verification"}
    world.releasing = True
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("integration_verification", "gates_failing")


def test_a_passing_stage_without_its_record_asks_for_it(world, tmp_path):
    world.unrecorded = {"detailed_design"}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("detailed_design", "in_progress")
    assert "record_stage_done_tool.py --stage detailed_design" in state["reason"]


def test_a_pull_request_a_person_reviews_waits_for_them(world, tmp_path):
    world.failing = {"verify_delivery_reviewed_gate": [resolver.HOST_APPROVAL]}
    state = _resolve(tmp_path)
    assert state["status"] == "awaiting_checkpoint"
    assert [f["rule"] for f in state["findings"]] == [resolver.HOST_APPROVAL]


def test_unanswered_review_items_still_wait_for_the_person(world, tmp_path):
    world.failing = {
        "verify_delivery_reviewed_gate": [resolver.HOST_APPROVAL, "REVIEW_ITEMS_UNANSWERED"]
    }
    assert _resolve(tmp_path)["status"] == "awaiting_checkpoint"


def test_a_missing_review_beside_the_person_fails(world, tmp_path):
    world.failing = {
        "verify_delivery_reviewed_gate": ["MISSING_AGENT_REVIEW", resolver.HOST_APPROVAL]
    }
    assert _resolve(tmp_path)["status"] == "gates_failing"


def test_a_release_waits_for_the_architects_acceptance(world, tmp_path):
    world.unapproved = {5}
    world.releasing = True
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("validation", "awaiting_checkpoint")


def test_without_a_host_the_host_gates_are_not_run(world, tmp_path):
    world.host = False
    state = _resolve(tmp_path)
    assert not set(host_gates()) & set(world.ran)
    no_host = {g["gate"] for g in state["not_run"] if g["reason"] == "no_host"}
    assert no_host == set(host_gates()) and set(always_gates()) - no_host <= set(world.ran)


def test_an_event_stage_breaking_after_the_flow_fails(world, tmp_path):
    world.failing = {"check_problem_record_gate": ["MISSING_ANALYSIS"]}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("problem_resolution", "gates_failing")


def test_a_changed_requirement_sends_a_built_product_back_to_the_design(world, tmp_path):
    world.changed = {s: ["REQ-0146"] for s in FLOW[3:7]}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("detailed_design", "in_progress")
    assert "REQ-0146 (components publisher)" in state["reason"]
    assert "record_stage_done_tool.py --stage detailed_design" in state["reason"]


def test_once_the_design_caught_up_the_next_stage_built_from_requirements_follows(world, tmp_path):
    world.changed = {"unit_tests": ["REQ-0146"], "integration_verification": ["REQ-0146"]}
    assert _resolve(tmp_path)["stage"] == "unit_tests"


def test_a_reopened_stage_stays_enforced(world, tmp_path):
    world.changed = {"detailed_design": ["REQ-0146"]}
    world.failing = {"check_detailed_design_contract_gate": ["MISSING_DETAILED_DESIGN"]}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("detailed_design", "gates_failing")


def test_a_stage_not_built_from_requirements_ignores_their_change(world, tmp_path):
    world.changed = {"quality_assurance": ["REQ-0146"]}
    assert _resolve(tmp_path)["status"] == "complete"


UNMET = ("UNMET_REQUIREMENT", "REQ-0151 is met by no component of the architecture.")


def test_a_change_request_past_checkpoint_2_leaves_main_green(world, tmp_path):
    """FB-76: the requirements a change request added are the architecture's work to
    come, reported; no other pull request waits for it."""
    world.changed = {s: ["REQ-0151"] for s in FLOW[2:7]}
    world.failing = {"check_design_contract_gate": [UNMET]}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("architecture", "in_progress")
    assert state["findings"] == [] and [f["rule"] for f in state["reported"]] == [UNMET[0]]
    assert "record_stage_done_tool.py --stage architecture" in state["reason"]


def test_beside_a_changed_requirement_broken_work_still_fails(world, tmp_path):
    world.changed = {"architecture": ["REQ-0151"]}
    world.failing = {
        "check_design_contract_gate": [UNMET, ("UNMET_REQUIREMENT", "REQ-0015 is met by none.")]
    }
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("architecture", "gates_failing")
    assert [f["message"] for f in state["findings"]] == ["REQ-0015 is met by none."]
    assert [f["message"] for f in state["reported"]] == [UNMET[1]]


def test_a_requirement_only_prefixing_another_does_not_count(world, tmp_path):
    world.changed = {"architecture": ["REQ-015"]}
    world.failing = {"check_design_contract_gate": [("UNMET_REQUIREMENT", "REQ-0151 unmet.")]}
    assert _resolve(tmp_path)["status"] == "gates_failing"


def test_while_a_release_is_proposed_a_changed_requirement_fails_too(world, tmp_path):
    world.changed = {"architecture": ["REQ-0151"]}
    world.failing = {"check_design_contract_gate": [UNMET]}
    world.releasing = True
    assert _resolve(tmp_path)["status"] == "gates_failing"


def test_once_the_architecture_caught_up_it_is_recorded_again(world, tmp_path):
    world.changed = {"architecture": ["REQ-0151"]}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("architecture", "in_progress")
    assert "bring the architecture" in state["reason"]


NEW_UNIT = (
    "MISSING_STUB",
    "Unit check-model of action-classifier has no stub or code file naming it.",
)


def test_a_unit_a_change_request_adds_is_the_unit_tests_work_to_come(world, tmp_path):
    """FB-15: the stage 4 pull request of a change request adding a unit stays green;
    the unit's findings are reported as stage 5's work to come."""
    world.units = {"unit_tests": ["check-model"], "unit_construction": ["check-model"]}
    world.failing = {"verify_test_first_gate": [NEW_UNIT]}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("unit_tests", "in_progress")
    assert state["findings"] == [] and [f["rule"] for f in state["reported"]] == [NEW_UNIT[0]]


def test_a_changed_unit_hides_nothing_about_another_unit(world, tmp_path):
    world.units = {"unit_tests": ["check-model"]}
    other = ("MISSING_STUB", "Unit read-rows of reader has no stub or code file naming it.")
    world.failing = {"verify_test_first_gate": [NEW_UNIT, other]}
    state = _resolve(tmp_path)
    assert (state["stage"], state["status"]) == ("unit_tests", "gates_failing")
    assert [f["message"] for f in state["findings"]] == [other[1]]


def test_the_detailed_design_keeps_its_own_units_findings(world, tmp_path):
    world.units = {"detailed_design": ["check-model"]}
    world.failing = {"check_detailed_design_contract_gate": [NEW_UNIT]}
    assert _resolve(tmp_path)["status"] == "gates_failing"


def test_the_brief_state_lists_every_finding_in_one_line(world, tmp_path, capsys):
    """D132 B: the agent's session reads a few lines, not the JSON."""
    world.failing = {"verify_test_first_gate": [("MISSING_STUB", "m" * 400), "TEST_NOT_FAILING"]}
    assert resolver.main(["--root", str(tmp_path), "--brief"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("stage 5 unit_tests: gates_failing")
    assert any(line.startswith("- MISSING_STUB . — mmm") and line.endswith("…") for line in lines)
    assert any(line.startswith("- TEST_NOT_FAILING . — TEST_NOT_FAILING") for line in lines)
    assert lines[-1].startswith("(messages cut at 160 characters")
