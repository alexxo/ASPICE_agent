"""The approver_bot's runbook names every reason the gate lets it decide (FB-21 of Create_00)."""

from pathlib import Path

from tools.read_commit_range_tool import DROPS, FIXTURES

REPO = Path(__file__).resolve().parents[2]


def test_the_runbook_and_the_gate_name_the_same_declared_reasons():
    """A weakening its commit explains — a Drops-check or a Changes-fixture line —
    is the approver_bot's on a standard product: its runbook and the gate say so."""
    runbook = (REPO / "agent/run_approver_bot_agent.md").read_text()
    gate = (REPO / "gates/sup/verify_approver_bot_decisions_gate.py").read_text()
    for pattern in (DROPS, FIXTURES):
        prefix = pattern.pattern.removeprefix("^").split(":")[0] + ":"
        assert f"`{prefix}`" in runbook, prefix
        assert prefix.removesuffix(":") in gate or "fixture line" in gate, prefix
