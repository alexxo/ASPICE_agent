"""Run the product's declared commands, once per tree, and keep what they produced.

The framework knows no language: it runs only the commands the product
declares — the checks and scanners of the stack (stack.v2) and the suites of
the verification plan — each after the version_command of its tool's stack row
(read_stack joins the two). Two
gates need the same unit-suite run, so each command runs once per tree
(decision 13): its exit status, output, version output and the files it
wrote (JUnit XML results, Cobertura XML coverage, measurements.v1 JSON) are kept under
.qf/runs/<tree-hash>/, which git ignores. The tree hash covers HEAD, the
uncommitted changes and the untracked files, so any edit runs the command again.
Outside git nothing is kept. Every suite runs every test (decision 32), and the
run keeps how long it took (seconds, wall clock), which check_time_budget_gate
judges. Only in the coder's own loop, with QF_RUN=selected, a suite of the
unit, integration or software level runs the tests select_tests_tool traces to
the change (decision 30): its run_selected with {tests} filled in, or nothing
when no test is traced; the run keeps its selection, so the gates judge
completeness only for what it covered. The red run of an older commit runs in its own
checkout and is kept under that commit's key: a commit never changes.

The commands run in the product's toolchain, which is the product's, not the
framework's: on the person's machine, QF_PATH_TO_PRODUCT_TOOLCHAIN in the
product's .env (or the environment) names the folders that hold it — e.g. a
Python 3.12 environment's bin folder with the product's requirements — and
they go first on the PATH of the commands only. Unset, as in CI, the PATH is
left as it is.
"""

from __future__ import annotations

import glob
import hashlib
import json
import os
import shutil
import subprocess
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from tools.read_product_config_tool import ProductConfig
from tools.read_yaml_blocks_tool import YamlReadError, read_yaml_blocks, read_yaml_file
from tools.validate_contract_tool import validate

__all__ = [
    "CommandRun",
    "RUNS_DIR",
    "TIMEOUT",
    "install",
    "kept_run",
    "plan_suites",
    "read_stack",
    "run_command",
    "toolchain_env",
    "tree_key",
]

TOOLCHAIN = "QF_PATH_TO_PRODUCT_TOOLCHAIN"

RUNS_DIR = ".qf/runs"
TIMEOUT = 900  # seconds per command
# The stack areas whose rows the framework runs, under the name a kept run carries.
CHECKS = {"lint": "lint", "format": "format", "static_analysis": "static-analysis"}
SCANS = {"secrets_scanner": "secrets", "dependencies_scanner": "dependencies"}
# The plan's sections whose suites' test_files tell each level's test files apart.
TEST_FILES = {
    "unit": "test_files",
    "integration": "integration_test_files",
    "software": "software_test_files",
    "validation": "validation_test_files",
}


@dataclass
class CommandRun:
    kind: str  # checks or suites
    name: str  # lint, format, static-analysis, unit, …
    exit_code: int  # -1 when the command timed out
    output: str
    version_exit: int
    version_output: str
    results: list[str] = field(default_factory=list)  # files kept, absolute
    coverage: str | None = None  # file kept, absolute
    measurements: list[str] = field(default_factory=list)  # files kept, absolute
    # a suite's selection: {"full": why every test ran, or None; "tests": test file →
    # reasons; "scope": units, components, flows, requirements covered}; None: a full run
    selection: dict | None = None
    seconds: float | None = None  # how long the command ran, wall clock

    @property
    def full(self) -> bool:
        return self.selection is None or self.selection["full"] is not None

    @property
    def ran_nothing(self) -> bool:
        """A selected run with no test traced to the change: no results expected."""
        return not self.full and not self.selection["tests"]

    def covers(self, kind: str, ident: str) -> bool:
        """Whether the run had to cover this unit, component, flow or requirement:
        always on a full run, on a selected run only within its scope."""
        return self.full or ident in self.selection["scope"][kind]

    @property
    def result_paths(self) -> list[Path]:
        return [Path(p) for p in self.results]

    @property
    def measurement_paths(self) -> list[Path]:
        return [Path(p) for p in self.measurements]


def read_stack(config: ProductConfig) -> dict | None:
    """What the framework runs, when the stack exists and follows stack.v2;
    otherwise None — reporting a broken stack is check_stack_decision_gate's job.

    The stack's own fields, plus: checks (lint, format, static-analysis) and
    security_scans (secrets, dependencies) from the chosen rows of their areas;
    suites from the sections of a valid verification plan, each given the
    version and version_command of the test_runner row its tool names; and the
    test_files of every suite of the unit, integration, software and
    validation sections, joined per section, as test_files,
    integration_test_files, software_test_files and validation_test_files
    (FB-14: the software level's e2e and bench files are its test files
    too). A suite whose tool names no test_runner row is left out —
    reporting it is check_verification_plan_gate's job (UNKNOWN_TOOL)."""
    if not config.stack_file.is_file():
        return None
    try:
        stack = read_yaml_file(config.stack_file)
    except YamlReadError:
        return None
    if validate(stack, "stack"):
        return None
    chosen = [row for row in stack["areas"] if "tool" in row]
    view = dict(stack)
    view["checks"] = {CHECKS[r["area"]]: _row_command(r) for r in chosen if r["area"] in CHECKS}
    view["security_scans"] = {
        SCANS[r["area"]]: {
            **_row_command(r),
            **{k: r[k] for k in ("results", "completed_exit_codes")},
        }
        for r in chosen
        if r["area"] in SCANS
    }
    view["build"] = {  # how the product is packaged, when its row says how (FB-17)
        r["tool"]: {k: r[k] for k in ("run", "tool", "version", "version_command") if k in r}
        for r in chosen
        if r["area"] == "build" and r.get("run")
    }
    runners = {row["tool"]: row for row in chosen if row["area"] == "test_runner"}
    view["suites"] = {}
    levels: dict[str, list[str]] = {}
    for section, name, entry in _plan_entries(config):
        runner = runners.get(entry["tool"])
        if runner is None:
            continue
        view["suites"][name] = {
            **entry,
            "version": runner["version"],
            "version_command": runner["version_command"],
        }
        level = levels.setdefault(TEST_FILES[section], [])
        level += [p for p in entry.get("test_files", []) if p not in level]
    view.update(levels)
    return view


def plan_suites(config: ProductConfig) -> dict[str, dict]:
    """Every suite of a valid verification plan, by name, whatever its section;
    empty otherwise — the plan's form is check_verification_plan_gate's to report."""
    return {name: entry for _, name, entry in _plan_entries(config)}


def _plan_entries(config: ProductConfig) -> list[tuple[str, str, dict]]:
    """Every suite of a valid verification plan as (section, name, entry); empty
    otherwise."""
    path = config.verification_plan_file
    blocks = read_yaml_blocks(path, "verification_plan") if path.is_file() else []
    if len(blocks) != 1 or blocks[0].error or validate(blocks[0].data, "verification_plan"):
        return []
    plan = blocks[0].data
    return [
        (section, name, entry)
        for section in TEST_FILES
        for name, entry in plan.get(section, {}).get("suites", {}).items()
    ]


def _row_command(row: dict) -> dict:
    return {key: row[key] for key in ("run", "tool", "version", "version_command")}


def _git(root: Path, *args: str, stdin: str | None = None) -> str | None:
    run = subprocess.run(
        ["git", "-C", str(root), *args],
        input=stdin.encode() if stdin is not None else None,
        capture_output=True,
        check=False,
    )
    return run.stdout.decode("utf-8", "replace") if run.returncode == 0 else None


def tree_key(root: Path) -> str | None:
    """A hash of HEAD, the uncommitted changes and the untracked files, names and
    contents (D49): an edit to a file not yet committed is a new tree. Ignored
    files stay out."""
    head = _git(root, "rev-parse", "HEAD")
    if head is None:
        return None
    diff = _git(root, "diff", "HEAD") or ""
    status = _git(root, "status", "--porcelain", "--untracked-files=all") or ""
    untracked = (_git(root, "ls-files", "--others", "--exclude-standard", "-z") or "").split("\0")
    files = [name for name in untracked if name and (root / name).is_file()]
    hashes = _git(root, "hash-object", "--stdin-paths", stdin="\n".join(files)) if files else ""
    parts = [head, diff, status, hashes or ""]
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()[:16]


def toolchain_env(root: Path, env: dict[str, str] | None = None) -> dict[str, str]:
    """The commands' environment (default: this process's), with the product's
    toolchain folders (QF_PATH_TO_PRODUCT_TOOLCHAIN, relative to the product) first
    on the PATH."""
    from tools.start_session_tool import AUTHOR_ENV, read_env

    env = dict(os.environ if env is None else env)
    folders = read_env(root / AUTHOR_ENV).get(TOOLCHAIN) or env.get(TOOLCHAIN)
    if folders:
        named = [p for p in folders.split(os.pathsep) if p]
        paths = [str((root / Path(p).expanduser()).resolve()) for p in named]
        env["PATH"] = os.pathsep.join([*paths, env.get("PATH", "")])
    return env


def install(config: ProductConfig, stack: dict, cwd: Path) -> CommandRun | None:
    """Install the product's dependencies into a fresh checkout with the run of
    the stack's package_manager row (e.g. npm ci), if it names one: a suite whose
    runner lives in the checkout (node_modules, a local virtualenv) cannot run
    there otherwise (FB-14). The failed install as a suite run that wrote no
    results; None when it passed or there is nothing to install."""
    command = next(
        (r["run"] for r in stack["areas"] if r["area"] == "package_manager" and "run" in r), None
    )
    if command is None:
        return None
    code, output = _shell(command, cwd, toolchain_env(config.root))
    if code == 0:
        return None
    return CommandRun("suites", "unit", code, f"{output}\nthe install ({command}) failed", 0, "")


def _shell(command: str, cwd: Path, env: dict[str, str] | None = None) -> tuple[int, str]:
    try:
        run = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return -1, f"timed out after {TIMEOUT} s"
    return run.returncode, (run.stdout + run.stderr).strip()


def _matches(cwd: Path, pattern: str | None) -> list[Path]:
    if not pattern:
        return []
    return sorted(Path(p) for p in glob.glob(str(cwd / pattern), recursive=True))


def run_command(
    config: ProductConfig,
    kind: str,
    name: str,
    entry: dict,
    cwd: Path | None = None,
    cache: bool = True,
    key: str | None = None,
) -> CommandRun:
    """Run one declared check or suite in cwd (default: the product root), kept
    under key (default: the tree's) unless cache is False. A suite run in the
    product root with QF_RUN=selected runs what select_tests_tool selects."""
    selection = _selection(config, name) if kind == "suites" and cwd is None else None
    cwd = Path(cwd) if cwd is not None else config.root
    if cache and key is None:
        key = tree_key(config.root)
    store = config.root / RUNS_DIR / key if cache and key else None
    record = store / f"{kind}-{name}.json" if store else None
    kept = kept_run(config, key, kind, name) if record is not None else None
    if kept is not None and kept.selection == selection:
        return kept

    written = ("results", "coverage", "measurements")
    for stale in [p for w in written for p in _matches(cwd, entry.get(w))]:
        stale.unlink(missing_ok=True)
    env = toolchain_env(config.root)
    version_exit, version_output = (
        _shell(entry["version_command"], cwd, env) if entry.get("version_command") else (0, "")
    )
    seconds = None
    if selection is not None and selection["full"] is None and not selection["tests"]:
        exit_code, output = 0, "No test is traced to the change."
    else:
        started = time.monotonic()
        exit_code, output = _shell(_command(entry, selection), cwd, env)
        seconds = round(time.monotonic() - started, 3)
    run = CommandRun(kind, name, exit_code, output, version_exit, version_output)
    run.selection = selection
    run.seconds = seconds

    results = _matches(cwd, entry.get("results"))
    coverage = _matches(cwd, entry.get("coverage"))
    measured = _matches(cwd, entry.get("measurements"))
    if store is not None:
        target = store / f"{kind}-{name}"
        target.mkdir(parents=True, exist_ok=True)
        results = [_keep(p, target / "results") for p in results]
        coverage = [_keep(p, target / "coverage") for p in coverage]
        measured = [_keep(p, target / "measurements") for p in measured]
    # absolute, so a tool started from another folder reads them too (FB-17)
    run.results = [str(Path(p).resolve()) for p in results]
    run.measurements = [str(Path(p).resolve()) for p in measured]
    run.coverage = str(Path(coverage[0]).resolve()) if coverage else None
    if record is not None:
        record.write_text(json.dumps(asdict(run), indent=2))
    return run


def _selection(config: ProductConfig, name: str) -> dict | None:
    """The suite's selection, as kept with its run: None (every test) unless the
    coder's loop asks for it with QF_RUN=selected."""
    if os.environ.get("QF_RUN") != "selected":
        return None
    from tools.select_tests_tool import select

    stack = read_stack(config)
    if stack is None or name not in stack["suites"]:
        return None
    chosen = select(config, stack, name)
    scope = chosen.scope.as_dict() if chosen.scope is not None else None
    return {"full": chosen.full, "tests": chosen.tests, "scope": scope}


def _command(entry: dict, selection: dict | None) -> str:
    if selection is None or selection["full"] is not None:
        return entry["run"]
    from tools.select_tests_tool import Selection, selected_tests_argument

    chosen = Selection("", None, selection["tests"])
    return entry["run_selected"].replace("{tests}", selected_tests_argument(chosen, entry))


def kept_run(config: ProductConfig, key: str | None, kind: str, name: str) -> CommandRun | None:
    """The run kept under key, if there is one whose kept files are all still there
    (FB-17: a record written with a relative root names files no other folder finds;
    it is run again)."""
    if not key:
        return None
    record = config.root / RUNS_DIR / key / f"{kind}-{name}.json"
    if not record.is_file():
        return None
    run = CommandRun(**json.loads(record.read_text()))
    kept = [*run.results, *run.measurements, *([run.coverage] if run.coverage else [])]
    if any(not Path(p).is_absolute() or not Path(p).is_file() for p in kept):
        return None
    return run


def _keep(path: Path, folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    kept = folder / path.name
    shutil.copyfile(path, kept)
    return kept
