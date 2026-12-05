"""Run the approver_bot: a chat that decides in the person's place, in the mode they choose.

The person starts it once a working day, in a terminal of its own, in the
product folder:

    python tools/run_approver_bot_session_tool.py [--root PRODUCT]

Before any LLM starts, this launcher — plain code — asks which mode the
approver_bot runs in, offering only those approver_bot_config.yaml allows
(D105 A): person_decides, bot_proposes_person_decides, bot_decides_routine,
bot_decides_all. On a product of criticality standard, bot_decides_all also
takes the red lines of stage 4 onward (D134-D136); the launcher then warns when
the chat runs on the orchestrator's model. To change the mode, the person
restarts the launcher (D106 A).

It then starts the chat with the command the person's
~/.aspice_agent_secrets/.env names, QF_COMMAND_TO_START_APPROVER_BOT_SESSION
({prompt} where the prompt goes, e.g. `claude {prompt}`): out of the author's
reach, and any LLM, ideally another than the author's. The chat follows
agent/run_approver_bot_agent.md, posts from the approver_bot's own account —
its token, ~/.aspice_agent_secrets/approver_bot_github_token/<owner>, is given
to the chat alone — and carries the cost labels qf.kind=approver_bot. With
approver_bot_memory: links_and_rag the launcher first checks that the local
embeddings answer and brings the memory's index up to date; it stops and says
what to install or start when they do not (D104 A). After RESTART_AFTER
decisions the chat ends and a fresh one starts, so it never reads a long
conversation again (D108 A); a stop signal (SIGTERM) ends it cleanly. While
it runs, .qf/approver_bot/session.yaml names its mode and process, so the
orchestrator knows it can hand it a choice (.qf/approver_bot/choices/).

The chat acts only through this tool:

    --next [--wait S]           what waits for a decision: pull requests whose
                                crossing sign waits for a person, and reviews the
                                watcher stopped; waits up to S seconds for one
    --decide --pull-request N --verdict approve|request_changes|ask_person
             --reason TEXT [--source PATH=WHY ...]
                                posts the decision with its record
                                (approver_bot_decision.v1). In mode
                                bot_proposes_person_decides, and wherever the
                                approver_bot may not stand in for the person
                                (verify_approver_bot_decisions_gate), it posts a
                                comment, never an approval, and says the person
                                decides
    --decide --choice ID [--select N] --reason TEXT [--source PATH=WHY ...]
                                answers a choice the orchestrator handed over
                                (agent/ask_person_tool.py --approver-bot-wait):
                                an answer in bot_decides_routine and
                                bot_decides_all when the choice is marked
                                routine, a proposal otherwise; without --select
                                it leaves the choice to the person
                                (approver_bot_answer.v1, D130 A); with the
                                wider rights of a standard product (stage 4
                                onward, bot_decides_all) any choice
    --red-lines                 the red lines the approver_bot decided in the
                                person's place since the latest release tag,
                                for the release pull request (R6)
    --request-retry --pull-request N
                                asks the watcher to review a stopped head again
                                (D123 A): once per head, never after the
                                reviewer changed the work, only in the deciding
                                modes

Exit 0 done, 1 refused (the reason is printed), 2 cannot run.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shlex
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path

if __package__ in (None, ""):  # run as a script: make the framework's packages importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import yaml  # noqa: E402

from tools.index_approver_bot_memory_tool import DECISIONS  # noqa: E402
from tools.read_host_tool import HOST_TOKEN, HostError, read_host, repository  # noqa: E402
from tools.read_product_config_tool import (  # noqa: E402
    APPROVER_BOT_CONFIG_FILE,
    ApproverBotConfig,
    ConfigError,
    ProductConfig,
    read_approver_bot_config,
    read_product_config,
)
from tools.start_session_tool import (  # noqa: E402
    SessionError,
    default_ref,
    filled,
    labelled,
    person_env_file,
    read_env,
    read_llm_models,
)
from tools.validate_contract_tool import validate  # noqa: E402

__all__ = [
    "BAR",
    "MODES",
    "SETTING",
    "answer_choice",
    "choice_id",
    "choose_mode",
    "decide",
    "hand_choice",
    "listening",
    "model_of",
    "overrule_choice",
    "red_lines_since_release",
    "same_model",
    "running_mode",
    "next_items",
    "request_retry",
    "run",
]

SETTING = "QF_COMMAND_TO_START_APPROVER_BOT_SESSION"
TOKENS = Path(".aspice_agent_secrets") / "approver_bot_github_token"  # in the home
MODE_ENV = "QF_APPROVER_BOT_MODE"  # the mode the person chose, for the chat's tools
MODEL_ENV = "QF_APPROVER_BOT_MODEL"
STATE = Path(".qf") / "approver_bot"
MARKER = STATE / "restart"
COUNT = STATE / "decisions"
STOPPED = Path(".qf") / "reviews" / "stopped"  # the watcher's stopped reviews
RETRY = Path(".qf") / "reviews" / "retry"  # retries the approver_bot asks the watcher for
SESSION = STATE / "session.yaml"  # while the launcher runs: its mode and process (N30)
CHOICES = STATE / "choices"  # the orchestrator's choices handed over, and the answers (N29)
LISTENING = STATE / "listening"  # touched by every --next: the chat is looking for work (D133)
STALE = 600  # seconds after its last look that the chat counts as not listening
BAR = "┃ "  # the approver_bot's lines on a card in the terminal
RESTART_AFTER = 10  # decisions per chat
POLL = 1
LOOK = 30  # seconds between looks for work in --next
MODES = {
    "person_decides": "the approver_bot decides nothing; you decide everything",
    "bot_proposes_person_decides": "it posts its verdict with the records; you approve",
    "bot_decides_routine": "it decides the routine questions; you keep the checkpoints",
    "bot_decides_all": "on a standard product also the red lines from stage 4 on",
}
DECIDING = ("bot_decides_routine", "bot_decides_all")


class Refused(Exception):
    """The approver_bot may not do this: why."""


# ── the launcher ───────────────────────────────────────────────────────────


def choose_mode(bot: ApproverBotConfig, ask=input, out=print) -> str | None:
    """The mode the person chooses among those allowed; None: the approver_bot does not run."""
    modes = [m for m in MODES if bot.allows(m)]
    if modes == ["person_decides"]:
        out(
            f"{APPROVER_BOT_CONFIG_FILE} allows only person_decides"
            + ("" if bot.present else " (there is no such file)")
            + ": the approver_bot does not run."
        )
        return None
    out("How shall the approver_bot run?")
    for number, mode in enumerate(modes, 1):
        out(f"  {number} {mode}: {MODES[mode]}")
    for _ in range(3):
        answer = ask(f"Your answer [1-{len(modes)}]: ").strip()
        if answer.isdigit() and 1 <= int(answer) <= len(modes):
            chosen = modes[int(answer) - 1]
            if chosen == "person_decides":
                out("person_decides: the approver_bot does not run.")
                return None
            return chosen
        out(f"Type a number from 1 to {len(modes)}.")
    return None


def approver_bot_command(
    values: dict[str, str], models: dict[str, str] | None = None
) -> Callable[[str], list[str]]:
    """The chat's command from the person's .env, its {model} filled from the
    product's llm_models_config.yaml as merged on the default branch."""
    template = values.get(SETTING)
    if not template:
        raise SessionError(
            f"No command starts the approver_bot: set {SETTING} in {person_env_file()}, the "
            "agent's interactive command line with {model} where the model goes and {prompt} "
            "where the prompt goes, e.g. 'claude --model {model} {prompt}' (QUICKSTART, the "
            "approver_bot)."
        )
    parts = shlex.split(template)
    if not any("{prompt}" in part for part in parts):
        raise SessionError(f"The command in {SETTING} has no {{prompt}}.")
    parts = filled(parts, "approver_bot", models, str(person_env_file()), SETTING)
    return lambda prompt: [part.replace("{prompt}", prompt) for part in parts]


def approver_bot_token(home: Path | None = None) -> str:
    folder = (home or Path.home()) / TOKENS
    owners = sorted(p for p in folder.glob("*") if p.is_file()) if folder.is_dir() else []
    if not owners:
        raise SessionError(
            f"No approver_bot token under {folder}: create it signed in as the approver_bot "
            "account and save it there as a file named after the repository's owner."
        )
    return owners[0].read_text(encoding="utf-8").strip()


def _memory_ready(config: ProductConfig, bot: ApproverBotConfig) -> None:
    if bot.memory != "links_and_rag":
        return
    from adapters.embed_approver_bot_memory_adapter import EmbedError, check
    from tools.index_approver_bot_memory_tool import update

    problem = check()
    if problem:
        raise SessionError(
            f"approver_bot_memory is links_and_rag, but the local embeddings do not work: "
            f"{problem} (or set approver_bot_memory: links_only through a reviewed change)."
        )
    try:
        update(config)
    except EmbedError as err:
        raise SessionError(f"The approver_bot's memory cannot be indexed: {err}") from err


def _stop(child) -> None:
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
    ask=input,
    start=subprocess.Popen,
    sleep=time.sleep,
    out=print,
    stopping: Callable[[], bool] = lambda: False,
    home: Path | None = None,
    memory_ready=_memory_ready,
) -> int:
    """Ask the mode, then run approver_bot chats until the person ends one or a stop
    signal comes."""
    config = read_product_config(root)
    if not config.review_approver_bot:
        raise SessionError(
            "quality_framework_config.yaml review.approver_bot names no account: the "
            "approver_bot needs one of its own (QUICKSTART, the approver_bot)."
        )
    bot = read_approver_bot_config(config.root)
    mode = choose_mode(bot, ask, out)
    if mode is None:
        return 0
    values = read_env((home / ".aspice_agent_secrets" / ".env") if home else person_env_file())
    models = read_llm_models(config.root, default_ref(config.root))
    command = approver_bot_command(values, models)
    token = approver_bot_token(home)
    memory_ready(config, bot)
    same_model(bot, mode, command, values, out, models)
    framework = config.framework_dir.resolve().as_posix()  # its allowlist needs it in full
    prompt = (
        f"Follow {framework}/agent/run_approver_bot_agent.md. <framework> is {framework}: "
        f"write it in full in every command. Your mode: {mode}."
    )
    base = {**(os.environ if env is None else env), **values}
    base = labelled(base, "approver_bot", None, config.root)
    argv = command(prompt)
    session_env = {
        **base,
        HOST_TOKEN: token,
        "GH_TOKEN": token,
        MODE_ENV: mode,
        MODEL_ENV: model_of(argv),
    }
    marker = config.root / MARKER
    session = config.root / SESSION
    session.parent.mkdir(parents=True, exist_ok=True)
    session.write_text(yaml.safe_dump({"mode": mode, "pid": os.getpid()}), encoding="utf-8")
    try:
        return _chats(config, argv, session_env, mode, start, sleep, out, stopping, marker)
    finally:
        session.unlink(missing_ok=True)


def _chats(config, argv, session_env, mode, start, sleep, out, stopping, marker) -> int:
    while True:
        marker.unlink(missing_ok=True)
        (config.root / COUNT).unlink(missing_ok=True)
        out(f"approver_bot: mode {mode}, account {config.review_approver_bot}.")
        child = start(argv, cwd=config.root, env=session_env)
        while child.poll() is None and not marker.exists() and not stopping():
            sleep(POLL)
        if stopping():
            _stop(child)
            out("Stop signal: the approver_bot's chat ended.")
            return 0
        if not marker.exists():
            return 0
        _stop(child)
        out(f"The chat took {RESTART_AFTER} decisions: a fresh one starts.")


def same_model(
    bot: ApproverBotConfig, mode: str, command, values: dict, out=print, models=None
) -> bool:
    """Warn when the approver_bot would take red lines on the orchestrator's model: one
    model's blind spot passes both (R4). True when it warned."""
    if not bot.standard or mode != "bot_decides_all":
        return False
    mine = model_of(command("x"))
    if models is not None:
        theirs = models["orchestrator"]
    else:
        other = values.get("QF_COMMAND_TO_START_ORCHESTRATOR_SESSION")
        if not other:
            return False
        theirs = model_of([w.replace("{prompt}", "x") for w in shlex.split(other)])
    if mine != theirs:
        return False
    out(
        f"Warning: the approver_bot runs on the orchestrator's model ({mine}) and decides red "
        "lines: name another for approver_bot in llm_models_config.yaml."
    )
    return True


def model_of(argv: list[str]) -> str:
    """The model the chat runs on: the value of its command's --model, else the
    program's name."""
    for i, arg in enumerate(argv):
        if arg == "--model" and i + 1 < len(argv):
            return argv[i + 1]
        if arg.startswith("--model="):
            return arg.partition("=")[2]
    return Path(argv[0]).name if argv else "unknown"


# ── the orchestrator's choices (D130 A) ────────────────────────────────────


def running_mode(root: Path) -> str | None:
    """The mode of the approver_bot running for the product, when one runs in a
    mode that takes choices; None otherwise."""
    path = Path(root) / SESSION
    try:
        session = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        os.kill(int(session["pid"]), 0)
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError):
        return None
    mode = session.get("mode")
    return mode if mode in MODES and mode != "person_decides" else None


def listening(root: Path, now: float | None = None) -> bool:
    """Whether the approver_bot's chat looked for work within the last STALE seconds."""
    try:
        seen = (Path(root) / LISTENING).stat().st_mtime
    except OSError:
        return False
    return (time.time() if now is None else now) - seen <= STALE


def _heartbeat(root: Path) -> None:
    path = Path(root) / LISTENING
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{int(time.time())}\n", encoding="utf-8")


def choice_id(choice: dict) -> str:
    """A choice's ID: the same choice asked again is the same ID."""
    text = json.dumps(choice, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def read_answer(root: Path, cid: str) -> dict | None:
    path = Path(root) / CHOICES / f"{cid}.answer.yaml"
    try:
        answer = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return None
    return (
        answer if isinstance(answer, dict) and not validate(answer, "approver_bot_answer") else None
    )


def hand_choice(
    root: Path, choice: dict, wait: int, sleep=time.sleep, clock=time.time
) -> tuple[dict | None, str | None]:
    """Hand a choice to the running approver_bot and wait up to `wait` seconds for its
    answer (approver_bot_answer.v1). Returns (answer, None), or (None, why it gave
    none) when one runs but does not answer — not listening, or not in time — and
    (None, None) when none runs (D133)."""
    if running_mode(root) is None:
        return None, None
    if not listening(root, clock()):
        return None, "is not listening: its chat stopped looking for work"
    cid = choice_id(choice)
    folder = Path(root) / CHOICES
    folder.mkdir(parents=True, exist_ok=True)
    asked = {"choice": choice, "expires": int(clock()) + wait}
    (folder / f"{cid}.yaml").write_text(
        yaml.safe_dump(asked, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    end = clock() + wait
    while True:
        answer = read_answer(root, cid)
        if answer is not None:
            return answer, None
        if running_mode(root) is None:
            return None, "stopped while you waited"
        if clock() >= end:
            return None, f"gave no answer in {wait} s"
        sleep(POLL)


def _waiting_choices(config: ProductConfig, now: float) -> list[dict]:
    folder = config.root / CHOICES
    items = []
    for path in sorted(folder.glob("*.yaml")) if folder.is_dir() else []:
        if path.name.endswith(".answer.yaml"):
            continue
        cid = path.name[: -len(".yaml")]
        if (folder / f"{cid}.answer.yaml").exists():
            continue
        asked = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(asked.get("choice"), dict) or asked.get("expires", 0) < now:
            continue
        items.append({"kind": "choice", "choice": cid, **asked["choice"]})
    return items


def answer_choice(
    config: ProductConfig,
    cid: str,
    select: int | None,
    reason: str,
    sources: list[tuple[str, str]],
    mode: str | None = None,
    model: str | None = None,
    now: float | None = None,
) -> str:
    """Answer a choice the orchestrator handed over: an answer in a deciding mode when
    the choice is routine, a proposal otherwise; no select leaves it to the person."""
    mode = mode or _mode()
    if not read_approver_bot_config(config.root).allows(mode):
        raise Refused(
            f"{APPROVER_BOT_CONFIG_FILE} no longer allows mode {mode}: restart the launcher."
        )
    waiting = {
        i["choice"]: i for i in _waiting_choices(config, time.time() if now is None else now)
    }
    choice = waiting.get(cid)
    if choice is None:
        raise Refused(f"No choice {cid} waits for an answer: the orchestrator asked the person.")
    if select is not None and not 1 <= select <= len(choice["select"]):
        raise Refused(f"--select {select}: choose 1 to {len(choice['select'])}.")
    from gates.sup.verify_approver_bot_decisions_gate import wider

    wide = wider(config, read_approver_bot_config(config.root), mode)
    decides = mode in DECIDING and (choice.get("routine") or wide)
    kind = "answer" if decides and select else "proposal"
    record = {
        "mode": mode,
        "choice": cid,
        "kind": kind,
        **({"select": select} if select else {}),
        "reason": reason,
        "sources": [{"source": s, "why": w} for s, w in sources],
        "model": model or os.environ.get(MODEL_ENV, "unknown"),
    }
    problems = validate(record, "approver_bot_answer")
    if problems:
        raise Refused(f"The answer breaks approver_bot_answer.v1: {problems[0].message}")
    path = config.root / CHOICES / f"{cid}.answer.yaml"
    path.write_text(yaml.safe_dump(record, sort_keys=False, allow_unicode=True), encoding="utf-8")
    taken = (
        ["a choice not marked routine"] if kind == "answer" and not choice.get("routine") else []
    )
    _keep_record(
        config,
        f"choice-{cid}",
        {"question": choice["question"], **record, **({"red_lines": taken} if taken else {})},
    )
    if not select:
        return f"choice {cid}: left to the person."
    label = choice["select"][select - 1]
    if kind == "answer":
        return f"choice {cid}: decided {select}. {label}."
    why = "" if mode not in DECIDING else " (not marked routine: the person decides)"
    return f"choice {cid}: proposed {select}. {label}{why}."


def _overruled_choices(config: ProductConfig) -> list[dict]:
    """The answers to choices the person overruled since the chat last looked."""
    folder = config.root / DECISIONS
    items = []
    for path in sorted(folder.glob("choice-*.yaml")) if folder.is_dir() else []:
        record = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if not record.get("overruled") or record.get("overrule_seen"):
            continue
        record["overrule_seen"] = True
        path.write_text(
            yaml.safe_dump(record, sort_keys=False, allow_unicode=True), encoding="utf-8"
        )
        items.append(
            {"kind": "overrule", "choice": record.get("choice"), "reason": record["overruled"]}
        )
    return items


def overrule_choice(root: Path, cid: str, reason: str) -> bool:
    """The person took back the approver_bot's answer to a choice: marked for its
    memory, as an overrule on a pull request is; whether one was marked."""
    path = Path(root) / DECISIONS / f"choice-{cid}.yaml"
    if not path.is_file():
        return False
    record = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    record["overruled"] = reason or "the person overruled it"
    path.write_text(yaml.safe_dump(record, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return True


# ── what the chat calls ────────────────────────────────────────────────────


def _mode() -> str:
    mode = os.environ.get(MODE_ENV, "")
    if mode not in MODES or mode == "person_decides":
        raise Refused(
            "No mode: the approver_bot acts only in a chat its launcher started "
            "(tools/run_approver_bot_session_tool.py)."
        )
    return mode


def next_items(config: ProductConfig, host, repo: str) -> list[dict]:
    """What waits for the approver_bot: stopped reviews, then pull requests whose sign
    waits for a person alone and whose head it has not decided (D150 A): the reviewer
    agent approved the head, and for a pull request bringing the results, CI's
    checkpoint-4 comment names the head — before that there is nothing to decide."""
    from tools.post_checkpoint_review_tool import MARK as RESULTS
    from tools.read_approvals_tool import checkpoint_of
    from tools.watch_reviews_tool import WAITS_FOR_REVIEWER, waits_for_person

    items = _waiting_choices(config, time.time())  # the orchestrator waits on these
    items += _overruled_choices(config)
    folder = config.root / STOPPED
    for path in sorted(folder.glob("*.yaml")) if folder.is_dir() else []:
        stop = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        items.append({"kind": "stopped_review", **stop})
    from gates.sup.verify_approver_bot_decisions_gate import ASK_ME, OVERRULE, person_commands

    account = config.review_approver_bot
    for number in host.open_pull_requests(repo):
        pull = host.pull_request(repo, number)
        if pull is None:
            continue
        commands = person_commands(config, pull)
        for reason in commands[OVERRULE]:
            if _overruled(config, number, reason):
                items.append({"kind": "overrule", "pull_request": number, "reason": reason})
        if commands[ASK_ME]:
            continue  # the person decides it themselves
        sign = host.merge_sign(repo, pull.head) or ""
        if not waits_for_person(sign) or WAITS_FOR_REVIEWER in sign:
            continue
        if any(r.author == account and r.commit == pull.head for r in pull.reviews):
            continue
        agents = set(config.review_agents)
        if not any(r.author in agents and r.commit == pull.head for r in pull.approvals()):
            continue  # the reviewer agent has not approved this head yet
        results = checkpoint_of(pull.branch) == 4 or "results" in sign
        stamp = f"<!-- head: {pull.head} "
        if results and not any(n.bot and RESULTS in n.body and stamp in n.body for n in pull.notes):
            continue  # CI has not posted the results of this head yet
        items.append(
            {
                "kind": "decision",
                "pull_request": number,
                "head": pull.head,
                "branch": pull.branch,
                "waits_for": sign,
                "files": list(pull.files),
            }
        )
    return items


def _overruled(config: ProductConfig, number: int, reason: str) -> bool:
    """Mark the approver_bot's decisions on the pull request overruled, for its memory;
    whether one was newly marked."""
    folder = config.root / DECISIONS
    marked = False
    for path in sorted(folder.glob(f"{number}-*.yaml")) if folder.is_dir() else []:
        record = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if record.get("overruled"):
            continue
        record["overruled"] = reason or "the person overruled it"
        path.write_text(
            yaml.safe_dump(record, sort_keys=False, allow_unicode=True), encoding="utf-8"
        )
        marked = True
    return marked


def _record(mode: str, head: str, verdict: str, reason: str, sources, model: str) -> dict:
    record = {
        "mode": mode,
        "head": head,
        "verdict": verdict,
        "reason": reason,
        "sources": [{"source": s, "why": w} for s, w in sources],
        "model": model,
    }
    problems = validate(record, "approver_bot_decision")
    if problems:
        raise Refused(f"The decision breaks approver_bot_decision.v1: {problems[0].message}")
    return record


def _body(record: dict, note: str = "") -> str:
    words = {
        "approve": "approves in the person's place",
        "request_changes": "requests changes in the person's place",
        "ask_person": "asks the person to decide",
    }[record["verdict"]]
    if record["mode"] == "bot_proposes_person_decides":
        words = f"proposes: {record['verdict'].replace('_', ' ')}; the person decides"
    text = yaml.safe_dump(record, sort_keys=False, allow_unicode=True)
    return (
        f"> {BAR}**APPROVER_BOT** {words}.{note}\n>\n> {BAR}{record['reason']}\n\n"
        f"```yaml approver_bot_decision\n{text}```\n"
    )


def _may_stand_in(config: ProductConfig, pull, body: str) -> tuple[bool, str, list[str]]:
    """Whether an approval with this body would count as the person's, before posting
    it, and the red lines it takes through the wider rights."""
    from dataclasses import replace

    from gates.sup.verify_approver_bot_decisions_gate import stands_in, taken_over
    from gates.sup.verify_delivery_reviewed_gate import person_review
    from tools.classify_pull_request_tool import review_record
    from tools.read_approvals_tool import checkpoint_of
    from tools.read_host_tool import Review

    approved = Review(config.review_approver_bot, "APPROVED", pull.head, body)
    trial = replace(pull, reviews=(*pull.reviews, approved))
    agents = set(config.review_agents)
    by_agent = [r for r in trial.approvals() if r.author in agents]
    record = (
        review_record(by_agent[-1].body, pull.notes, by_agent[-1].author)[0] if by_agent else None
    )
    checkpoint = checkpoint_of(trial.branch)
    review = person_review(config, trial, record)
    if checkpoint is None and not review.needed:
        return False, "no person's review is asked for: there is nothing to decide", []
    ok, why = stands_in(config, trial, review, checkpoint)
    return ok, why, taken_over(review, checkpoint) if ok else []


def decide(
    config: ProductConfig,
    host,
    repo: str,
    number: int,
    verdict: str,
    reason: str,
    sources: list[tuple[str, str]],
    post: Callable[[str, int, str, str, str], None],
    mode: str | None = None,
    model: str | None = None,
) -> str:
    """Post one decision; what was posted, in words."""
    mode = mode or _mode()
    if not read_approver_bot_config(config.root).allows(mode):
        raise Refused(
            f"{APPROVER_BOT_CONFIG_FILE} no longer allows mode {mode}: restart the launcher."
        )
    pull = host.pull_request(repo, number)
    if pull is None or pull.merged:
        raise Refused(f"#{number} is not an open pull request.")
    model = model or os.environ.get(MODEL_ENV, "unknown")
    record = _record(mode, pull.head, verdict, reason, sources, model)
    event, said, note, taken = "COMMENT", "proposal posted; the person decides", "", []
    if mode in DECIDING and verdict == "approve":
        ok, why, taken = _may_stand_in(config, pull, _body(record))
        if ok:
            event, said = "APPROVE", "approved in the person's place"
            if taken:
                note = f" It decided red lines in the person's place: {'; '.join(taken)}."
        else:
            record = _record(mode, pull.head, "ask_person", reason, sources, model)
            note = f" This is the person's decision: {why}."
            said = f"the person decides ({why})"
    elif mode in DECIDING and verdict == "request_changes":
        event, said = "REQUEST_CHANGES", "changes requested in the person's place"
    elif verdict == "ask_person":
        said = "handed to the person"
    post(repo, number, pull.head, event, _body(record, note))
    kept = {**record, "posted": event, **({"red_lines": taken} if taken else {})}
    _keep(config, number, pull.head, kept)
    return f"#{number} head {pull.head[:7]}: {said}."


def _keep(config: ProductConfig, number: int, head: str, record: dict) -> None:
    """The decision for the memory, and the count toward a fresh chat."""
    _keep_record(config, f"{number}-{head[:7]}", {"pull_request": number, **record})


def _keep_record(config: ProductConfig, name: str, record: dict) -> None:
    folder = config.root / DECISIONS
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.yaml").write_text(
        yaml.safe_dump(record, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    count = config.root / COUNT
    count.parent.mkdir(parents=True, exist_ok=True)
    taken = int(count.read_text() or 0) + 1 if count.is_file() else 1
    count.write_text(str(taken))
    if taken >= RESTART_AFTER:
        (config.root / MARKER).write_text(f"decisions: {taken}\n")


def red_lines_since_release(config: ProductConfig) -> list[str]:
    """The red lines the approver_bot decided in the person's place since the latest
    release tag (all of them without one), one line each, oldest first (R6)."""
    tag = subprocess.run(
        ["git", "-C", str(config.root), "describe", "--tags", "--abbrev=0", "--match", "v*"],
        capture_output=True, text=True,
    )  # fmt: skip
    since = 0.0
    if tag.returncode == 0:
        when = subprocess.run(
            ["git", "-C", str(config.root), "log", "-1", "--format=%ct", tag.stdout.strip()],
            capture_output=True, text=True,
        )  # fmt: skip
        since = float(when.stdout.strip() or 0)
    folder = config.root / DECISIONS
    lines = []
    files = (
        sorted(folder.glob("*.yaml"), key=lambda f: f.stat().st_mtime) if folder.is_dir() else []
    )
    for file in files:
        if file.stat().st_mtime < since:
            continue
        record = yaml.safe_load(file.read_text(encoding="utf-8")) or {}
        if record.get("red_lines"):
            what = (
                f"#{record['pull_request']}" if "pull_request" in record
                else f"choice '{record.get('question', file.stem)}'"
            )  # fmt: skip
            lines.append(f"- {what}: {'; '.join(record['red_lines'])} — {record.get('reason', '')}")
    return lines


def request_retry(config: ProductConfig, number: int, mode: str | None = None) -> str:
    """Ask the watcher to review a stopped head again (D123 A)."""
    mode = mode or _mode()
    if mode not in DECIDING:
        raise Refused(
            f"In mode {mode} the person retries a stopped review (type R in the watcher)."
        )
    folder = config.root / STOPPED
    stops = sorted(folder.glob(f"{number}-*.yaml")) if folder.is_dir() else []
    if not stops:
        raise Refused(f"The watcher has no stopped review of #{number}.")
    stop = yaml.safe_load(stops[-1].read_text(encoding="utf-8")) or {}
    if stop.get("changed_work"):
        raise Refused("The reviewer changed the work: only the person resumes the reviews.")
    if stop.get("retried"):
        raise Refused(
            f"#{number} stopped again after a retry ({stop.get('why')}): the person decides."
        )
    retry = config.root / RETRY
    retry.mkdir(parents=True, exist_ok=True)
    (retry / f"{number}-{stop['head']}").write_text("approver_bot\n")
    return f"#{number} head {str(stop['head'])[:7]}: the watcher reviews it again."


def _sources(values: list[str]) -> list[tuple[str, str]]:
    found = []
    for value in values:
        source, _, why = value.partition("=")
        if not source or not why:
            raise Refused(f"--source {value!r}: write PATH=WHY, e.g. docs/x.md='linked: ...'.")
        found.append((source, why))
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    which = parser.add_mutually_exclusive_group()
    which.add_argument("--next", action="store_true", help="what waits for a decision")
    which.add_argument("--decide", action="store_true", help="post one decision")
    which.add_argument("--request-retry", action="store_true", help="retry a stopped review")
    which.add_argument("--red-lines", action="store_true", help="red lines it decided (R6)")
    parser.add_argument("--wait", type=int, default=0, help="--next: seconds to wait for work")
    parser.add_argument("--pull-request", type=int)
    parser.add_argument("--choice", help="--decide: the ID of a choice --next listed")
    parser.add_argument("--select", type=int, help="--decide --choice: the option chosen")
    parser.add_argument("--verdict", choices=["approve", "request_changes", "ask_person"])
    parser.add_argument("--reason")
    parser.add_argument("--source", action="append", default=[], help="PATH=WHY")
    args = parser.parse_args(argv)
    try:
        if not (args.next or args.decide or args.request_retry or args.red_lines):
            signal.signal(signal.SIGINT, lambda *_: None)  # the chat reads Ctrl+C itself
            stopping = threading.Event()
            signal.signal(signal.SIGTERM, lambda *_: stopping.set())
            return run(args.root, stopping=stopping.is_set)
        config = read_product_config(args.root)
        if args.red_lines:
            print("\n".join(red_lines_since_release(config)) or "None since the latest release.")
            return 0
        if args.request_retry:
            if args.pull_request is None:
                parser.error("--request-retry needs --pull-request N")
            print(request_retry(config, args.pull_request))
            return 0
        if args.decide and args.choice:
            if not args.reason:
                parser.error("--decide --choice needs --reason")
            print(
                answer_choice(config, args.choice, args.select, args.reason, _sources(args.source))
            )
            return 0
        host = read_host()
        repo = repository(config.root)
        if args.next:
            _mode()
            end = time.monotonic() + args.wait
            while True:
                _heartbeat(config.root)
                items = next_items(config, host, repo)
                if items or time.monotonic() >= end:
                    print(json.dumps({"waiting": items}, indent=2))
                    return 0
                time.sleep(min(LOOK, max(1, end - time.monotonic())))
        if args.pull_request is None or not args.verdict or not args.reason:
            parser.error("--decide needs --pull-request, --verdict and --reason")
        from tools.post_review_tool import _post

        token = os.environ.get(HOST_TOKEN, "")

        def post(repo, number, head, event, body):
            _post(token, repo, number, head, event, body)

        print(
            decide(config, host, repo, args.pull_request, args.verdict, args.reason,
                   _sources(args.source), post)
        )  # fmt: skip
        return 0
    except Refused as err:
        print(err, file=sys.stderr)
        return 1
    except (ConfigError, SessionError, HostError) as err:
        print(getattr(err, "message", None) or err, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
