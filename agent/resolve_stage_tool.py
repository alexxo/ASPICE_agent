"""Which stage is the product in? Worked out from what is on disk, every time.

The stages of agent/stages.yaml are walked in order. A stage is done when its
implemented gates pass and, if it closes with a checkpoint, the latest decision
there is an approval that still matches the files; a stage without a closing
checkpoint is done only once its stage done record exists (stage_done.v1,
written by record_stage_done_tool when its gates first pass); a stage built
from the requirements (stages 3 to 7) is done only while no requirement was
added or changed since its latest record — else it is the current stage again,
still finished, so its work stays enforced, except the findings that name a
requirement added or changed since: they are the change's work to come,
reported until the stage is recorded again (FB-76). On branch checkpoint/<n>, the
stage closing checkpoint n is the current one again: the walk stops there, and
its approval's own findings (APPROVAL_RULES) are only reported, since that pull
request's merge is the approval the architect gives (FB-72). A stage whose
checkpoint sits in the middle (stage 3: the stack is approved before components
are designed) runs its gates_after_checkpoint only once that approval is current.
The first stage that is not done is the current one. A gate several stages list
runs once per walk: it is given only the product, so its result is the same in
each. There is no state file: the
agent can stop and resume at any time. Once every stage of the flow is done, the
gates of every built event stage run too (decision 4 of the problem resolution
stage), so their rules hold on every pull request.

What fails (findings) and what is only reported (reported), § 5 What CI fails on:
- the always-on gates, on every change whatever the stage; those that read the
  code host run only where one is configured;
- every finished stage: a checkpoint approved once, or a stage done record —
  breaking its work fails;
- a missing seal 4: a pull request waiting for a person's approval.
The current stage, never finished, is work in progress (status in_progress): its
findings are reported and enforced where it ends — at its checkpoint and at the
release: while a release is proposed, every stage is enforced. Every gate not
run is listed under not_run with its reason: stage_not_reached, planned, or
no_host.

    python agent/resolve_stage_tool.py [--root PRODUCT] [--check] [--brief]

--brief prints a few lines instead of the JSON, for the agent's session: the
stage, its status and why, then every finding, one line each (D132 B).

With --check — the product CI's command — the exit code is 1 when there are
findings, or the configuration is invalid.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict
from functools import partial
from pathlib import Path

if __package__ in (None, ""):  # run as a script: make the framework's packages importable
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent.read_stages_tool import (  # noqa: E402
    Stage,
    always_gates,
    flow_stages,
    host_gates,
    read_stages,
)
from agent.record_checkpoint_tool import current_approval  # noqa: E402
from agent.run_gates_tool import brief, cut_note, passed, run_gates  # noqa: E402
from tools.read_approvals_tool import (  # noqa: E402
    checkpoint_due,
    checkpoint_of,
    ever_approved,
    requirements_changed,
    stage_done_record,
    units_changed,
)
from tools.read_commit_range_tool import branch  # noqa: E402
from tools.read_host_tool import host_configured  # noqa: E402
from tools.read_integration_tool import read_architecture  # noqa: E402
from tools.read_product_config_tool import (  # noqa: E402
    ConfigError,
    ProductConfig,
    read_product_config,
)
from tools.write_release_tool import pending  # noqa: E402

__all__ = ["HOST_APPROVAL", "needs_record", "resolve_stage"]

HOST_APPROVAL = "MISSING_PERSON_APPROVAL"  # verify_delivery_reviewed_gate: seal 4 not given yet
# the person's review of seal 4 not answered, or changed after their approval: still seal 4
PERSON_REVIEW = {HOST_APPROVAL, "REVIEW_ITEMS_UNANSWERED", "REVIEW_CHANGED_AFTER_APPROVAL"}
# a checkpoint's approval not current yet: on its own pull request, what the merge gives
APPROVAL_RULES = {"MISSING_APPROVAL", "APPROVAL_OUTDATED"}


def resolve_stage(root: Path) -> dict:
    root = Path(root)
    try:
        config = read_product_config(root)
    except ConfigError as err:
        return {
            "stage": None,
            "status": "invalid_config",
            "reason": err.message,
            "findings": [asdict(err.to_finding())],
            "reported": [],
            "done": [],
            "not_run": [],
        }
    reachable = host_configured()
    always = [g for g in always_gates() if reachable or g not in host_gates()]
    skipped = [{"gate": g, "reason": "no_host"} for g in always_gates() if g not in always]
    run = partial(run_gates, root, kept={})  # a gate several stages list runs once
    state = _walk(config, root, run)
    state["not_run"] = skipped + state["not_run"]
    findings = [f for r in run(always) for f in r["findings"]]
    if not findings:
        return state
    rules = {f["rule"] for f in findings}
    if rules and rules <= PERSON_REVIEW and state["status"] != "gates_failing":
        status, why = "awaiting_checkpoint", "a person's review of the pull request on the host"
    else:
        status, why = "gates_failing", f"{len(findings)} finding(s) of the always-on gates"
    return {
        **state,
        "status": status,
        "reason": f"{why}; {state['reason']}",
        "findings": findings + state["findings"],
    }


def needs_record(s: Stage) -> bool:
    """A stage whose last work is not closed by a recorded checkpoint."""
    return s.checkpoint is None or s.checkpoint_on_host or bool(s.gates_after_checkpoint)


def _walk(config: ProductConfig, root: Path, run) -> dict:
    done: list[str] = []
    flow = flow_stages()
    releasing = bool(pending(config))  # no release while any finding remains
    approving = checkpoint_of(branch(root) or "")  # the checkpoint this pull request is
    for index, s in enumerate(flow):
        stop = partial(_stop, s, flow[: index + 1], [*flow[index + 1 :], *_events()], done)
        if s.gates:
            results = run(s.gates)
            if s.checkpoint and s.checkpoint == approving:
                return _approving(s, _flat(results), stop)
            if not passed(results):
                finished = releasing or _approved_once(config, s) or _recorded(config, s)
                findings, ahead = _ahead(config, s, _flat(results), releasing)
                return _failing(s, findings, finished, stop, s.gates_after_checkpoint, ahead)
        approved, why = True, ""
        if s.checkpoint and not s.checkpoint_on_host and checkpoint_due(config, s.approves):
            approval, why = current_approval(config, s.checkpoint, s.approves)
            approved = approval is not None
        if s.checkpoint and not approved:
            status = "awaiting_checkpoint" if s.implemented else "not_implemented"
            reason = f"checkpoint {s.checkpoint}: {why}"
            return stop(status, reason, skipped=s.gates_after_checkpoint)
        if s.gates_after_checkpoint:
            results = run(s.gates_after_checkpoint)
            if not passed(results):
                findings, ahead = _ahead(config, s, _flat(results), releasing)
                finished = releasing or _recorded(config, s)
                return _failing(s, findings, finished, stop, (), ahead)
        if not s.implemented:  # never done, whether or not its checkpoint is due
            return stop("not_implemented", "this stage is not built yet")
        if needs_record(s) and not _recorded(config, s):
            return stop(
                "in_progress",
                "the stage's gates pass; record it as done: "
                f"python agent/record_stage_done_tool.py --stage {s.id}",
            )
        changed = requirements_changed(config, s.id, s.number) if s.built_from_requirements else []
        if changed:
            return stop("in_progress", _catch_up(config, s, changed))
        done = [*done, s.id]
    planned = _not_run([*flow, *_events()], [], ())
    for s in _events():
        results = run(s.gates)
        if not passed(results):
            findings = _flat(results)
            return {
                "stage": s.id,
                "number": s.number,
                "process": s.process,
                "done": done,
                "status": "gates_failing",
                "findings": findings,
                "reported": [],
                "reason": f"{len(findings)} finding(s) of the {s.id.replace('_', ' ')} rules",
                "not_run": planned,
            }
    return {
        "stage": None,
        "status": "complete",
        "done": done,
        "findings": [],
        "reported": [],
        "not_run": planned,
        "reason": "every stage in the flow is done",
    }


def _stop(s, walked, ahead, done, status, reason, findings=(), reported=(), skipped=()) -> dict:
    """The resolver's answer when the walk stops at stage s."""
    return {
        "stage": s.id,
        "number": s.number,
        "process": s.process,
        "done": done,
        "status": status,
        "reason": reason,
        "findings": list(findings),
        "reported": list(reported),
        "not_run": _not_run(walked, ahead, skipped),
    }


def _failing(s: Stage, findings: list[dict], finished: bool, stop, skipped=(), ahead=()) -> dict:
    """A stage's failing gates: enforced once it was finished, else reported; the
    findings of a changed requirement's work to come are reported either way."""
    if finished and findings:
        reason = f"{len(findings)} finding(s) in a finished stage"
        return stop("gates_failing", reason, findings, list(ahead), skipped)
    if finished:
        reason = (
            f"{len(ahead)} finding(s) reported: the work of requirements or units added or "
            f"changed since stage {s.number} was done; bring the stage up to them, then "
            f"record it as done: python agent/record_stage_done_tool.py --stage {s.id}"
        )
        return stop("in_progress", reason, (), list(ahead), skipped)
    seals = [f for f in findings if f["rule"] in PERSON_REVIEW]
    rest = [f for f in findings if f["rule"] not in PERSON_REVIEW] + list(ahead)
    reason = f"{len(rest)} finding(s) reported: the stage is in progress"
    return stop("in_progress", reason, seals, rest, skipped)


def _ahead(
    config: ProductConfig, s: Stage, findings: list[dict], releasing: bool
) -> tuple[list[dict], list[dict]]:
    """The findings split: those that stand, and those naming a requirement added or
    changed since the stage built from the requirements was done (FB-76) — or, for a
    stage after the detailed design, a unit added or changed since (FB-15): the
    change's work to come, which no other pull request should wait for. While a
    release is proposed, every finding stands."""
    if releasing or not s.built_from_requirements:
        return findings, []
    changed = requirements_changed(config, s.id, s.number)
    units = units_changed(config, s.id, s.number) if s.number > _design_number() else []
    if not changed and not units:
        return findings, []
    names = [re.escape(uid) for uid in changed]
    names += [r"Unit " + re.escape(uid) for uid in units]  # a unit's finding: "Unit <id> of"
    named = re.compile(r"(?<![\w-])(?:" + "|".join(names) + r")(?![\w-])")
    ahead = [f for f in findings if named.search(f.get("message", ""))]
    return [f for f in findings if f not in ahead], ahead


def _design_number() -> int:
    """The detailed design's stage number: the stages after it are built from its units."""
    return next((s.number for s in flow_stages() if s.id == "detailed_design"), 0)


def _approving(s: Stage, findings: list[dict], stop) -> dict:
    """The stage on its own checkpoint pull request: the approval's findings wait
    for the merge, every other finding fails."""
    rest = [f for f in findings if f["rule"] not in APPROVAL_RULES]
    awaited = [f for f in findings if f["rule"] in APPROVAL_RULES]
    if rest:
        reason = f"{len(rest)} finding(s) in the work of checkpoint {s.checkpoint}"
        return stop("gates_failing", reason, rest, awaited, s.gates_after_checkpoint)
    reason = (
        f"checkpoint {s.checkpoint}: this pull request's merge, once the architect "
        "approves its head, is the approval"
    )
    return stop("awaiting_checkpoint", reason, (), awaited, s.gates_after_checkpoint)


# What each stage built from the requirements brings up to a changed requirement.
CATCH_UP = {
    "architecture": "the architecture — a component meeting each",
    "detailed_design": "the detailed design — the person decides each choice a critical "
    "requirement depends on, the agent the others, each in a decision record",
    "unit_tests": "the unit tests, written first",
    "unit_construction": "the code, until its unit tests pass",
    "integration_verification": "the integration tests",
}


def _catch_up(config: ProductConfig, s: Stage, changed: list[str]) -> str:
    """Why a finished stage is the current one again: requirements changed since it
    was done (FB-63)."""
    meets = read_architecture(config).meets
    components = sorted(c for c, uids in meets.items() if set(uids) & set(changed))
    work = CATCH_UP.get(s.id, "the stage's work")
    return (
        f"requirements added or changed since stage {s.number} was done: {', '.join(changed)}"
        f" (components {', '.join(components) or 'none'}); bring {work} up to them, then "
        f"record it as done: python agent/record_stage_done_tool.py --stage {s.id}"
    )


def _approved_once(config: ProductConfig, s: Stage) -> bool:
    """The work before a recorded checkpoint is finished once it was approved."""
    if not s.checkpoint or s.checkpoint_on_host:
        return False
    return ever_approved(config, s.checkpoint, s.approves)


def _recorded(config: ProductConfig, s: Stage) -> bool:
    return needs_record(s) and stage_done_record(config, s.id, s.number) is not None


def _events() -> list[Stage]:
    return [s for s in read_stages() if s.trigger == "event" and s.implemented]


def _flat(results: list[dict]) -> list[dict]:
    return [f for r in results for f in r["findings"]]


def _not_run(walked, ahead, skipped) -> list[dict]:
    """Every gate not run: planned ones, and those of stages not reached."""
    entries = [{"gate": g, "reason": "stage_not_reached"} for g in skipped]
    for s in walked:
        entries += [{"gate": g, "reason": "planned"} for g in s.planned_gates]
    for s in ahead:
        entries += [{"gate": g, "reason": "stage_not_reached"} for g in s.built_gates]
        entries += [{"gate": g, "reason": "planned"} for g in s.planned_gates]
    seen: set[str] = set()
    unique = []
    for entry in entries:
        if entry["gate"] not in seen:
            seen.add(entry["gate"])
            unique.append(entry)
    return unique


def brief_state(state: dict) -> list[str]:
    """The state in a few lines for the agent's session (D132 B): the stage, its
    status and why, then every finding and every reported one, one line each."""
    where = f"stage {state.get('number', '-')} {state['stage']}" if state["stage"] else "no stage"
    lines = [f"{where}: {state['status']} — {state['reason']}"]
    if state["done"]:
        lines.append("done: " + ", ".join(state["done"]))
    lines += brief(state["findings"])
    if state.get("reported"):
        lines += brief(state["reported"], "reported (not failing)")
    if state.get("not_run"):
        lines.append(f"not run: {len(state['not_run'])} gates (run without --brief to list them)")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--check", action="store_true", help="exit 1 when reached gates fail")
    parser.add_argument("--brief", action="store_true", help="a few lines, not the JSON")
    args = parser.parse_args(argv)
    state = resolve_stage(args.root)
    if args.brief:
        print("\n".join(cut_note(brief_state(state))))
    else:
        print(json.dumps(state, indent=2))
    if args.check and state["findings"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
