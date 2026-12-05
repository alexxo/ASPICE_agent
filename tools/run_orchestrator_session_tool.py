"""Run the orchestrator session, the person's own, fresh after each merged pull request.

The person starts the orchestrator through this launcher, in the product's
folder, instead of starting their agent by hand:

    python tools/run_orchestrator_session_tool.py [--root PRODUCT]

It runs the command the product's .env names, with {model} where the model
goes, filled from the product's llm_models_config.yaml, and {prompt} where the
prompt goes (QF_COMMAND_TO_START_ORCHESTRATOR_SESSION, e.g.
`claude --model {model} {prompt}`): the
session is asked to follow agent/run_aspice_agent.md, which reads its feature
document first. Every session in a long conversation reads all of it again on
every turn, so a session that lives across many pull requests costs more and
more; the launcher keeps each one to the work between two merges.

After each merge, as its last action, the agent asks for a fresh session:

    python tools/run_orchestrator_session_tool.py --request-restart --pull-request N [--root P]

which writes .qf/sessions/restart only when pull request N is merged into the
current branch and the newest feature document (.qf/tasks/*.md) was updated
after that merge (STATE_DOCUMENT_NOT_UPDATED otherwise): the next session
starts where that document says. The launcher sees the marker, gives the
session a few seconds to finish its answer, sends a desktop notification, ends
the session, and shows: PR #N merged. A fresh session starts in 15 s. Press
any key to stay. A key stops the launcher, the ended session kept for the
agent's own resume (claude --resume); otherwise the fresh session starts. A
session the person ends themselves, with no marker, stops the launcher too.

Between merges, the agent asks for a fresh session at each natural boundary —
a task finished, a stage recorded as done — so a session never carries more
than one piece of work (D132 B):

    python tools/run_orchestrator_session_tool.py --request-restart --done TEXT [--root P]

which writes the marker only when the newest feature document was updated
since this session started (.qf/sessions/started, written by the launcher as
it starts each session); STATE_DOCUMENT_NOT_UPDATED otherwise. The launcher
then shows: Done: TEXT. A fresh session starts in 15 s. Press any key to stay.

A stop signal (SIGTERM, e.g. the person's end-of-day script) ends the launcher
cleanly: it ends the running session as on a restart, which keeps it for the
agent's own resume, and starts no new one.

The session carries the product's label for the cost dashboard, qf.product,
the product's repository name (D88), whatever the person's shell profile says.

Prints what the request did as JSON. Exit 0 marker written (or the launcher
stopped), 1 findings, 2 cannot run.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path

if __package__ in (None, ""):  # run as a script: make the framework's packages importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.emit_findings_tool import Finding  # noqa: E402
from tools.read_product_config_tool import ConfigError, read_product_config  # noqa: E402
from tools.start_session_tool import (  # noqa: E402
    AUTHOR_ENV,
    SessionError,
    _product,
    filled,
    read_env,
    read_llm_models,
)

__all__ = ["MARKER", "SETTING", "STARTED", "request_done", "request_restart", "run"]

SETTING = "QF_COMMAND_TO_START_ORCHESTRATOR_SESSION"
MARKER = Path(".qf") / "sessions" / "restart"
STARTED = Path(".qf") / "sessions" / "started"  # the running session's start (N34)
TASKS = Path(".qf") / "tasks"
GRACE = 20  # seconds the session has to finish its answer after the marker
COUNTDOWN = 15  # seconds the person has to stay
POLL = 1


class RestartError(Exception):
    """A restart that cannot be asked for: what is missing."""


def merged_at(root: Path, pull_request: int) -> int | None:
    """When pull request N was merged into the current branch (its merge commit's
    time), or None."""
    done = subprocess.run(
        [
            "git", "-C", str(root), "log", "-1", "--format=%ct",
            f"--grep=^Merge pull request #{pull_request} ",
        ],
        capture_output=True,
        text=True,
    )  # fmt: skip
    stamp = done.stdout.strip()
    return int(stamp) if done.returncode == 0 and stamp else None


def request_restart(root: Path, pull_request: int) -> list[Finding]:
    """Write the restart marker once pull request N is merged and the feature
    document says where the next session starts."""
    root = Path(root)
    merged = merged_at(root, pull_request)
    if merged is None:
        raise RestartError(
            f"Pull request #{pull_request} is not merged into this branch: switch to the "
            "main branch and pull (git switch main && git pull --ff-only), then ask again."
        )
    documents = sorted((root / TASKS).glob("*.md"), key=lambda p: p.stat().st_mtime)
    if documents and documents[-1].stat().st_mtime < merged:
        newest = documents[-1]
        return [
            Finding(
                "STATE_DOCUMENT_NOT_UPDATED",
                newest.relative_to(root).as_posix(),
                None,
                f"The feature document is older than the merge of #{pull_request}: mark its "
                "tasks done and write the next step, so the fresh session starts there; then "
                "ask again.",
            )
        ]
    marker = root / MARKER
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(f"pull_request: {pull_request}\n", encoding="utf-8")
    return []


def request_done(root: Path, done: str) -> list[Finding]:
    """Write the restart marker after a finished task or a recorded stage, once the
    feature document was updated in this session (D132 B)."""
    root = Path(root)
    started = root / STARTED
    if not started.is_file():
        raise RestartError(
            "This session was not started by the launcher (no .qf/sessions/started): a "
            "fresh session needs the person's launcher, tools/run_orchestrator_session_tool.py."
        )
    documents = sorted((root / TASKS).glob("*.md"), key=lambda p: p.stat().st_mtime)
    if not documents or documents[-1].stat().st_mtime < started.stat().st_mtime:
        where = documents[-1].relative_to(root).as_posix() if documents else TASKS.as_posix()
        return [
            Finding(
                "STATE_DOCUMENT_NOT_UPDATED",
                where,
                None,
                "The feature document was not updated in this session: mark the task done "
                "and write the next step, so the fresh session starts there; then ask again.",
            )
        ]
    marker = root / MARKER
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(f"done: {' '.join(done.split())}\n", encoding="utf-8")
    return []


def orchestrator_command(
    values: dict[str, str], models: dict[str, str] | None = None
) -> Callable[[str], list[str]]:
    """The session's command from the product's .env, as prompt -> argv, its {model}
    filled from the product's llm_models_config.yaml."""
    template = values.get(SETTING)
    if not template:
        raise SessionError(
            f"No command starts the orchestrator session: set {SETTING} in the product's "
            f"{AUTHOR_ENV}, the agent's command line with {{model}} where the model goes and "
            "{prompt} where the prompt goes, e.g. 'claude --model {model} {prompt}'."
        )
    parts = shlex.split(template)
    if not any("{prompt}" in part for part in parts):
        raise SessionError(f"The command in {SETTING} has no {{prompt}}.")
    parts = filled(parts, "orchestrator", models, f"the product's {AUTHOR_ENV}", SETTING)
    return lambda prompt: [part.replace("{prompt}", prompt) for part in parts]


def product_env(env: dict[str, str], root: Path) -> dict[str, str]:
    """The person's environment with the product's label for the cost dashboard."""
    found = env.get("OTEL_RESOURCE_ATTRIBUTES", "").split(",")
    kept = [label for label in found if label and not label.startswith("qf.product=")]
    return {**env, "OTEL_RESOURCE_ATTRIBUTES": ",".join([*kept, f"qf.product={_product(root)}"])}


def notify(message: str) -> None:
    """A desktop notification where the machine has a way to show one."""
    if sys.platform == "darwin" and shutil.which("osascript"):
        script = f"display notification {_quoted(message)} with title {_quoted('ASPICE Agent')}"
        subprocess.run(["osascript", "-e", script], capture_output=True)
    elif shutil.which("notify-send"):
        subprocess.run(["notify-send", "ASPICE Agent", message], capture_output=True)


def _quoted(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def key_pressed(seconds: int) -> bool:
    """Whether the person presses a key within the given seconds."""
    if not sys.stdin.isatty():
        time.sleep(seconds)
        return False
    if os.name == "nt":
        import msvcrt

        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if msvcrt.kbhit():
                msvcrt.getwch()
                return True
            time.sleep(0.1)
        return False
    import select
    import termios
    import tty

    fd = sys.stdin.fileno()
    before = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        ready, _, _ = select.select([sys.stdin], [], [], seconds)
        if ready:
            os.read(fd, 1024)
        return bool(ready)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, before)


def stop(child) -> None:
    """End the session: the stop signal first, which keeps its transcript."""
    if child.poll() is not None:
        return
    child.terminate()
    try:
        child.wait(timeout=10)
    except subprocess.TimeoutExpired:
        child.kill()
        child.wait()


def run(
    root: Path,
    *,
    env: dict[str, str] | None = None,
    start=subprocess.Popen,
    notify=notify,
    key_pressed=key_pressed,
    sleep=time.sleep,
    out=print,
    grace: int = GRACE,
    countdown: int = COUNTDOWN,
    stopping: Callable[[], bool] = lambda: False,
) -> int:
    """Run orchestrator sessions until the person ends one or chooses to stay, or a
    stop signal comes."""
    config = read_product_config(root)
    command = orchestrator_command(read_env(config.root / AUTHOR_ENV), read_llm_models(config.root))
    framework = config.framework_dir.relative_to(config.root).as_posix()
    prompt = f"Follow {framework}/agent/run_aspice_agent.md."
    session_env = product_env(dict(os.environ if env is None else env), config.root)
    marker = config.root / MARKER
    product = _product(config.root)
    started = config.root / STARTED
    while True:
        marker.unlink(missing_ok=True)
        started.parent.mkdir(parents=True, exist_ok=True)
        started.write_text(f"{int(time.time())}\n", encoding="utf-8")
        child = start(command(prompt), cwd=config.root, env=session_env)
        while child.poll() is None and not marker.exists() and not stopping():
            sleep(POLL)
        if stopping():
            return _stopped(child, marker, out)
        if not marker.exists():
            return 0
        kind, _, value = marker.read_text(encoding="utf-8").partition(":")
        value = value.strip()
        said = f"Done: {value}" if kind == "done" else f"PR #{value} merged"
        waited = 0
        while child.poll() is None and waited < grace and not stopping():
            sleep(POLL)
            waited += POLL
        if stopping():
            return _stopped(child, marker, out)
        notify(f"{product}: {said}, a fresh session starts in {countdown} s")
        stop(child)
        marker.unlink(missing_ok=True)
        out(f"{said}. A fresh session starts in {countdown} s. Press any key to stay.")
        if key_pressed(countdown):
            out("Staying: no new session. The ended one is kept: resume it with your agent.")
            return 0
        if stopping():
            return _stopped(child, marker, out)


def _stopped(child, marker: Path, out) -> int:
    """A stop signal came: the session ends as on a restart, and no new one starts."""
    stop(child)
    marker.unlink(missing_ok=True)
    out("Stop signal: the session ended and no new one starts. Resume it with your agent.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--request-restart", action="store_true", help="after a merge")
    parser.add_argument("--pull-request", type=int, help="the merged pull request")
    parser.add_argument("--done", help="--request-restart: the task or stage just finished")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        if args.request_restart:
            if (args.pull_request is None) == (args.done is None):
                raise RestartError("--request-restart needs --pull-request N or --done TEXT.")
            if args.done is not None:
                findings = request_done(args.root, args.done)
            else:
                findings = request_restart(args.root, args.pull_request)
            done = "refused" if findings else "requested"
            report = {"restart": done, "marker": MARKER.as_posix()}
            report["findings"] = [
                {"rule": f.rule, "file": f.file, "message": f.message} for f in findings
            ]
            print(json.dumps(report, indent=2))
            return 1 if findings else 0
        # The session reads Ctrl+C itself; the launcher must not die under it. A
        # handler, unlike SIG_IGN, is not inherited by the session's command.
        signal.signal(signal.SIGINT, lambda *_: None)
        stopping = threading.Event()
        signal.signal(signal.SIGTERM, lambda *_: stopping.set())
        return run(args.root, stopping=stopping.is_set)
    except (RestartError, SessionError, ConfigError) as err:
        print(str(err), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
