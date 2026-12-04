"""Run gates on a product and collect their results.

Each gate runs as its own command, exactly as CI runs it, and its findings.v1
output is collected. The gates that run the product's own commands run first,
one at a time, since they write and keep those runs; the others only read, so
they run in parallel. The results come back in the order asked for. A gate
that does not exist, crashes, or prints something that is not findings.v1 is a
failed gate (GATE_MISSING, GATE_CRASHED): the runner fails closed, never open.

    python agent/run_gates_tool.py [--root PRODUCT] (--stage ID | --all) [--brief]

Prints the results as JSON; with --brief, for the agent's session, a few lines
instead: the result, the count of findings, and one line per finding — its
gate, rule, file and line, its message cut at 160 characters (D132 B). Every
finding is listed; only long messages are cut.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if __package__ in (None, ""):  # run as a script: make the framework's packages importable
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent.read_stages_tool import (  # noqa: E402
    Stage,
    UnknownStage,
    always_gates,
    read_stages,
    stage,
)
from agent.record_checkpoint_tool import current_approval  # noqa: E402
from tools.emit_findings_tool import Finding, result  # noqa: E402
from tools.read_product_config_tool import ConfigError, read_product_config  # noqa: E402
from tools.validate_contract_tool import validate  # noqa: E402

__all__ = ["GATES_DIR", "RUN_ALONE", "brief", "passed", "reached_gates", "run_gates"]

CUT = 160  # characters of a finding's message in --brief

GATES_DIR = Path(__file__).resolve().parent.parent / "gates"

# They run the product's commands (run_stack_commands_tool.run_command, also
# through read_integration_tool.run_suite), which write the commands' results
# and keep the runs for the tree.
RUN_ALONE = frozenset(
    {
        "check_env_config_gate",
        "check_stack_commands_gate",
        "scan_security_gate",
        "verify_log_events_gate",
        "verify_nfr_thresholds_gate",
        "verify_security_tests_gate",
        "verify_software_tests_to_requirements_link_gate",
        "verify_test_first_gate",
        "verify_tests_to_components_link_gate",
        "verify_tests_to_flows_link_gate",
        "verify_tests_to_requirements_link_gate",
    }
)


def run_gates(root: Path, gates: Sequence[str], kept: dict | None = None) -> list[dict]:
    """One findings.v1 document per gate, in the given order. A gate whose result
    is in kept is not run again; the results of the others are added to it."""
    root = Path(root)
    done = {} if kept is None else kept
    new = list(dict.fromkeys(g for g in gates if g not in done))
    done |= {g: _run(root, g) for g in new if g in RUN_ALONE}
    rest = [g for g in new if g not in RUN_ALONE]
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 1) as pool:
        done |= dict(zip(rest, pool.map(lambda g: _run(root, g), rest), strict=True))
    return [done[g] for g in gates]


def reached_gates(root: Path, s: Stage) -> tuple[str, ...]:
    """The stage's gates, plus those after its checkpoint once that is approved."""
    if not s.gates_after_checkpoint:
        return s.gates
    try:
        config = read_product_config(Path(root))
    except ConfigError:
        return s.gates
    approval, _why = current_approval(config, s.checkpoint, s.approves)
    return s.built_gates if approval is not None else s.gates


def passed(results: list[dict]) -> bool:
    return all(r["result"] == "pass" for r in results)


def _run(root: Path, gate: str) -> dict:
    scripts = sorted(GATES_DIR.glob(f"*/{gate}.py"))
    if not scripts:
        return result(
            gate,
            [
                Finding(
                    "GATE_MISSING", "agent/stages.yaml", None, f"Gate {gate} is not implemented."
                )
            ],
        )
    run = subprocess.run(
        [sys.executable, str(scripts[0]), "--root", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        doc = json.loads(run.stdout)
    except json.JSONDecodeError:
        doc = None
    if run.returncode not in (0, 1) or doc is None or validate(doc, "findings"):
        detail = (run.stderr.strip().splitlines() or ["no output"])[-1]
        return result(
            gate,
            [
                Finding(
                    "GATE_CRASHED",
                    f"gates/{scripts[0].parent.name}/{scripts[0].name}",
                    None,
                    f"Gate exited {run.returncode} without a valid result: {detail}",
                )
            ],
        )
    return doc


def brief(findings: Sequence[dict], title: str = "findings") -> list[str]:
    """One line per finding: gate, rule, file:line, message cut at CUT characters."""
    lines = [f"{title}: {len(findings)}"]
    for f in findings:
        where = f.get("file") or "."
        if f.get("line"):
            where += f":{f['line']}"
        message = " ".join(str(f.get("message", "")).split())
        if len(message) > CUT:
            message = message[: CUT - 1] + "…"
        gate = f"{f['gate']} " if f.get("gate") else ""
        lines.append(f"- {gate}{f.get('rule', '?')} {where} — {message}")
    return lines


def cut_note(lines: list[str]) -> list[str]:
    """The lines, with a note when a message was cut."""
    if any(line.endswith("…") for line in lines):
        lines.append("(messages cut at 160 characters: run without --brief for all of them)")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--stage", help="run the gates the stage has reached")
    which.add_argument("--all", action="store_true", help="run every implemented gate")
    parser.add_argument("--brief", action="store_true", help="a few lines, not the JSON")
    args = parser.parse_args(argv)
    if args.all:
        gates = [*always_gates()]
        gates += [g for s in read_stages() if s.implemented for g in s.built_gates]
    else:
        try:
            chosen = stage(args.stage)
        except UnknownStage as err:
            print(str(err), file=sys.stderr)
            return 2
        gates = list(reached_gates(args.root, chosen))
    results = run_gates(args.root, gates)
    verdict = "pass" if passed(results) else "fail"
    if args.brief:
        failed = [r["gate"] for r in results if r["result"] != "pass"]
        found = [{**f, "gate": r["gate"]} for r in results for f in r["findings"]]
        lines = [f"result: {verdict} ({len(results)} gates, {len(failed)} failing)"]
        print("\n".join(cut_note(lines + brief(found))))
    else:
        print(json.dumps({"result": verdict, "gates": results}, indent=2))
    return 0 if passed(results) else 1


if __name__ == "__main__":
    sys.exit(main())
