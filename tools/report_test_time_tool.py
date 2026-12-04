"""Tell the person how long the tests took, every CI run (D137-D140).

The time limit is there so the tests cannot grow slow unnoticed; a limit alone
says nothing until it breaks. So every CI run prints one line per suite — its
time, its budget, the median of the recent green runs on the main branch and
the change against it, and its three slowest tests — on the run's summary
page, and the agent that watched the run tells the person that line:

    test time: unit 45 s of 120 s (median 40 s of 10 runs, +12 %); slowest:
    test_login 1.2 s, test_lock 0.9 s, test_mail 0.8 s

The history is a small JSON file, suite → its latest full-run seconds, kept by
CI between runs (actions/cache); --record adds this run's full suites to it,
which CI does on the main branch's green runs only. A suite that ran only the
tests a change selects is shown, never recorded: it is no measure of growth.

The framework's own CI names its one suite:

    python tools/report_test_time_tool.py --name suite --seconds 297 \
        --budget 420 --junit .qf/junit.xml [--record]

A product's CI reads the suite runs kept for its tree
(run_stack_commands_tool) and their budgets (check_time_budget_gate):

    python .framework/tools/report_test_time_tool.py --root . [--record]

It never fails a run: the budgets stay the gates' and the CI's to enforce.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

if __package__ in (None, ""):  # run as a script: make the framework's packages importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.read_test_results_tool import ResultsError, read_results  # noqa: E402

__all__ = ["HISTORY", "KEEP", "Suite", "line", "product_suites", "record", "report"]

HISTORY = Path(".qf") / "test_times.json"
KEEP = 20  # full runs kept per suite
SLOWEST = 3


@dataclass(frozen=True)
class Suite:
    name: str
    seconds: float
    budget: float | None = None
    results: tuple[Path, ...] = ()
    full: bool = True


def _slowest(results: tuple[Path, ...]) -> list[tuple[str, float]]:
    try:
        found = read_results(list(results))
    except (ResultsError, OSError):
        return []
    timed = [(r.name, r.seconds) for r in found if r.seconds is not None]
    return sorted(timed, key=lambda t: -t[1])[:SLOWEST]


def line(suite: Suite, history: dict[str, list[float]]) -> str:
    """The suite's one line for the person."""
    said = f"test time: {suite.name} {suite.seconds:.0f} s"
    if suite.budget is not None:
        said += f" of {suite.budget:g} s"
    if not suite.full:
        said += " (selected tests only)"
    past = history.get(suite.name) or []
    if suite.full and past:
        median = statistics.median(past)
        change = (suite.seconds - median) / median * 100 if median else 0.0
        said += f" (median {median:.0f} s of {len(past)} runs, {change:+.0f} %)"
    elif suite.full:
        said += " (no earlier runs kept yet)"
    slow = _slowest(suite.results)
    if slow:
        said += "; slowest: " + ", ".join(f"{name} {s:.1f} s" for name, s in slow)
    return said


def read_history(path: Path) -> dict[str, list[float]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: [float(x) for x in v] for k, v in data.items() if isinstance(v, list)}


def record(path: Path, suites: list[Suite], history: dict[str, list[float]]) -> None:
    """Add this run's full suites to the history, the latest KEEP per suite."""
    for suite in suites:
        if suite.full:
            history[suite.name] = [*history.get(suite.name, []), suite.seconds][-KEEP:]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(history, indent=1), encoding="utf-8")


def product_suites(root: Path) -> list[Suite]:
    """The suites a product's CI ran for this tree, with their budgets."""
    from gates.swe.check_time_budget_gate import budgets
    from tools.read_product_config_tool import read_product_config
    from tools.run_stack_commands_tool import kept_run, read_stack, tree_key

    config = read_product_config(root)
    stack = read_stack(config)
    if stack is None:
        return []
    chosen, _ = budgets(config)
    key = tree_key(config.root)
    suites = []
    for name in stack["suites"]:
        run = kept_run(config, key, "suites", name)
        if run is None or run.seconds is None:
            continue
        budget = (chosen.get(name) or {}).get("suite_seconds")
        suites.append(Suite(name, run.seconds, budget, tuple(run.result_paths), run.full))
    return suites


def report(suites: list[Suite], history_file: Path, keep: bool, out=print) -> list[str]:
    """Print each suite's line, add them to the run's summary page, and record."""
    history = read_history(history_file)
    lines = [line(s, history) for s in suites] or ["test time: no suite ran"]
    for said in lines:
        out(said)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as page:
            page.write("## Test time\n\n" + "".join(f"- {s[11:]}\n" for s in lines) + "\n")
    if keep:
        record(history_file, suites, history)
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, help="a product: its kept suite runs")
    parser.add_argument("--name", help="one suite's name (the framework's own CI)")
    parser.add_argument("--seconds", type=float)
    parser.add_argument("--budget", type=float)
    parser.add_argument("--junit", type=Path, action="append", default=[])
    parser.add_argument("--history", type=Path)
    parser.add_argument("--record", action="store_true", help="add the full runs to the history")
    args = parser.parse_args(argv)
    if args.root:
        suites = product_suites(args.root)
        history = args.history or args.root / HISTORY
    elif args.name and args.seconds is not None:
        suites = [Suite(args.name, args.seconds, args.budget, tuple(args.junit))]
        history = args.history or HISTORY
    else:
        parser.error("give --root, or --name with --seconds")
    report(suites, history, args.record)
    return 0


if __name__ == "__main__":
    sys.exit(main())
