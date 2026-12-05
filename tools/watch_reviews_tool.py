"""Start the reviewer agent on its own: one fresh session per new pull request head.

The person starts the watcher once a working day, in a terminal of their own
with the reviewer agent's token in QF_HOST_TOKEN — never the author's session
(rule 1 of the quality assurance stage). It watches the product's open pull
requests and, for every head the reviewer agent has not reviewed yet whose
crossing sign waits for it (qf/merge: "the reviewer agent's approval"), starts
a fresh reviewer session following agent/run_reviewer_agent.md: this product
only, one session at a time, every head once. No LLM is the default: the
command that starts each session is the person's choice, in
~/.aspice_agent_secrets/.env — QF_COMMAND_TO_START_REVIEWER_SESSION,
QF_COMMAND_TO_START_DESCRIBE_TESTS_SESSION,
QF_COMMAND_TO_START_DESCRIBE_DESIGN_SESSION and
QF_COMMAND_TO_START_EXPECT_CASES_SESSION, else
QF_COMMAND_TO_START_REVIEW_SESSIONS, {prompt} standing for the prompt and
{model} for the task's model (tools/start_session_tool.py) — out of the
author's reach, with the keys its LLMs read. The models come from the
product's llm_models_config.yaml as merged on the default branch, read once
when the watcher starts: a branch cannot choose the reviewer's model. The reviewer may read, use
the host and write its record only; its
command gives it these rights, no more (QUICKSTART step 8). The session runs
in a copy of the pull request's head of its own, a git worktree the watcher makes at
.qf/reviews/<n>-<sha>/, never in the author's folder, where the author and the
framework go on working. A reviewer never changes the work: whatever the
agent, the watcher compares that copy's commit and changed files (.qf/ left
out) before and after each session, and on any change shows the banner
REVIEWER CHANGED THE WORK, keeps the copy, and pauses every review until the
person types R. After a review the session's records go to the product's
.qf/reviews/ and the copy is removed; a stopped review keeps it.

Each stopped review is also kept in .qf/reviews/stopped/<n>-<head>.yaml, where
the approver_bot's chat sees it; in a deciding mode it may ask for one retry of
a head (.qf/reviews/retry/<n>-<head>, tools/run_approver_bot_session_tool.py),
which the watcher honours once per head and never while reviews are paused.

A stop signal (SIGTERM, e.g. the person's end-of-day script) ends the watcher
cleanly: it starts no new session, gives a running one at most five minutes
more to finish and post, then ends it as a stopped review, which the next
watcher reviews again.

Before each review it describes, for the person's review, the tests a person
would review (agent/describe_tests_prompt.md), tells the changed designs as
stories (agent/describe_design_prompt.md) and, with the results, lists the
cases expected of each criterion of the requirements they prove, from those
criteria and the glossary alone (agent/expect_cases_prompt.md) — each in
sessions that see those files only, in a temporary folder outside the product,
without the token, in small portions (5 test files, 2 designs, 10
requirements a session) with a checklist the watcher makes of every test,
design and criterion, asked once more, told why, when an answer is refused or
leaves one out (D5 A); the results go to .qf/reviews/<n>-<sha>.tests.yaml,
.stories.yaml and .expected.yaml, also copied into the reviewer's copy, where
its rights reach them (FB-84). The expected cases are numbered there too
(.cases.yaml), each with the test the last approval found when that test's
file is unchanged since; the reviewer gives the test of the rest, and
post_review_tool --described puts the lists into its record, so it never
copies them (P2 B). Before the session the watcher checks the reviewer's
preconditions once — the token's account is one of review.agents and
read_config is ok — and tells the session to skip them (E2). A test file,
or a design, described before with the same content and the same instructions
is not described again: its description is kept by its content in
.qf/reviews/described/, so a round describes only what changed (FB-88); so
are the expected cases of a requirement, by its criteria and the glossary
(FB-89).

A head after one the reviewer agent reviewed is reviewed from that review:
the prompt names that head and the files changed since, and the reviewer
reads those, what they touch and the fixes of the open findings (FB-90). An
approval carries over to the new head, posted by the watcher with one line
saying so, when every file changed since the approved head is the
framework's feedback log, the framework pin the pull request does not change,
or a file now as it is on the default branch, brought by merging it (FB-89,
D1 A) — also when a new release changed the reviewer's method (D2 A). When an
approval exists but cannot carry over, the watcher's line names the files
that stopped it, and so does the first line of the review's log (D4 A).

Every event is one line with the time, and so is every change of a pull
request's state, naming who acts next: waits for CI, gates red (the author
fixes them), waits for a review by the people of quality_framework_config.yaml review.people with
the address where they act — opened in the browser of this computer, once per
head, so the person never copies a link (FB-68) — ready to merge — and a warning when a head
has no crossing sign after 10 minutes, since CI may not run at all.

A session that ends without a review —
the reviewer stopped, asked a question, the token was refused, or the session
ran out of time (20 minutes, a limit for a stuck session; a line every 5
minutes says a review is still running) — is shown as a banner: why, what to
do, and the session's log (.qf/reviews/<n>-<sha>.log), in red where the
terminal shows colour (NO_COLOR switches it off), with a desktop notification
where the system has one. The
watcher goes on with the other pull requests; a stopped head is not retried on
its own: type R and Enter to review the stopped heads again. A session — the
review's or a describe session — stopped by the agent's usage limit is the
exception (FB-87): the watcher tries that head again
every 10 minutes, one line each time, until the limit resets. Ctrl+C ends it
with the day's summary, the heads still stopped listed again.

When the framework it runs from moves to a newer version — the agent moved
the pin — the watcher says so and starts again from it on its own, between
two reviews, with the same command line and environment, so the token stays
and no person is needed (FB-86); a stopped head is then reviewed again, as by
R. Never to an older version (a branch pinned before), and never while paused:
only the person releases that.

    QF_HOST_TOKEN="$(cat ~/.aspice_agent_secrets/reviewer_bot_github_token/<owner>)" \\
        python .framework/tools/watch_reviews_tool.py --root .

The token is given to the watcher alone, for its life: the terminal never
holds it, and neither does the .env (PowerShell: QUICKSTART step 9).
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

if __package__ in (None, ""):  # run as a script: make the framework's packages importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.ask_person_tool import check  # noqa: E402
from agent.ask_person_tool import render as ask  # noqa: E402
from tools.read_host_tool import HOST_TOKEN, Host, HostError, read_host, repository  # noqa: E402
from tools.read_product_config_tool import (  # noqa: E402
    ConfigError,
    ProductConfig,
    read_product_config,
)
from tools.render_page_tool import open_page  # noqa: E402
from tools.start_session_tool import (  # noqa: E402
    SessionError,
    command_for,
    default_ref,
    labelled,
    person_env_file,
    read_env,
    read_llm_models,
    record_cost,
)

__all__ = ["Stop", "Watcher", "banner", "due", "waits_for_person"]

WAITS_FOR_REVIEWER = "the reviewer agent's approval"
WAITS_FOR_PERSON = ("a review by ", "a person's review")  # post_merge_status_tool's words
NO_SIGN_AFTER = 10 * 60  # seconds a head may go without a crossing sign before a warning
LOGS = Path(".qf/reviews")
KEPT = LOGS / "described"  # each description by the content it describes (FB-88)
STOPPED = LOGS / "stopped"  # each stopped review, for the approver_bot to see
RETRY_REQUESTS = LOGS / "retry"  # a retry the approver_bot asks for: <n>-<head>
WIDTH = 72
TIMEOUT = 20 * 60  # seconds one review session may take: a limit for a stuck one
PROGRESS = 5 * 60  # seconds between the lines saying a review is still running
LIMIT_RETRY = 10 * 60  # seconds between tries of a head stopped by the agent's usage limit
STOP_GRACE = 5 * 60  # seconds a running session may still take once a stop signal came
LOOK = 10  # seconds between looks at a running session, for a stop signal
SHOWN = 40  # files named in the reviewer's prompt; the rest counted
LIMITED = re.compile(r"hit your (?:\w+ )?limit|usage limit", re.IGNORECASE)
PORTION = {"tests": 5, "stories": 2, "expected": 10}  # files, designs, requirements per session
DESCRIBERS = {  # what is described -> the session that describes it
    "tests": "describe_tests",
    "stories": "describe_design",
    "expected": "expect_cases",
}


@dataclass(frozen=True)
class Stop:
    """A review session that ended without a review."""

    number: int
    head: str
    why: str
    do: str
    log: str
    title: str = "REVIEW STOPPED"
    limit: bool = False  # the agent's usage limit: tried again on its own


RETRY = check(
    {
        "question": "What do you do with the stopped review?",
        "options": "Retry: once you have done what Do says, the watcher reviews the head "
        "again. Stop: the review stays stopped, and you stop the watcher.",
        "select": ["retry (type 1 or R, then Enter)", "stop the watcher (Ctrl+C)"],
    }
)


def banner(stop: Stop, colour: bool = False) -> str:
    """The stopped review, impossible to miss: why, what to do, where the log is."""
    rule = "#" * WIDTH
    lines = [rule, f"#  {stop.title}: pull request #{stop.number}, head {stop.head[:7]}", "#"]
    for label, text in (("Why:", stop.why), ("Do:", stop.do)):
        lines += _wrapped(label, text)
        lines.append("#")
    lines += [f"#  Log:   {stop.log}", "#"]
    if not stop.limit:
        import textwrap

        for line in ask(RETRY).splitlines():
            lines += [f"#  {part}" for part in textwrap.wrap(line, WIDTH - 3)]
    lines.append(rule)
    text = "\n".join(lines)
    return f"\033[1;31m{text}\033[0m" if colour else text


def _wrapped(label: str, text: str) -> list[str]:
    import textwrap

    width = WIDTH - 11
    body = textwrap.wrap(" ".join(text.split()), width) or [""]
    first = f"#  {label:<6} {body[0]}"
    return [first] + [f"#         {line}" for line in body[1:]]


def waits_for_person(sign: str) -> bool:
    """Whether the crossing sign waits for a person's review."""
    return any(words in sign for words in WAITS_FOR_PERSON)


def due(host: Host, repo: str, agents: set[str], done: set[tuple[int, str]]) -> list[tuple]:
    """The heads to review now: open, the crossing sign waiting for the reviewer
    agent, no review of that head by it yet, and not tried in this run."""
    found = []
    for number in host.open_pull_requests(repo):
        pull = host.pull_request(repo, number)
        if pull is None or (number, pull.head) in done:
            continue
        if any(r.author in agents and r.commit == pull.head for r in pull.reviews):
            continue
        sign = host.merge_sign(repo, pull.head) or ""
        if WAITS_FOR_REVIEWER in sign:
            found.append((number, pull.head))
    return found


def _prompt(
    config: ProductConfig,
    repo: str,
    number: int,
    described: dict[str, str] | None = None,
    copy: Path | None = None,
    since: tuple[str, str, list[str]] | None = None,
    files: tuple[str, ...] = (),
    head: str = "",
    login: str = "",
) -> str:
    framework = config.framework_dir.resolve().as_posix()
    described = described or {}
    checked = (  # E2: the chores done once by the watcher, not by every session
        f" The watcher checked the preconditions for you: gh acts as {login}, one of "
        f"review.agents; the token reads {repo} and its CI; the crossing sign says every gate "
        "but the reviews passed on this head; read_config is ok on the product. Skip the "
        "runbook's Preconditions and the method's Wait for green."
        if login
        else ""
    )
    here = (
        f" You are in a copy of the pull request's head the watcher made, {copy}: review "
        "there and make no copy of your own; write your record under .qf/reviews/ of this "
        f"folder. The product is {config.root.resolve()}."
        if copy is not None
        else ""
    )
    prefix = described.get("prefix", "")
    tests = (
        f" The tests a person would review are described already, in {described['tests']}: "
        "never describe a test yourself, and do not copy them into your record."
        if "tests" in described
        else ""
    )
    stories = (
        f" The changed designs are told as stories already, in {described['stories']}: never "
        "write or change a story, and do not copy them into your record. For each gap you "
        "approve, write under `gaps` what the build does there now, the lines that decide it "
        "and what follows for the user."
        if "stories" in described
        else ""
    )
    expected = (
        f" The cases expected of the criteria are listed and numbered in {described['cases']}; "
        "a case whose `test` is filled keeps the test an earlier approval found, its test file "
        "unchanged since. Under `cases` in your record give, for each case whose `test` is "
        "empty, its id and the test that checks it (`E7: <file>::<test>`) or `missing`, and "
        "the same for a filled one you hold wrong; never add, drop or change a case."
        if "cases" in described
        else ""
    )
    filling = (
        f" Post with --described {prefix}: post_review_tool puts the described tests, the "
        "stories and the expected cases with their tests into your record itself."
        if prefix
        else ""
    )
    listed = (
        f" The pull request changes {len(files)} file(s): {_shown(files)}; read each by its "
        "path (gh pr diff --name-only lists them all)."
        if files
        else ""
    )  # a session that may not list folders cannot guess an added file's name (FB-5)
    reviewed = (
        f" The head you review is {head}: post your review with --head {head}, never on "
        "another head (FB-11)."
        if head
        else ""
    )
    later = ""
    if since is not None:
        reviewed, state, changed = since
        later = (
            f" You reviewed this pull request before, at {reviewed} ({state.lower()}); since "
            f"then {len(changed)} file(s) changed: {_shown(changed) or 'none'}. This is a later "
            "round: review it as the method's Changes says."
        )
    return (
        f"Follow {framework}/agent/run_reviewer_agent.md for pull request #{number} of {repo}."
        f"{here}{checked}{reviewed}{listed}{tests}{stories}{expected}{filling}{later} "
        "You run unattended: "
        "if you must stop or ask, do not wait for an answer — end "
        "with one line starting 'STOPPED:' saying why, and one starting 'DO:' saying what the "
        "person does."
    )


def _shown(files) -> str:
    """The first SHOWN files, the rest counted."""
    files = list(files)
    more = f" and {len(files) - SHOWN} more" if len(files) > SHOWN else ""
    return ", ".join(files[:SHOWN]) + more


def _describe_prompt(config: ProductConfig, files: list[str], what: str = "tests") -> str:
    """The describe instructions themselves, so the session needs no file but the
    tests, or the designs."""
    name, task = {
        "tests": ("describe_tests_prompt.md", "Describe the tests of"),
        "stories": ("describe_design_prompt.md", "Tell as stories the designs of"),
        "expected": ("expect_cases_prompt.md", "List the cases expected of the criteria in"),
    }[what]
    rules = (Path(__file__).resolve().parents[1] / "agent" / name).read_text()
    rules = rules.split("## You", 1)[-1]
    return (
        f"{task} these files, which are all this folder holds: "
        f"{' '.join(files)}. Read nothing else.\n\n## You{rules}"
    )


@dataclass
class Watcher:
    config: ProductConfig
    host: Host
    repo: str
    command: object = None  # prompt -> argv
    describe: object = None  # prompt -> argv, or {kind: prompt -> argv}; None: none
    settings: dict = field(default_factory=dict)  # the person's .env, for every session
    out: object = print
    colour: bool = False
    notify: object = None
    done: set = field(default_factory=set)
    stopped: dict = field(default_factory=dict)  # (number, head) -> Stop
    reviews: int = 0
    timeout: int = TIMEOUT
    progress: int = PROGRESS
    clock: object = time.monotonic
    shown: dict = field(default_factory=dict)  # number -> (head, the state last shown)
    unsigned: dict = field(default_factory=dict)  # (number, head) -> when first seen unsigned
    paused: bool = False  # a reviewer changed the work: no review until the person types R
    copy: object = None  # (root, number, head, folder) -> bool; None: a git worktree of the head
    limited: dict = field(default_factory=dict)  # (number, head) -> when the usage limit stopped it
    opener: object = open_page  # address -> the address, saying whether it opened
    post: object = None  # (number, head, body[, event]) -> None, as the reviewer; None: the host
    stopping: threading.Event = field(default_factory=threading.Event)  # a stop signal came
    stop_grace: int = STOP_GRACE
    look: int = LOOK
    requested: set = field(default_factory=set)  # heads retried at the approver_bot's request
    main_ref: object = None  # () -> the default branch's ref, fetched (origin/main); None: none
    login: object = None  # () -> the account the token acts as; None: the reviewer checks it

    def say(self, text: str) -> None:
        self.out(f"{datetime.now():%H:%M}  {text}")

    def once(self) -> None:
        agents = set(self.config.review_agents)
        self._requested_retries()
        for (number, head), since in [] if self.paused else list(self.limited.items()):
            if self.stopping.is_set():
                return
            if self.clock() - since < LIMIT_RETRY:
                continue
            pull = self.host.pull_request(self.repo, number)
            if pull is None or pull.head != head:  # closed, or a newer head is due instead
                self.limited.pop((number, head), None)
                self.stopped.pop((number, head), None)
                continue
            self.review(number, head)
        for number, head in [] if self.paused else due(self.host, self.repo, agents, self.done):
            if self.paused or self.stopping.is_set():
                break
            self.done.add((number, head))
            self.review(number, head)
        for number in self.host.open_pull_requests(self.repo):
            pull = self.host.pull_request(self.repo, number)
            if pull is not None:
                reviewed = any(r.author in agents and r.commit == pull.head for r in pull.reviews)
                sign = self.host.merge_sign(self.repo, pull.head)
                self.report(number, pull.head, sign, reviewed, pull)

    def report(self, number: int, head: str, sign: str | None, reviewed: bool, pull=None) -> None:
        """One line when a pull request's state changes, naming who acts next."""
        state = self.state(number, head, sign, reviewed, pull)
        if state is None or self.shown.get(number) == (head, state):
            return
        self.shown[number] = (head, state)
        if sign is not None and waits_for_person(sign):  # where the person acts, opened
            address = self.address(number, pull)
            state = state.replace(address, self.opener(address))
        self.say(f"#{number} head {head[:7]}: {state}")

    def state(
        self, number: int, head: str, sign: str | None, reviewed: bool, pull=None
    ) -> str | None:
        if sign is None:
            first = self.unsigned.setdefault((number, head), self.clock())
            if self.clock() - first >= NO_SIGN_AFTER:
                return f"no crossing sign after {NO_SIGN_AFTER // 60} min: check that CI runs"
            return None
        if sign == "Ready to merge":
            return "ready to merge; the agent merges"
        if "gates running" in sign:
            return "waits for CI (gates running)"
        if "gates red" in sign:
            gates = sign.split("gates red", 1)[1].lstrip(": ").strip() or "see CI"
            return f"gates red ({gates}): the author fixes them, no review yet"
        if WAITS_FOR_REVIEWER in sign:
            started = reviewed or (number, head) in self.done  # its own line, or a banner
            return None if started else "waits for the reviewer agent"
        if waits_for_person(sign):
            people = " or ".join(self.config.review_people) or "a person"
            return f"waits for a review by {people}: {self.address(number, pull)}"
        return None

    def address(self, number: int, pull) -> str:
        """Where the person acts: CI's checkpoint-4 comment, else the changes,
        where Review changes → Approve is."""
        from tools.post_checkpoint_review_tool import MARK

        page = f"https://github.com/{self.repo}/pull/{number}"
        notes = [n for n in (pull.notes if pull else ()) if n.bot and MARK in n.body]
        return f"{page}#issuecomment-{notes[-1].id}" if notes else f"{page}/files"

    def review(self, number: int, head: str) -> None:
        last = self._last_review(number, head)
        blocked = ""
        if last is not None:
            carried, blocking = self._carry_over(number, head, last)
            if carried:
                return
            if blocking:  # an approval that could not carry over: why, kept (D4 A)
                blocked = (
                    f"Full review although {last[0].commit[:7]} was approved: changed since, "
                    f"not carried over: {_shown(blocking)}."
                )
                self.say(f"#{number} head {head[:7]}: {blocked}")
        self.say(f"#{number} head {head[:7]}: review started")
        log = LOGS / f"{number}-{head[:7]}.log"
        (self.config.root / LOGS).mkdir(parents=True, exist_ok=True)
        token = os.environ.get(HOST_TOKEN, "")
        env = {**os.environ, **self.settings, "GH_TOKEN": token}  # gh posts as reviewer
        described, failed = self.describe_work(number, head)
        if failed is not None:
            self._halt(failed)
            return
        copy = self.config.root / LOGS / f"{number}-{head[:7]}"
        if not (self.copy or _copy_head)(self.config.root, number, head, copy):
            stop = Stop(
                number,
                head,
                "The pull request's head could not be fetched into a copy of the reviewer's "
                "own.",
                "Check that the product folder reaches its origin (git fetch), then type R and "
                "Enter to review this head again.",
                log.as_posix(),
            )
            self._halt(stop)
            return
        described = _hand_over(described, self.config.root, copy)
        if "expected" in described:
            described["cases"] = self._cases(number, head, copy, described["expected"])
        if described:
            described["prefix"] = (LOGS / f"{number}-{head[:7]}").as_posix()
        login, failed = self._chores(number, head, copy, log)
        if failed is not None:
            _remove_copy(self.config.root, copy)
            self._halt(failed)
            return
        before = folder_state(copy)
        try:
            since = (last[0].commit[:7], last[0].state, last[1]) if last else None
            output, timed_out = self._run(number, head, env, described, copy, since, login)
        except OSError as err:
            output, timed_out = f"The agent could not be started: {err}", False
        (self.config.root / log).write_text(f"{blocked}\n{output}" if blocked else output)
        self.reviews += 1
        _keep_records(copy, self.config.root / LOGS)
        changed = _changes(before, folder_state(copy))
        if changed:
            self.paused = True
            stop = Stop(
                number,
                head,
                f"The reviewer's copy of the head changed during the review: {changed}. A "
                "reviewer never changes the work, and the command that starts it must prevent "
                "it (QF_COMMAND_TO_START_REVIEWER_SESSION, with the rights of QUICKSTART step 8)."
                f"{self._withdraw(number, head, changed)}",
                f"Verify your LLM settings; the copy is kept, to see the change, at "
                f"{copy.relative_to(self.config.root).as_posix()}. Reviews are paused: type R "
                "to resume.",
                log.as_posix(),
                "REVIEWER CHANGED THE WORK",
            )
            self._halt(stop)
            return
        pull = self.host.pull_request(self.repo, number)
        agents = set(self.config.review_agents)
        posted = [r for r in (pull.reviews if pull else ()) if r.author in agents]
        posted = [r for r in posted if r.commit == head]
        if posted:
            _remove_copy(self.config.root, copy)
            self.say(f"#{number} head {head[:7]}: {_outcome(posted[-1].state)}")
            self.stopped.pop((number, head), None)
            (self.config.root / STOPPED / f"{number}-{head}.yaml").unlink(missing_ok=True)
            self.limited.pop((number, head), None)
            return
        self._halt(_stop(number, head, output, timed_out, log.as_posix(), self.timeout))

    def _last_review(self, number: int, head: str) -> tuple | None:
        """The reviewer agent's latest decision on an earlier head of the pull
        request, and the files changed since that head; None when there is none,
        or the two heads cannot be compared."""
        pull = self.host.pull_request(self.repo, number)
        agents = set(self.config.review_agents)
        earlier = [
            r
            for r in (pull.reviews if pull else ())
            if r.author in agents and r.state in ("APPROVED", "CHANGES_REQUESTED")
        ]
        if not earlier or earlier[-1].commit == head:
            return None
        changed = _changed_since(self.config.root, number, earlier[-1].commit, head)
        return None if changed is None else (earlier[-1], changed, pull)

    def _carry_over(self, number: int, head: str, last: tuple) -> tuple[bool, list[str]]:
        """The approval of the last head posted again on this one when nothing the
        review read changed since (FB-89, D1 A): every file changed since is the
        framework feedback log, the framework pin the pull request does not change,
        or a file now as it is on the default branch — brought by a merge of it,
        reviewed there. A release that changes the reviewer's method does not stop
        it (D2 A). Returns whether it carried over, and the files that stopped it
        (none when the last decision was no approval)."""
        review, changed, pull = last
        if review.state != "APPROVED":
            return False, []
        pin = self.config.relative(self.config.framework_dir).rstrip("/")
        feedback = self.config.relative(self.config.framework_feedback_file)
        rest = [f for f in changed if f != feedback and not (f == pin and f not in pull.files)]
        if rest:
            ref = self.main_ref() if self.main_ref else None
            merged = _as_on(self.config.root, head, rest, ref) if ref else set()
            rest = [f for f in rest if f not in merged]
        if rest:
            return False, sorted(rest)
        note = (
            f"Carried over from {review.commit[:7]}: since then only "
            f"{', '.join(sorted(changed)) or 'nothing'} changed — the framework's feedback "
            "log, its pin, or files now as they are on the default branch — so nothing this "
            "review read changed."
        )
        body = f"{note}\n\n{review.body}"
        try:
            (self.post or self._post_as_reviewer)(number, head, body)
        except (HostError, OSError) as err:
            self.say(f"#{number} head {head[:7]}: the approval could not be carried over ({err})")
            return False, []
        self.say(f"#{number} head {head[:7]}: approval of {review.commit[:7]} carried over")
        return True, []

    def _chores(self, number: int, head: str, copy: Path, log: Path) -> tuple[str, Stop | None]:
        """The reviewer's preconditions, checked once here instead of by every session
        (E2): the account the token acts as is one of review.agents, and read_config
        is ok on the product, as the runbook runs it. The token read the repository when
        the watcher started, and the crossing sign that started this review read the
        head's CI. Returns the account, empty when not checked here, or why it stops."""
        if self.login is None:
            return "", None
        from agent.read_config_tool import read_config

        try:
            account = self.login()
        except (HostError, OSError) as err:
            return "", Stop(
                number,
                head,
                f"The reviewer's token could not be checked: {err}",
                "Check the token (QUICKSTART step 3, item 5), then type R and Enter.",
                log.as_posix(),
            )
        if account not in self.config.review_agents:
            return "", Stop(
                number,
                head,
                f"The token acts as {account or 'nobody'}, not as one of review.agents "
                f"({', '.join(self.config.review_agents)}).",
                "Start the watcher with the reviewer agent's token (QUICKSTART step 9).",
                log.as_posix(),
            )
        _, problems = read_config(self.config.root)
        if problems:
            return "", Stop(
                number,
                head,
                "The product's configuration is not valid (read_config): "
                + "; ".join(f"{p.rule}: {p.message}" for p in problems[:3]),
                "Fix what read_config reports, then type R and Enter to review this head again.",
                log.as_posix(),
            )
        return account, None

    def _cases(self, number: int, head: str, copy: Path, expected: str) -> str:
        """The expected cases numbered (E1, E2 …), each with the test the last approval
        found when that test's file is unchanged since (P2 B): the reviewer gives the
        rest. Written in the copy, kept beside the other described files."""
        import yaml

        from tools.classify_pull_request_tool import review_record

        cases = yaml.safe_load((copy / expected).read_text()) or []
        pull = self.host.pull_request(self.repo, number)
        agents = set(self.config.review_agents)
        approved = [
            r
            for r in (pull.reviews if pull else ())
            if r.author in agents and r.state == "APPROVED" and r.commit != head
        ]
        found: dict[tuple, str] = {}
        if approved:
            record, _ = review_record(approved[-1].body, pull.notes, approved[-1].author)
            changed = _changed_since(self.config.root, number, approved[-1].commit, head)
            for e in (record or {}).get("expected") or []:
                test = str(e.get("test") or "")
                if changed is not None and test != "missing" and test.split("::")[0] not in changed:
                    found[(e.get("requirement"), e.get("criterion"), e.get("case"))] = test
        numbered = [
            {
                "id": f"E{i}",
                **case,
                "test": found.get((case["requirement"], case["criterion"], case["case"])),
            }
            for i, case in enumerate(cases, 1)
        ]
        name = LOGS / f"{number}-{head[:7]}.cases.yaml"
        text = yaml.safe_dump(numbered, sort_keys=False, allow_unicode=True)
        (copy / name).write_text(text)
        (self.config.root / name).write_text(text)
        return name.as_posix()

    def _withdraw(self, number: int, head: str, changed: str) -> str:
        """The approval the session posted on this head withdrawn, by a later review
        that requests changes: a session that changed the work gave no review (FB-8).
        What became of it, as a sentence for the banner; empty when it posted none."""
        pull = self.host.pull_request(self.repo, number)
        agents = set(self.config.review_agents)
        if not any(r.author in agents for r in (pull.approvals() if pull else ())):
            return ""
        body = (
            f"Withdrawn: this review's copy of the head changed while it ran ({changed}), "
            "so its approval does not count. A new review follows once the person resumes."
        )
        try:
            (self.post or self._post_as_reviewer)(number, head, body, "REQUEST_CHANGES")
        except (HostError, OSError) as err:
            return f" Its approval could NOT be withdrawn ({err}): do not merge on it."
        return " Its approval is withdrawn: a review requesting changes now stands in its place."

    def _post_as_reviewer(self, number: int, head: str, body: str, event: str = "APPROVE") -> None:
        from tools.post_review_tool import _post
        from tools.read_host_tool import API

        token = os.environ.get(HOST_TOKEN, "")
        api = os.environ.get("GITHUB_API_URL", API)
        _post(token, self.repo, number, head, event, body, api)

    def _halt(self, stop: Stop) -> None:
        """A head that stopped: it waits for R, or, stopped by the usage limit, is
        tried again on its own — one banner, then one line per try."""
        key = (stop.number, stop.head)
        again = stop.limit and key in self.limited
        self.stopped[key] = stop
        self._keep_stop(stop)
        if stop.limit:
            self.limited[key] = self.clock()
        else:
            self.limited.pop(key, None)
        if again:
            self.say(
                f"#{stop.number} head {stop.head[:7]}: usage limit still reached; "
                f"trying again in {LIMIT_RETRY // 60} min"
            )
            return
        self.out(banner(stop, self.colour))
        if self.notify:
            self.notify(f"{stop.title.capitalize()}: #{stop.number}", stop.why)

    def describe_work(self, number: int, head: str) -> tuple[dict[str, str], Stop | None]:
        """The tests a person would review, described, the changed designs, told
        as stories, and with the results the cases expected of the criteria they
        prove — each in a session that sees those files alone: the head is
        unpacked from the host, the files are copied into an otherwise empty
        folder, and the session runs there, without the reviewer's token. Returns
        each result's file by kind (tests, stories, expected), or why one failed; nothing to
        describe gives neither. The folders are temporary ones outside the product,
        and the instructions come in the prompt, so no session has a path to the
        requirements."""
        if self.describe is None:
            return {}, None
        import shutil as _shutil

        tree = self.config.root / LOGS / f"{number}-head"
        env = {**os.environ, **self.settings}
        env = {k: v for k, v in env.items() if k not in ("GH_TOKEN", HOST_TOKEN)}
        try:
            _shutil.rmtree(tree, ignore_errors=True)
            if not _unpack(self.config.root, number, head, tree):
                return {}, None  # no copy of the head: the reviewer describes them itself
            from tools.classify_pull_request_tool import classify

            config = read_product_config(tree)
            pull = self.host.pull_request(self.repo, number)
            found = classify(config, pull.files if pull else ())
            design_dir = config.relative(config.detailed_design_dir).rstrip("/")
            designs = [
                f"{design_dir}/{d}{suffix}"
                for d in found.designs
                for suffix in (".md", ".sequence.json")
                if (tree / design_dir / f"{d}{suffix}").is_file()
            ]
            described: dict[str, str] = {}
            for what, files in (("tests", list(found.candidates)), ("stories", designs)):
                if not files:
                    continue
                kept, stop = self._describe(number, head, env, tree, config, what, files)
                if stop is not None:
                    return {}, stop
                described[what] = kept
            if found.proves:
                criteria = _criteria(config, found.proves)
                glossary = config.relative(config.glossary_file)
                files = [glossary] if (tree / glossary).is_file() else []
                kept, stop = self._describe(
                    number, head, env, tree, config, "expected", files, criteria
                )
                if stop is not None:
                    return {}, stop
                described["expected"] = kept
            return described, None
        except (ConfigError, OSError) as err:
            return {}, Stop(
                number,
                head,
                f"The work could not be described: {err}",
                "Read the log, then type R and Enter to review this head again.",
                (LOGS / f"{number}-{head[:7]}.log").as_posix(),
            )
        finally:
            _shutil.rmtree(tree, ignore_errors=True)

    def _describe(
        self, number, head, env, tree, config, what, files, criteria=None
    ) -> tuple[str, Stop | None]:
        """One describe session in a folder of these files only — and, for the
        expected cases, criteria.yaml; its checked result's file, or why it failed.
        A test file or design described before, with the same content and
        instructions, keeps its description and is not given to the session."""
        import yaml

        log = LOGS / f"{number}-{head[:7]}.{what}.log"
        units, by = _units(what, files, criteria)
        told = {r["requirement"]: r for r in criteria or ()}
        rules = _describe_prompt(self.config, [], what)
        keys = {u: _key(rules, tree, n, told.get(u)) for u, n in units.items()}
        kept_dir = self.config.root / KEPT
        known = {
            u: yaml.safe_load((kept_dir / f"{k}.yaml").read_text())
            for u, k in keys.items()
            if (kept_dir / f"{k}.yaml").is_file()
        }
        if units:
            files = list(
                dict.fromkeys(f for u, names in units.items() if u not in known for f in names)
            )
        if criteria is not None:
            criteria = [r for r in criteria if r["requirement"] not in known]
        (self.config.root / log).write_text(
            f"Described before: {', '.join(known)}\n" if known else ""
        )
        entries = []
        for part_files, part_criteria in _portions(what, files, criteria, units):
            got, stop = self._session_of(
                number, head, env, tree, config, what, part_files, part_criteria
            )
            if stop is not None:
                return "", stop
            entries += got
        if units:
            kept_dir.mkdir(parents=True, exist_ok=True)
            for u in units:
                if u not in known:
                    known[u] = [e for e in entries if e[by] == u]
                    (kept_dir / f"{keys[u]}.yaml").write_text(
                        yaml.safe_dump(known[u], sort_keys=False, allow_unicode=True)
                    )
            entries = [e for u in units for e in known[u]]
        kept = LOGS / f"{number}-{head[:7]}.{what}.yaml"
        (self.config.root / kept).write_text(
            yaml.safe_dump(entries, sort_keys=False, allow_unicode=True)
        )
        return kept.as_posix(), None

    def _session_of(
        self, number, head, env, tree, config, what, files, criteria
    ) -> tuple[list, Stop | None]:
        """One describe session on a portion, its answer checked against a checklist
        the watcher makes (each test, design or criterion); asked once more, told
        why, when the answer is refused (D5 A). Its entries, or why it failed."""
        import shutil as _shutil
        import tempfile

        import yaml

        log = LOGS / f"{number}-{head[:7]}.{what}.log"
        wanted = _checklist(what, tree, files, criteria)
        refused = ""
        for attempt in (1, 2):
            alone = Path(tempfile.mkdtemp(prefix="qf-describe-"))  # outside the product
            try:
                names = list(files)
                for name in names:
                    target = alone / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    _shutil.copyfile(tree / name, target)
                if criteria is not None:
                    (alone / "criteria.yaml").write_text(
                        yaml.safe_dump(criteria, sort_keys=False, allow_unicode=True)
                    )
                    names = ["criteria.yaml", *names]
                describe = self.describe
                if isinstance(describe, dict):
                    describe = describe[DESCRIBERS[what]]
                prompt = _describe_prompt(self.config, names, what) + _listed(what, wanted)
                if refused:
                    prompt += (
                        f"\n\nYour first answer was refused: {refused} Answer again, the "
                        "whole list, every item of the checklist."
                    )
                output, timed_out = self._session(
                    describe(prompt), alone, env, number, head, DESCRIBERS[what]
                )
            finally:
                _shutil.rmtree(alone, ignore_errors=True)
            with (self.config.root / log).open("a") as kept:
                kept.write(output if output.endswith("\n") else output + "\n")
            if what == "tests":
                entries, why = _descriptions(output, names)
            elif what == "stories":
                entries, why = _stories(output, config, names)
            else:
                entries, why = _expected(output, criteria)
            left = _left_out(what, wanted, entries) if entries is not None else []
            if left and attempt == 1:
                entries, why = None, f"it leaves out {', '.join(left[:10])}."
            elif left:  # asked twice: kept, and what it still leaves out said in the log
                with (self.config.root / log).open("a") as kept:
                    kept.write(f"Left out after asking twice: {', '.join(left)}\n")
            limited = next((line for line in output.splitlines() if LIMITED.search(line)), None)
            if entries is None and limited and not timed_out:
                return [], _limit_stop(number, head, limited.strip(), log.as_posix())
            if entries is not None:
                return entries, None
            if timed_out:
                break
            refused = why
        failed = {
            "tests": "The tests could not be described: ",
            "stories": "The designs could not be told as stories: ",
            "expected": "The expected cases could not be listed: ",
        }[what]
        return [], Stop(
            number,
            head,
            failed + ("the session ran out of time." if timed_out else why),
            "Read the log, then type R and Enter to review this head again.",
            log.as_posix(),
        )

    def _run(
        self,
        number: int,
        head: str,
        env: dict,
        described: dict[str, str] | None = None,
        copy: Path | None = None,
        since: tuple[str, str, list[str]] | None = None,
        login: str = "",
    ) -> tuple[str, bool]:
        """The review session's output, and whether it ran out of time; the session
        runs in the head's copy."""
        pull = self.host.pull_request(self.repo, number)
        files = tuple(pull.files) if pull is not None else ()
        prompt = _prompt(self.config, self.repo, number, described, copy, since, files, head, login)
        argv = self.command(prompt)
        return self._session(argv, copy or self.config.root, env, number, head)

    def _session(
        self, argv, cwd: Path, env: dict, number: int, head: str, kind: str = "reviewer"
    ) -> tuple[str, bool]:
        """A session's answer, and whether it ran out of time; a line every few
        minutes says it is still running. Its cost goes to the ledger."""
        if self.stopping.is_set():
            return "The watcher is stopping: no session started.", True
        began = time.monotonic()
        env = labelled(env, kind, number, self.config.root)
        output, timed_out = self._wait(argv, cwd, env, number, head)
        answer = record_cost(
            self.settings,
            self.config.root,
            kind,
            output,
            llm=Path(argv[0]).name,
            seconds=time.monotonic() - began,
            pr=number,
            timed_out=timed_out,
        )
        return answer, timed_out

    def _wait(self, argv, cwd: Path, env: dict, number: int, head: str) -> tuple[str, bool]:
        process = subprocess.Popen(
            argv,
            cwd=cwd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        waited, said, limit = 0, 0, self.timeout
        while True:
            if self.stopping.is_set() and limit > waited + self.stop_grace:
                limit = waited + self.stop_grace
                self.say(
                    f"#{number} head {head[:7]}: stop signal: this session may take "
                    f"{_duration(self.stop_grace)} more, then the watcher ends"
                )
            step = min(self.progress - (waited - said), self.look, limit - waited)
            try:
                output, _ = process.communicate(timeout=step)
                return output or "", False
            except subprocess.TimeoutExpired:
                waited += step
                if waited >= limit:
                    _end(process)
                    output, _ = process.communicate()
                    return output or "", True
                if waited - said >= self.progress:
                    said = waited
                    self.say(f"#{number} head {head[:7]}: still reviewing ({_duration(waited)})")

    def _keep_stop(self, stop: Stop) -> None:
        """The stop on disk, where the approver_bot's chat reads it."""
        import yaml

        folder = self.config.root / STOPPED
        folder.mkdir(parents=True, exist_ok=True)
        record = {
            "pull_request": stop.number,
            "head": stop.head,
            "why": stop.why,
            "log": stop.log,
            "changed_work": stop.title == "REVIEWER CHANGED THE WORK",
            "retried": (stop.number, stop.head) in self.requested,
        }
        (folder / f"{stop.number}-{stop.head}.yaml").write_text(
            yaml.safe_dump(record, sort_keys=False, allow_unicode=True), encoding="utf-8"
        )

    def _requested_retries(self) -> None:
        """Retry the stopped heads the approver_bot asks for (D123 A): once each, never
        while reviews are paused because a reviewer changed the work."""
        kept = self.config.root / STOPPED
        for path in sorted(kept.glob("*.yaml")) if kept.is_dir() else []:
            number, _, head = path.stem.partition("-")
            if not number.isdigit() or (int(number), head) not in self.stopped:
                path.unlink(missing_ok=True)  # reviewed since, or left by an earlier watcher
        folder = self.config.root / RETRY_REQUESTS
        for path in sorted(folder.glob("*-*")) if folder.is_dir() else []:
            path.unlink(missing_ok=True)
            number, _, head = path.name.partition("-")
            key = (int(number), head) if number.isdigit() else None
            if key is None or key not in self.stopped:
                continue
            if self.paused:
                why = "the approver_bot asks for a retry, but reviews are paused: you decide"
                self.say(f"#{number}: {why}")
            elif key in self.requested:
                self.say(f"#{number} head {head[:7]}: retried once already: you decide")
            else:
                self.requested.add(key)
                self.say(f"#{number} head {head[:7]}: reviewed again at the approver_bot's request")
                self.review(*key)

    def retry(self) -> None:
        """Each stopped head again — but not one whose pull request was closed or
        merged, or has a newer head: that one is dropped and said (FB-12)."""
        self.paused = False
        for number, head in list(self.stopped):
            if self.paused:
                break
            pull = self.host.pull_request(self.repo, number)
            if pull is None or pull.merged or pull.head != head:
                self.stopped.pop((number, head), None)
                self.limited.pop((number, head), None)
                (self.config.root / STOPPED / f"{number}-{head}.yaml").unlink(missing_ok=True)
                now = "is closed" if pull is None or pull.merged else f"is at {pull.head[:7]}"
                self.say(f"#{number} head {head[:7]}: not retried — the pull request {now}")
                continue
            self.review(number, head)

    def summary(self) -> str:
        lines = [f"Today: {self.reviews} review session(s), {len(self.stopped)} stopped"]
        lines += [f"  still stopped: #{s.number} ({s.why})" for s in self.stopped.values()]
        return "\n".join(lines)


def _duration(seconds: int) -> str:
    minutes = seconds / 60
    return f"{minutes:g} min" if minutes >= 1 else f"{seconds} s"


def _end(process) -> None:
    """End a session: the stop signal first, which keeps its transcript."""
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()


def _unpack(root: Path, number: int, head: str, into: Path) -> bool:
    """The pull request's head, fetched from the host and unpacked into a folder."""
    import io
    import tarfile

    fetch = subprocess.run(
        ["git", "-C", str(root), "fetch", "-q", "origin", f"pull/{number}/head"],
        capture_output=True,
    )
    if fetch.returncode != 0:
        return False
    archive = subprocess.run(["git", "-C", str(root), "archive", head], capture_output=True)
    if archive.returncode != 0:
        return False
    into.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(into, filter="data")
    return True


def _descriptions(output: str, files: list[str]) -> tuple[list | None, str]:
    """The describe session's list, checked against review.v1 and complete."""
    import yaml

    from tools.validate_contract_tool import validate

    text = output.strip()
    if text.startswith("```"):
        text = "\n".join(text.splitlines()[1:]).rsplit("```", 1)[0]
    try:
        entries = yaml.safe_load(text)
    except yaml.YAMLError as err:
        return None, f"its answer is not YAML ({err.__class__.__name__})."
    problems = validate({"person": "none", "findings": [], "tests": entries}, "review")
    if problems:
        return None, f"its answer breaks review.v1 at '{problems[0].path}': {problems[0].message}"
    missing = sorted(set(files) - {e["file"] for e in entries})
    if missing:
        return None, f"it describes no test of {', '.join(missing)}."
    return entries, ""


def _stories(output: str, config: ProductConfig, files: list[str]) -> tuple[list | None, str]:
    """The storyteller's list, checked against review.v1, a story for every design,
    and every step's source in its design."""
    import yaml

    from tools.classify_pull_request_tool import unsourced
    from tools.validate_contract_tool import validate

    text = output.strip()
    if text.startswith("```"):
        text = "\n".join(text.splitlines()[1:]).rsplit("```", 1)[0]
    try:
        entries = yaml.safe_load(text)
    except yaml.YAMLError as err:
        return None, f"its answer is not YAML ({err.__class__.__name__})."
    problems = validate({"person": "none", "findings": [], "stories": entries}, "review")
    if problems:
        return None, f"its answer breaks review.v1 at '{problems[0].path}': {problems[0].message}"
    designs = {Path(f).name.split(".")[0] for f in files}
    missing = sorted(designs - {e["design"] for e in entries})
    if missing:
        return None, f"it tells no story of {', '.join(missing)}."
    wrong = unsourced(config, entries)
    if wrong:
        return None, f"a step names a source the design does not have: {wrong[0]}."
    return entries, ""


def _criteria(config: ProductConfig, proves) -> list[dict]:
    """The statement and numbered acceptance criteria of each requirement proved:
    all the expected-cases session reads, with the glossary."""
    from tools.read_requirements_tool import read_requirements

    wanted = set(proves)
    out = []
    for req in read_requirements(config):
        uid = req.text("uid")
        if uid not in wanted:
            continue
        criteria = req.data.get("acceptance_criteria")
        out.append(
            {
                "requirement": uid,
                "statement": req.data.get("statement", ""),
                "criteria": [
                    {"criterion": i, **c}
                    for i, c in enumerate(criteria if isinstance(criteria, list) else [], 1)
                    if isinstance(c, dict)
                ],
            }
        )
    return sorted(out, key=lambda r: r["requirement"])


def _expected(output: str, criteria: list[dict]) -> tuple[list | None, str]:
    """The expected cases, checked against review.v1: each of a criterion that
    exists, and at least one for every requirement."""
    import yaml

    from tools.validate_contract_tool import validate

    text = output.strip()
    if text.startswith("```"):
        text = "\n".join(text.splitlines()[1:]).rsplit("```", 1)[0]
    try:
        entries = yaml.safe_load(text)
    except yaml.YAMLError as err:
        return None, f"its answer is not YAML ({err.__class__.__name__})."
    if not isinstance(entries, list):
        return None, "its answer is not a list of cases."
    tested = [{**e, "test": "missing"} if isinstance(e, dict) else e for e in entries]
    problems = validate({"person": "none", "findings": [], "expected": tested}, "review")
    if problems:
        return None, f"its answer breaks review.v1 at '{problems[0].path}': {problems[0].message}"
    counts = {r["requirement"]: len(r["criteria"]) for r in criteria}
    wrong = [
        f"{e['requirement']} criterion {e['criterion']}"
        for e in entries
        if not 1 <= e["criterion"] <= counts.get(e["requirement"], 0)
    ]
    if wrong:
        return None, f"it lists a case of a criterion that does not exist: {wrong[0]}."
    missing = sorted(set(counts) - {e["requirement"] for e in entries})
    if missing:
        return None, f"it lists no case of {', '.join(missing)}."
    return [{k: e[k] for k in ("requirement", "criterion", "case")} for e in entries], ""


def _copy_head(root: Path, number: int, head: str, into: Path) -> bool:
    """The pull request's head, fetched from the host, as a git worktree of its own:
    the reviewer's folder, never the author's. A copy left from an earlier session
    is replaced."""
    _remove_copy(root, into)
    fetch = subprocess.run(
        ["git", "-C", str(root), "fetch", "-q", "origin", f"pull/{number}/head"],
        capture_output=True,
    )
    if fetch.returncode != 0:
        return False
    add = subprocess.run(
        ["git", "-C", str(root), "worktree", "add", "-q", "--detach", str(into), head],
        capture_output=True,
    )
    return add.returncode == 0


def _remove_copy(root: Path, copy: Path) -> None:
    """The head's copy removed, and git told so."""
    if copy.exists():
        subprocess.run(
            ["git", "-C", str(root), "worktree", "remove", "--force", str(copy)],
            capture_output=True,
        )
        shutil.rmtree(copy, ignore_errors=True)
    subprocess.run(["git", "-C", str(root), "worktree", "prune"], capture_output=True)


def _hand_over(described: dict, root: Path, copy: Path) -> dict:
    """The described files, copied into the reviewer's copy, where its rights reach them;
    each named by its path there (FB-84)."""
    (copy / LOGS).mkdir(parents=True, exist_ok=True)
    handed = {}
    for what, path in described.items():
        name = Path(path).name
        shutil.copyfile(root / path, copy / LOGS / name)
        handed[what] = (LOGS / name).as_posix()
    return handed


def _keep_records(copy: Path, logs: Path) -> None:
    """The records the session wrote in its copy, kept in the product's .qf/reviews/."""
    records = copy / LOGS
    if records.is_dir():
        shutil.copytree(records, logs, dirs_exist_ok=True)


def folder_state(root: Path) -> tuple[str, frozenset[str]] | None:
    """The product folder's commit and changed files, .qf/ left out; None outside git."""
    head = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True
    )
    status = subprocess.run(
        ["git", "-C", str(root), "status", "--porcelain", "--untracked-files=all"],
        capture_output=True,
        text=True,
    )
    if head.returncode != 0 or status.returncode != 0:
        return None
    lines = {line for line in status.stdout.splitlines() if not line[3:].startswith(".qf/")}
    return head.stdout.strip(), frozenset(lines)


def _changes(before, after) -> str:
    """What changed in the folder between two states, in words; empty when nothing."""
    if before is None or after is None or before == after:
        return ""
    found = []
    if before[0] != after[0]:
        found.append(f"the commit moved from {before[0][:7]} to {after[0][:7]}")
    files = sorted({line[3:] for line in before[1] ^ after[1]})
    if files:
        found.append(", ".join(files[:5]) + (" …" if len(files) > 5 else "") + " changed")
    return "; ".join(found)


def _outcome(state: str) -> str:
    return {
        "APPROVED": "approved; CI decides whether a person reviews it",
        "CHANGES_REQUESTED": "changes requested; the author fixes them",
    }.get(state, f"reviewed ({state.lower()})")


def _stop(
    number: int, head: str, output: str, timed_out: bool, log: str, timeout: int = TIMEOUT
) -> Stop:
    """Why the session ended without a review, and what the person does."""
    if timed_out:
        return Stop(
            number,
            head,
            f"The session ran longer than {timeout // 60} minutes.",
            "Read the log, then type R and Enter to review this head again.",
            log,
        )
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    said = {
        k: line.split(":", 1)[1].strip()
        for line in lines
        for k in ("STOPPED", "DO")
        if line.upper().startswith(k + ":")
    }
    limited = next((line for line in lines if LIMITED.search(line)), None)
    if limited:
        return _limit_stop(number, head, limited, log)
    if any(code in output for code in ("HTTP 401", "Bad credentials")):
        return Stop(
            number,
            head,
            "The reviewer's token was refused (GitHub answered 401).",
            "Create a new token (QUICKSTART step 3, item 5), save it, and restart the " "watcher.",
            log,
        )
    why = said.get("STOPPED") or (lines[-1] if lines else "The session ended without a word.")
    do = said.get("DO") or "Act on the reason, then type R and Enter to review this head again."
    return Stop(number, head, why, do, log)


def _limit_stop(number: int, head: str, line: str, log: str) -> Stop:
    """A session stopped by the agent's usage limit: the watcher tries again on its own."""
    return Stop(
        number,
        head,
        f"The agent's usage limit was reached: {line}",
        f"Nothing: the watcher tries this head again every {LIMIT_RETRY // 60} minutes "
        "until the limit resets; type R and Enter to try now.",
        log,
        limit=True,
    )


def _units(
    what: str, files: list[str], criteria: list[dict] | None = None
) -> tuple[dict[str, list[str]], str]:
    """The files grouped as the entries name them — a test file, a design's files, or
    a requirement with the glossary — and the entry's field that names one."""
    if what == "tests":
        return {f: [f] for f in files}, "file"
    if what == "stories":
        groups: dict[str, list[str]] = {}
        for f in files:
            groups.setdefault(Path(f).name.split(".")[0], []).append(f)
        return groups, "design"
    return {r["requirement"]: list(files) for r in criteria or ()}, "requirement"


def _portions(what: str, files: list[str], criteria: list[dict] | None, units: dict):
    """The work cut into the small portions one describe session takes (D5 A):
    test files, designs with their files, or requirements with the glossary."""
    size = PORTION[what]
    if what == "expected":
        criteria = criteria or []
        for i in range(0, len(criteria), size):
            yield list(files), criteria[i : i + size]
        return
    if what == "stories":
        groups: dict[str, list[str]] = {}
        for f in files:
            groups.setdefault(Path(f).name.split(".")[0], []).append(f)
        designs = list(groups)
        for i in range(0, len(designs), size):
            yield [f for d in designs[i : i + size] for f in groups[d]], None
        return
    for i in range(0, len(files), size):
        yield files[i : i + size], None


def _checklist(what: str, tree: Path, files: list[str], criteria) -> list[str]:
    """What the answer must hold, one item each: every test of a Python test file
    (file :: test), every design, every criterion (REQ criterion n)."""
    import ast

    if what == "expected":
        return [
            f"{r['requirement']} criterion {c['criterion']}"
            for r in criteria or ()
            for c in r["criteria"]
        ]
    if what == "stories":
        return list(dict.fromkeys(Path(f).name.split(".")[0] for f in files))
    found = []
    for name in files:
        if not name.endswith(".py"):
            continue
        try:
            module = ast.parse((tree / name).read_text())
        except (SyntaxError, UnicodeDecodeError, OSError):
            continue
        found += [
            f"{name} :: {n.name}"
            for n in ast.walk(module)
            if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef) and n.name.startswith("test")
        ]
    return found


def _listed(what: str, wanted: list[str]) -> str:
    """The checklist, as the prompt's last section."""
    if not wanted:
        return ""
    head = {
        "tests": f"Describe exactly these {len(wanted)} tests, one entry each, none left out:",
        "stories": "Tell at least one story of each of these designs, none left out:",
        "expected": "List at least one case for each of these criteria, none left out:",
    }[what]
    return "\n\n## Your checklist\n\n" + head + "\n" + "\n".join(f"- {w}" for w in wanted) + "\n"


def _left_out(what: str, wanted: list[str], entries: list[dict]) -> list[str]:
    """The checklist's items the answer does not hold."""
    if what == "expected":
        have = {f"{e['requirement']} criterion {e['criterion']}" for e in entries}
    elif what == "stories":
        have = {e["design"] for e in entries}
    else:  # a test named with its class or its parameters counts by its own name
        own = re.compile(r"::|\.")
        have = {f"{e['file']} :: {own.split(str(e['test']).split('[')[0])[-1]}" for e in entries}
    return [w for w in wanted if w not in have]


def _key(instructions: str, tree: Path, names: list[str], criteria: dict | None = None) -> str:
    """A description's key: the instructions, each file's path and content, and for
    the expected cases the requirement's statement and criteria."""
    import json

    digest = hashlib.sha256(instructions.encode())
    for name in names:
        digest.update(b"\0" + name.encode() + b"\0" + (tree / name).read_bytes())
    if criteria is not None:
        digest.update(b"\0" + json.dumps(criteria, sort_keys=True).encode())
    return digest.hexdigest()


def _login(token: str) -> str:
    """The account the token acts as, from the host."""
    import json
    import urllib.error
    import urllib.request

    from tools.read_host_tool import API

    api = os.environ.get("GITHUB_API_URL", API)
    request = urllib.request.Request(
        f"{api}/user",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as answer:
            return str(json.load(answer).get("login") or "")
    except urllib.error.HTTPError as err:
        raise HostError(f"GitHub answered {err.code} for the token's account") from err


def _as_on(root: Path, head: str, files: list[str], ref: str) -> set[str]:
    """The files whose content at head is the same as on ref (both absent counts):
    brought by a merge of the default branch."""
    same = set()
    for name in files:
        here, there = (
            subprocess.run(
                ["git", "-C", str(root), "rev-parse", "-q", "--verify", f"{commit}:{name}"],
                capture_output=True,
                text=True,
            )
            for commit in (head, ref)
        )
        if here.stdout.strip() == there.stdout.strip():
            same.add(name)
    return same


def _changed_since(root: Path, number: int, before: str, head: str) -> list[str] | None:
    """The files that differ between an earlier head and this one; None when the
    two cannot be compared (an earlier head gone after a force push)."""
    subprocess.run(
        ["git", "-C", str(root), "fetch", "-q", "origin", f"pull/{number}/head"],
        capture_output=True,
    )
    diff = subprocess.run(
        ["git", "-C", str(root), "diff", "--name-only", before, head],
        capture_output=True,
        text=True,
    )
    return diff.stdout.split() if diff.returncode == 0 else None


def desktop_notification(title: str, text: str) -> None:
    """A notification where the system offers one; nothing otherwise."""
    try:
        if sys.platform == "darwin" and shutil.which("osascript"):
            script = f"display notification {_quoted(text)} with title {_quoted(title)}"
            subprocess.run(["osascript", "-e", script], capture_output=True, timeout=10)
        elif sys.platform.startswith("linux") and shutil.which("notify-send"):
            subprocess.run(["notify-send", title, text], capture_output=True, timeout=10)
        elif sys.platform == "win32" and shutil.which("powershell"):
            message = f"[System.Windows.Forms.MessageBox]::Show({_quoted(text)}, {_quoted(title)})"
            subprocess.Popen(
                [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    f"Add-Type -AssemblyName System.Windows.Forms; {message}",
                ]
            )
    except (OSError, subprocess.SubprocessError):
        pass


def _quoted(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


VERSION = re.compile(r'^version\s*=\s*"(\d+(?:\.\d+)*)"', re.M)
FRAMEWORK = Path(__file__).resolve().parents[1]  # the framework this file lies in


def framework_version(folder: Path = FRAMEWORK) -> tuple | None:
    """The version of the framework the watcher's file lies in, as it is on disk now."""
    try:
        found = VERSION.search((folder / "pyproject.toml").read_text())
    except OSError:
        return None
    return tuple(int(part) for part in found.group(1).split(".")) if found else None


def restart() -> None:
    """Run the watcher again in this process, from the framework now on disk: the same
    command line and environment, so the token stays and no person is needed (FB-86)."""
    os.execv(sys.executable, [sys.executable, *sys.argv])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--interval", type=int, default=60, help="seconds between looks")
    parser.add_argument("--once", action="store_true", help="look once, then stop")
    args = parser.parse_args(argv)
    if not os.environ.get(HOST_TOKEN):
        print(
            f"No {HOST_TOKEN}: start the watcher with the reviewer agent's token, in one line "
            "(QUICKSTART step 9).",
            file=sys.stderr,
        )
        return 2
    try:
        config = read_product_config(args.root)
        repo = repository(config.root)
        host = read_host()
        branch = host.default_branch(repo)  # the token reads the repository
    except (ConfigError, HostError) as err:
        print(err, file=sys.stderr)
        return 2
    settings = read_env(person_env_file())
    try:
        where = str(person_env_file())
        models = read_llm_models(config.root, default_ref(config.root, branch))  # merged only
        command = command_for("reviewer", settings, where, models)
        describe = {
            name: command_for(name, settings, where, models) for name in DESCRIBERS.values()
        }
    except SessionError as err:
        print(f"{err} (QUICKSTART step 8).", file=sys.stderr)
        return 2
    colour = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    watcher = Watcher(
        config,
        host,
        repo,
        main_ref=lambda: default_ref(config.root, branch),
        login=lambda: _login(os.environ[HOST_TOKEN]),
        command=command,
        describe=describe,
        settings=settings,
        out=print,
        colour=colour,
        notify=desktop_notification,
    )
    watcher.say(f"Watching {repo} (type 1 or R and Enter to retry stopped reviews; Ctrl+C to stop)")
    retry = threading.Event()

    def listen() -> None:
        for line in sys.stdin:
            if line.strip().lower() in ("r", "1"):
                retry.set()

    threading.Thread(target=listen, daemon=True).start()
    stopping = watcher.stopping
    signal.signal(signal.SIGTERM, lambda *_: stopping.set())
    started = framework_version()
    try:
        while not stopping.is_set():
            try:
                if retry.is_set():
                    retry.clear()
                    watcher.retry()
                watcher.once()
            except HostError as err:
                watcher.say(f"GitHub could not be read: {err}")
            now = framework_version()
            if started and now and now > started and not (watcher.paused or stopping.is_set()):
                watcher.say(f"The framework moved to {'.'.join(map(str, now))}: restarting from it")
                print("\n" + watcher.summary(), flush=True)
                restart()
                return 0
            if args.once:
                break
            stopping.wait(args.interval)
    except KeyboardInterrupt:
        pass
    if stopping.is_set():
        watcher.say("Stop signal: no new review starts; the watcher ends")
    print("\n" + watcher.summary())
    return 0


if __name__ == "__main__":
    sys.exit(main())
