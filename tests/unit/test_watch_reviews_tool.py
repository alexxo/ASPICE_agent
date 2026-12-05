"""tools/watch_reviews_tool.py — the reviewer starts on its own; a stop is impossible to miss."""

import sys
import threading
import time
from dataclasses import replace

import pytest
from product_builder import (
    AGENT,
    HOST_REPO,
    build_product,
    ledger_rows,
    pull_request,
    write_host,
)

from tools.read_host_tool import FileHost, Review
from tools.read_product_config_tool import read_product_config
from tools.watch_reviews_tool import Stop, Watcher, banner, due

WAITING = "Wait: the reviewer agent's approval"


def _host(tmp_path, signs, reviews=()):
    pulls = [pull_request(n, f"{n}" * 40, reviews=reviews) for n in (7, 8)]
    return FileHost(write_host(tmp_path / "host.json", pulls=pulls, signs=signs))


def test_only_heads_waiting_for_the_reviewer_are_due(tmp_path):
    host = _host(tmp_path, {"7" * 40: WAITING, "8" * 40: "Wait: gates running"})
    assert due(host, HOST_REPO, {AGENT}, set()) == [(7, "7" * 40)]


def test_every_head_is_reviewed_once(tmp_path):
    host = _host(tmp_path, {"7" * 40: WAITING})
    assert due(host, HOST_REPO, {AGENT}, {(7, "7" * 40)}) == []
    reviewed = [{"author": AGENT, "state": "APPROVED", "commit": "7" * 40, "body": ""}]
    assert due(_host(tmp_path, {"7" * 40: WAITING}, reviewed), HOST_REPO, {AGENT}, set()) == []


def test_the_banner_says_why_what_to_do_and_where_the_log_is():
    why, do = "The reviewer's token was refused.", "Create a new token."
    stop = Stop(26, "a41c9e0" * 6, why, do, "x.log")
    text = banner(stop)
    lines = text.splitlines()
    assert lines[0] == lines[-1] == "#" * 72
    assert "REVIEW STOPPED: pull request #26, head a41c9e0" in lines[1]
    assert "#  Why:   The reviewer's token was refused." in lines
    assert "#  Do:    Create a new token." in lines
    assert "#  Log:   x.log" in lines
    assert banner(stop, colour=True).startswith("\033[1;31m")


def test_no_llm_is_the_default(tmp_path, monkeypatch, capsys):
    """Without the person's .env the watcher starts nothing — no agent is assumed."""
    from product_builder import add_origin

    from tools import watch_reviews_tool

    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("QF_HOST_TOKEN", "reviewer-token")
    monkeypatch.setenv("QF_HOST_FILE", str(write_host(tmp_path / "host.json")))
    root = build_product(tmp_path / "product")
    add_origin(root)
    started = []
    monkeypatch.setattr(watch_reviews_tool, "Watcher", lambda *a, **k: started.append(a))
    assert watch_reviews_tool.main(["--root", str(root), "--once"]) == 2
    err = capsys.readouterr().err
    assert "QF_COMMAND_TO_START_REVIEW_SESSIONS" in err and ".aspice_agent_secrets" in err
    assert not started


def test_each_watcher_session_takes_its_own_command_else_the_fallback(tmp_path, monkeypatch):
    from product_builder import add_origin

    from tools import watch_reviews_tool

    home = tmp_path / "home"
    (home / ".aspice_agent_secrets").mkdir(parents=True)
    (home / ".aspice_agent_secrets/.env").write_text(
        "QF_COMMAND_TO_START_REVIEW_SESSIONS=claude -p {prompt}\n"
        "QF_COMMAND_TO_START_DESCRIBE_DESIGN_SESSION=codex exec {prompt}\n"
        "OPENAI_API_KEY=sk-test\n"
    )
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("QF_HOST_TOKEN", "reviewer-token")
    monkeypatch.setenv("QF_HOST_FILE", str(write_host(tmp_path / "host.json")))
    root = build_product(tmp_path / "product")
    add_origin(root)
    built = []
    real = watch_reviews_tool.Watcher
    monkeypatch.setattr(
        watch_reviews_tool, "Watcher", lambda *a, **k: built.append(real(*a, **k)) or built[-1]
    )
    assert watch_reviews_tool.main(["--root", str(root), "--once"]) == 0
    (w,) = built
    assert w.command("review #7") == ["claude", "-p", "review #7"]
    assert w.describe["describe_design"]("tell") == ["codex", "exec", "tell"]
    assert w.describe["describe_tests"]("describe") == ["claude", "-p", "describe"]
    assert w.settings["OPENAI_API_KEY"] == "sk-test"


class _Host:
    """A host the fake reviewer posts to."""

    def __init__(self, tmp_path):
        self.base = _host(tmp_path, {"7" * 40: WAITING})
        self.posted = []

    def open_pull_requests(self, repo):
        return [7]

    def merge_sign(self, repo, sha):
        return WAITING

    def pull_request(self, repo, number):
        pull = self.base.pull_request(repo, number)
        return replace(pull, reviews=tuple(self.posted))


@pytest.fixture
def watcher(tmp_path):
    root = build_product(tmp_path / "product", git=False)
    host = _Host(tmp_path)
    shown = []
    notes = []
    w = Watcher(
        read_product_config(root),
        host,
        HOST_REPO,
        out=shown.append,
        notify=lambda title, text: notes.append(title),
        copy=_folder,
    )
    return w, host, shown, notes


def _folder(root, number, head, into):
    """A copy of the head without git, for a host whose heads are made up."""
    into.mkdir(parents=True, exist_ok=True)
    return True


def _speaks(text):
    return lambda prompt: [sys.executable, "-c", f"print({text!r})"]


def test_a_posted_review_is_one_line(watcher):
    w, host, shown, notes = watcher

    def review(prompt):
        host.posted.append(Review(AGENT, "APPROVED", "7" * 40))
        return [sys.executable, "-c", "print('approved')"]

    w.command = review
    w.once()
    assert shown[-1].endswith("#7 head 7777777: approved; CI decides whether a person reviews it")
    assert notes == [] and w.stopped == {}


def test_a_session_ending_without_a_review_is_a_banner(watcher):
    w, host, shown, notes = watcher
    w.command = _speaks("STOPPED: REQ-0014 reads two ways.\nDO: Answer on the pull request.")
    w.once()
    assert "REVIEW STOPPED: pull request #7" in shown[-1]
    assert "REQ-0014 reads two ways." in shown[-1]
    assert notes == ["Review stopped: #7"]
    log = w.config.root / ".qf/reviews/7-7777777.log"
    assert "STOPPED:" in log.read_text()


def test_a_stop_is_kept_for_the_approver_bot_and_retried_once_at_its_request(watcher):
    """D123 A: the approver_bot sees each stop and may ask for one retry per head."""
    w, host, shown, _ = watcher
    w.command = _speaks("STOPPED: no answer.")
    w.once()
    kept = w.config.root / ".qf/reviews/stopped" / f"7-{'7' * 40}.yaml"
    assert "retried: false" in kept.read_text()
    retry = w.config.root / ".qf/reviews/retry" / f"7-{'7' * 40}"
    retry.parent.mkdir(parents=True)
    retry.write_text("approver_bot\n")
    w.once()
    assert w.reviews == 2 and "reviewed again at the approver_bot's request" in "\n".join(shown)
    assert "retried: true" in kept.read_text()
    retry.write_text("approver_bot\n")
    w.once()
    assert w.reviews == 2 and shown[-1].endswith("retried once already: you decide")


def test_no_retry_at_the_approver_bots_request_while_reviews_are_paused(watcher):
    w, host, shown, _ = watcher
    w.command = _speaks("STOPPED: no answer.")
    w.once()
    w.paused = True
    retry = w.config.root / ".qf/reviews/retry" / f"7-{'7' * 40}"
    retry.parent.mkdir(parents=True)
    retry.write_text("approver_bot\n")
    w.once()
    assert w.reviews == 1 and "reviews are paused: you decide" in shown[-1]


def test_a_refused_token_says_to_make_a_new_one(watcher):
    w, host, shown, _ = watcher
    w.command = _speaks("GitHub refused /repos/acme/login: HTTP 401")
    w.once()
    assert "token was refused" in shown[-1] and "QUICKSTART step 3, item 5" in shown[-1]


def test_a_stopped_head_waits_for_r_and_the_summary_lists_it(watcher):
    w, host, shown, _ = watcher
    w.command = _speaks("STOPPED: no answer.")
    w.once()
    w.once()  # not retried on its own
    assert w.reviews == 1
    assert "still stopped: #7 (no answer.)" in w.summary()

    def review(prompt):
        host.posted.append(Review(AGENT, "CHANGES_REQUESTED", "7" * 40))
        return [sys.executable, "-c", "print('done')"]

    w.command = review
    w.retry()
    assert w.stopped == {} and "changes requested" in shown[-1]


def test_the_prompt_names_the_head_to_post_on(watcher):
    """FB-11: the reviewer posts on the head it read, never on one pushed meanwhile."""
    w, _, _, _ = watcher
    prompts = []

    def speak(prompt):
        prompts.append(prompt)
        return [sys.executable, "-c", "print('STOPPED: no answer.')"]

    w.command = speak
    w.once()
    assert f"post your review with --head {'7' * 40}" in prompts[0]


@pytest.mark.parametrize(("moved", "said"), [({"head": "8" * 40}, "is at 8888888"),
                                              ({"merged": True}, "is closed")])  # fmt: skip
def test_a_stopped_head_that_moved_on_is_not_retried(watcher, moved, said):
    """FB-12: after the merge, or a newer push, R reviews nothing old again."""
    w, host, shown, _ = watcher
    w.command = _speaks("STOPPED: no answer.")
    w.once()
    base = host.pull_request

    host.pull_request = lambda repo, number: replace(base(repo, number), **moved)
    w.retry()
    assert w.reviews == 1 and w.stopped == {} and shown[-1].endswith(f"the pull request {said}")


def test_a_long_review_says_it_is_alive_and_a_stuck_one_stops(watcher):
    w, host, shown, notes = watcher
    w.progress, w.timeout = 1, 3
    w.command = lambda prompt: [sys.executable, "-c", "import time; time.sleep(30)"]
    w.once()
    progress = [line for line in shown if "still reviewing" in line]
    assert [line.split(": ", 1)[1] for line in progress] == [
        "still reviewing (1 s)",
        "still reviewing (2 s)",
    ]
    assert "The session ran longer than 0 minutes." in shown[-1]
    assert notes == ["Review stopped: #7"]


def test_a_stop_signal_starts_no_new_review(watcher):
    """D120: once the end-of-day script sent its signal, no session starts."""
    w, host, shown, notes = watcher
    started = []
    w.command = lambda prompt: started.append(prompt) or [sys.executable, "-c", "pass"]
    w.stopping.set()
    w.once()
    assert started == [] and w.reviews == 0


def test_a_stop_signal_gives_a_running_review_a_last_while_then_ends_it(watcher):
    w, host, shown, notes = watcher
    w.progress, w.timeout, w.look, w.stop_grace = 100, 100, 1, 1
    w.command = lambda prompt: [sys.executable, "-c", "import time; time.sleep(30)"]
    timer = threading.Timer(0.5, w.stopping.set)
    timer.start()
    began = time.monotonic()
    w.once()
    timer.join()
    assert time.monotonic() - began < 10
    assert any("stop signal: this session may take 1 s more" in line for line in shown)
    assert list(w.stopped) == [(7, "7" * 40)]


def test_a_usage_limit_is_tried_again_on_its_own(watcher):
    """FB-47: the limit resets; the head is reviewed then, without the person."""
    w, host, shown, notes = watcher
    now = [0.0]
    w.clock = lambda: now[0]
    w.command = _speaks("You've hit your session limit · resets 1:50pm (Europe/Berlin)")
    w.once()
    said = " ".join(line.strip("# ") for line in shown[-1].splitlines())
    assert "usage limit was reached" in said and "tries this head again" in said
    now[0] = 9 * 60
    w.once()
    assert w.reviews == 1  # not before 10 minutes
    now[0] = 10 * 60
    w.once()
    assert w.reviews == 2
    assert shown[-1].endswith("usage limit still reached; trying again in 10 min")
    assert notes == ["Review stopped: #7"]  # one banner, then one line per try

    def review(prompt):
        host.posted.append(Review(AGENT, "APPROVED", "7" * 40))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    now[0] = 20 * 60
    w.once()
    assert "approved" in shown[-1] and w.stopped == {} and w.limited == {}


class _Signs:
    """A host whose pull request #9 moves through the crossing signs."""

    def __init__(self):
        self.sign = None
        self.head = "9" * 40

    def open_pull_requests(self, repo):
        return [9]

    def merge_sign(self, repo, sha):
        return self.sign

    def pull_request(self, repo, number):
        from tools.read_host_tool import PullRequest

        return PullRequest(9, "dev-alice", self.head)


def test_every_change_of_state_is_one_line_naming_who_acts(watcher):
    w, _, shown, _ = watcher
    host = w.host = _Signs()
    now = [0.0]
    w.clock = lambda: now[0]
    states = []
    for sign in [
        None,
        "Wait: gates running",
        "Wait: gates running",
        "Wait: gates red: verify_test_first_gate",
        "Wait: a review by lead-bob (the feature's results are ready for your approval): approve",
        "Ready to merge",
    ]:
        host.sign = sign
        w.once()
    states = [line.split(": ", 1)[1] for line in shown]
    assert states == [
        "waits for CI (gates running)",
        "gates red (verify_test_first_gate): the author fixes them, no review yet",
        f"waits for a review by lead-bob: https://github.com/{HOST_REPO}/pull/9/files",
        "ready to merge; the agent merges",
    ]


def test_the_page_where_the_person_acts_opens_once_per_head(watcher):
    """FB-68: the person never copies a link."""
    w, _, shown, _ = watcher
    host = w.host = _Signs()
    opened = []
    w.opener = lambda address: opened.append(address) or f"{address} (opened in the browser)"
    host.sign = "Wait: a review by lead-bob (it records your checkpoint decision): approve"
    w.once()
    w.once()
    assert opened == [f"https://github.com/{HOST_REPO}/pull/9/files"]
    assert shown[-1].endswith("/pull/9/files (opened in the browser)")


def test_the_person_is_sent_to_cis_comment_when_there_is_one(watcher):
    """FB-43: the line pointed to "the link in the pull request", which did not exist."""
    from tools.post_checkpoint_review_tool import MARK
    from tools.read_host_tool import Note, PullRequest

    w, *_ = watcher
    ours = Note(4242, "github-actions[bot]", f"{MARK}\n…", "2026-10-25T09:00:00Z", bot=True)
    pull = PullRequest(9, "dev-alice", "9" * 40, notes=(ours,))
    assert w.state(9, pull.head, "Wait: a review by lead-bob: approve again", True, pull) == (
        f"waits for a review by lead-bob: https://github.com/{HOST_REPO}/pull/9#issuecomment-4242"
    )


def test_a_head_without_a_sign_for_10_minutes_is_a_warning(watcher):
    w, _, shown, _ = watcher
    w.host = _Signs()
    now = [0.0]
    w.clock = lambda: now[0]
    w.once()
    assert shown == []
    now[0] = 600
    w.once()
    w.once()
    assert [line.split(": ", 1)[1] for line in shown] == [
        "no crossing sign after 10 min: check that CI runs"
    ]


def test_a_reviewer_that_changes_the_work_pauses_every_review(changed):
    w, shown, head = changed
    notes = []
    w.notify = lambda title, text: notes.append(title)
    edit = "open('NOTES.md', 'w').write('changed by the reviewer')"
    w.command = lambda prompt: [sys.executable, "-c", edit]
    w.once()
    assert "REVIEWER CHANGED THE WORK: pull request #7" in shown[-1]
    said = " ".join(line.strip("# ") for line in shown[-1].splitlines())
    assert "NOTES.md changed" in said and "Verify your LLM settings" in said
    copy = w.config.root / f".qf/reviews/7-{head[:7]}"
    assert "copy is kept" in said and (copy / "NOTES.md").read_text() == "changed by the reviewer"
    assert notes == ["Reviewer changed the work: #7"] and w.paused
    w.once()
    assert w.reviews == 1  # paused: no review until R

    def review(prompt):
        w.host.posted.append(Review(AGENT, "APPROVED", head))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    w.retry()  # on a fresh copy
    assert not w.paused and "approved" in shown[-1]
    assert not copy.exists()  # removed after the review


def test_the_approval_of_a_reviewer_that_changed_the_work_is_withdrawn(changed):
    """FB-8: the session approved, then its copy was found changed; its approval
    must not stay the one qf/merge counts."""
    w, shown, head = changed
    posted = []
    w.post = lambda number, at, body, event: posted.append((number, at, event, body))
    edit = "open('NOTES.md', 'w').write('changed by a hook')"

    def review(prompt):
        w.host.posted.append(Review(AGENT, "APPROVED", head))
        return [sys.executable, "-c", edit]

    w.command = review
    w.once()
    ((number, at, event, body),) = posted
    assert (number, at, event) == (7, head, "REQUEST_CHANGES")
    assert body.startswith("Withdrawn: this review's copy of the head changed")
    assert "Its approval is withdrawn" in " ".join(shown[-1].split())


def test_the_authors_work_during_a_review_is_not_the_reviewers(changed):
    """FB-46: the author and the framework go on working in the product folder."""
    w, shown, head = changed
    author = f"open({str(w.config.root / 'NOTES.md')!r}, 'w').write('the author goes on')"

    def review(prompt):
        assert "make no copy of your own" in prompt
        w.host.posted.append(Review(AGENT, "APPROVED", head))
        return [sys.executable, "-c", author]

    w.command = review
    w.once()
    assert not w.paused and "approved" in shown[-1]
    assert (w.config.root / "NOTES.md").read_text() == "the author goes on"


def test_the_reviewers_own_folder_is_not_the_work(changed):
    w, shown, head = changed
    record = "import os; os.makedirs('.qf/reviews', exist_ok=True); "
    record += "open('.qf/reviews/review.yaml', 'w').write('person: none')"
    w.command = lambda prompt: [sys.executable, "-c", record]
    w.once()
    assert not w.paused and "REVIEW STOPPED" in shown[-1]
    assert (w.config.root / ".qf/reviews/review.yaml").read_text() == "person: none"


def test_a_head_that_cannot_be_fetched_stops_the_review(tmp_path):
    root = build_product(tmp_path / "product")  # no origin
    shown = []
    w = Watcher(read_product_config(root), _Host(tmp_path), HOST_REPO, out=shown.append)
    w.command = lambda prompt: pytest.fail("the review must not start")
    w.once()
    said = " ".join(line.strip("# ") for line in shown[-1].splitlines())
    assert "REVIEW STOPPED" in said and "could not be fetched" in said


DESCRIBER = """
import os, sys
seen = sorted(os.path.join(d, f) for d, _, fs in os.walk('.') for f in fs)
assert seen == ['./st/software/test_sign_in_form.py'], seen
print('```yaml')
print('- file: st/software/test_sign_in_form.py')
print('  test: test_the_form_takes_the_sign_in')
print('  prepares: the value 1')
print('  does: runs the unit')
print('  checks: the answer is 2')
print('  not: nothing obvious')
print('```')
"""


EXPECTER = """
import os, yaml
seen = sorted(os.path.join(d, f) for d, _, fs in os.walk('.') for f in fs)
assert seen == ['./criteria.yaml', './docs/glossary.md'], seen
assert 'QF_HOST_TOKEN' not in os.environ and 'GH_TOKEN' not in os.environ
for req in yaml.safe_load(open('criteria.yaml')):
    for c in req['criteria']:
        print(f"- requirement: {req['requirement']}")
        print(f"  criterion: {c['criterion']}")
        print("  case: the sign-in is taken")
"""

HALF = EXPECTER.replace("for c in req['criteria']:", "for c in req['criteria'][:1]:")


def _sessions(expecter=EXPECTER):
    """The describe sessions: the tests described, the expected cases listed."""
    return lambda prompt: [
        sys.executable,
        "-c",
        DESCRIBER if prompt.startswith("Describe the tests") else expecter,
    ]


def _on_origin(tmp_path, change, files):
    """A Python product whose pull request #7, the change of these files, is on
    its origin."""
    import subprocess

    from product_builder import build_python_product, commit_all, git_head

    origin = tmp_path / "origin.git"
    subprocess.run(["git", "init", "-q", "--bare", str(origin)], check=True)
    root = build_python_product(tmp_path / "product")
    subprocess.run(["git", "-C", str(root), "remote", "add", "origin", str(origin)], check=True)
    change(root)
    commit_all(root, "the change of pull request #7")
    head = git_head(root)
    subprocess.run(["git", "-C", str(root), "push", "-q", "origin", "HEAD:refs/pull/7/head"])
    subprocess.run(["git", "-C", str(root), "checkout", "-q", "main"], check=True)

    class Host:
        posted = []

        def open_pull_requests(self, repo):
            return [7]

        def merge_sign(self, repo, sha):
            return WAITING

        def pull_request(self, repo, number):
            from tools.read_host_tool import PullRequest

            return PullRequest(7, "dev-alice", head, tuple(files), tuple(self.posted))

    shown = []
    w = Watcher(read_product_config(root), Host(), HOST_REPO, out=shown.append)
    return w, shown, head


@pytest.fixture
def pulled(tmp_path):
    """Pull request #7 adds the software-level tests: it brings the results."""
    from product_builder import SOFTWARE_TEST, write_software_plan, write_software_test

    def change(root):
        write_software_plan(root)
        write_software_test(root)

    return _on_origin(tmp_path, change, [SOFTWARE_TEST])


@pytest.fixture
def changed(tmp_path):
    """Pull request #7 adds a note."""

    def change(root):
        (root / "NOTES.md").write_text("a note")

    return _on_origin(tmp_path, change, ["NOTES.md"])


@pytest.fixture
def redesigned(tmp_path):
    """Pull request #7 changes the detailed design of auth-service."""

    def change(root):
        design = root / "docs/design/auth-service.md"
        design.write_text("- **D1 — failures are counted per account.**\n\n" + design.read_text())

    return _on_origin(tmp_path, change, ["docs/design/auth-service.md"])


STORYTELLER = """
import os
seen = sorted(os.path.join(d, f) for d, _, fs in os.walk('.') for f in fs)
assert seen == ['./docs/design/auth-service.md', './docs/design/auth-service.sequence.json'], seen
assert 'QF_HOST_TOKEN' not in os.environ and 'GH_TOKEN' not in os.environ
print('- design: auth-service')
print('  story: A wrong password')
print('  steps:')
print('    - text: The credentials are checked; failures are counted per account.')
print('      source: [unit:check-credentials, decision:D1]')
print('    - text: The design does not say what happens after five failures.')
print('      source: [unit:count-failures]')
print('      gap: true')
"""


def test_the_watcher_tells_the_design_as_stories_in_a_folder_of_designs_only(
    redesigned, monkeypatch
):
    w, shown, head = redesigned
    monkeypatch.setenv("QF_HOST_TOKEN", "reviewer-token")
    prompts = []
    w.describe = lambda prompt: [sys.executable, "-c", STORYTELLER]

    def review(prompt):
        prompts.append(prompt)
        w.host.posted.append(Review(AGENT, "APPROVED", head))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    w.once()
    told = f".qf/reviews/7-{head[:7]}.stories.yaml"
    assert told in prompts[0] and "never write or change a story" in prompts[0]
    assert "gap: true" in (w.config.root / told).read_text()
    assert "approved" in shown[-1]


def test_each_describe_session_runs_its_own_command_with_the_keys_not_the_token(
    redesigned, monkeypatch
):
    """The person's .env reaches a describe session, its token never does."""
    w, shown, head = redesigned
    monkeypatch.setenv("QF_HOST_TOKEN", "reviewer-token")
    w.settings = {"OPENAI_API_KEY": "sk-test"}
    keyed = STORYTELLER.replace(
        "print('- design: auth-service')",
        "assert os.environ['OPENAI_API_KEY'] == 'sk-test'\nprint('- design: auth-service')",
    )
    w.describe = {
        "describe_tests": lambda prompt: pytest.fail("no test to describe"),
        "describe_design": lambda prompt: [sys.executable, "-c", keyed],
        "expect_cases": lambda prompt: pytest.fail("no result to expect"),
    }

    def review(prompt):
        w.host.posted.append(Review(AGENT, "APPROVED", head))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    w.once()
    assert "approved" in shown[-1]


def test_a_story_with_an_invented_source_stops_the_review(redesigned):
    w, shown, head = redesigned
    invented = STORYTELLER.replace("decision:D1", "unit:send-email")
    w.describe = lambda prompt: [sys.executable, "-c", invented]
    w.command = lambda prompt: pytest.fail("the review must not start")
    w.once()
    said = " ".join(line.strip("# ") for line in shown[-1].splitlines())
    assert "The designs could not be told as stories" in said and "unit:send-email" in said


def test_the_watcher_describes_the_tests_in_a_folder_of_tests_only(pulled):
    w, shown, head = pulled
    prompts = []
    w.describe = _sessions()

    described = f".qf/reviews/7-{head[:7]}.tests.yaml"

    def review(prompt):
        prompts.append(prompt)
        copy = w.config.root / f".qf/reviews/7-{head[:7]}"
        assert (copy / described).is_file()  # FB-84: inside the copy, where its rights reach
        w.host.posted.append(Review(AGENT, "APPROVED", head))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    w.once()
    assert described in prompts[0] and "never describe a test yourself" in prompts[0]
    assert str(w.config.root / described) not in prompts[0]  # named inside the copy
    assert "test: test_the_form_takes_the_sign_in" in (w.config.root / described).read_text()
    assert not (w.config.root / ".qf/reviews/7-head").exists()  # cleaned up
    assert "approved" in shown[-1]


def test_the_watcher_lists_the_expected_cases_from_the_criteria_alone(pulled):
    w, shown, head = pulled
    prompts = []
    w.describe = _sessions()

    def review(prompt):
        prompts.append(prompt)
        w.host.posted.append(Review(AGENT, "APPROVED", head))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    w.once()
    listed = f".qf/reviews/7-{head[:7]}.cases.yaml"
    assert listed in prompts[0] and "never add, drop or change a case" in prompts[0]
    cases = (w.config.root / f".qf/reviews/7-{head[:7]}.expected.yaml").read_text()
    assert [line for line in cases.splitlines() if "requirement" in line] == [
        f"- requirement: {uid}" for uid in ("REQ-0049", "REQ-0050", "REQ-0053") for _ in (1, 2)
    ]
    numbered = (w.config.root / listed).read_text()
    assert [line for line in numbered.splitlines() if line.startswith("- id:")] == [
        f"- id: E{i}" for i in range(1, 7)
    ]
    assert "approved" in shown[-1]


@pytest.mark.parametrize(
    ("answer", "why"),
    [
        ("print('- requirement: REQ-0049')", "breaks review.v1"),
        (
            "print('- {requirement: REQ-0049, criterion: 1, case: c}')",
            "it lists no case of REQ-0050, REQ-0053",
        ),
        (
            "print('- {requirement: REQ-0049, criterion: 9, case: c}')",
            "a criterion that does not exist: REQ-0049 criterion 9",
        ),
    ],
)
def test_expected_cases_that_fail_stop_the_review_before_it_starts(pulled, answer, why):
    w, shown, head = pulled
    w.describe = _sessions(answer)
    w.command = lambda prompt: pytest.fail("the review must not start")
    w.once()
    said = " ".join(line.strip("# ") for line in shown[-1].splitlines())
    assert "The expected cases could not be listed" in said and why in said


def test_descriptions_that_fail_stop_the_review_before_it_starts(pulled):
    w, shown, head = pulled
    w.describe = lambda prompt: [sys.executable, "-c", "print('I looked at the requirements.')"]
    w.command = lambda prompt: pytest.fail("the review must not start")
    w.once()
    said = " ".join(line.strip("# ") for line in shown[-1].splitlines())
    assert "REVIEW STOPPED" in said and "The tests could not be described" in said


def test_the_watcher_starts_as_quickstart_says(tmp_path, monkeypatch, capsys):
    """main() as far as its first look, on a recorded host (FB-42: a field added to
    Watcher once shifted main()'s arguments, and the watcher crashed at start)."""
    from product_builder import add_origin

    from tools import watch_reviews_tool

    root = build_product(tmp_path / "product")
    add_origin(root)
    monkeypatch.setenv("QF_HOST_TOKEN", "reviewer-token")
    monkeypatch.setenv("QF_HOST_FILE", str(write_host(tmp_path / "host.json")))
    home = tmp_path / "home"
    (home / ".aspice_agent_secrets").mkdir(parents=True)
    (home / ".aspice_agent_secrets/.env").write_text(
        "QF_COMMAND_TO_START_REVIEW_SESSIONS=agent {prompt}\n"
    )
    monkeypatch.setenv("HOME", str(home))
    built = []
    real = watch_reviews_tool.Watcher

    def spy(*args, **kwargs):
        built.append(real(*args, **kwargs))
        return built[-1]

    monkeypatch.setattr(watch_reviews_tool, "Watcher", spy)
    assert watch_reviews_tool.main(["--root", str(root), "--once"]) == 0
    out = capsys.readouterr().out
    assert f"Watching {HOST_REPO}" in out and "Today: 0 review session(s)" in out
    (w,) = built
    assert w.out is print and callable(w.command) and all(map(callable, w.describe.values()))
    assert callable(w.notify) and isinstance(w.colour, bool)


def _main_once(tmp_path, monkeypatch, versions, paused=False):
    """main() with --once, the framework's version read as `versions` gives it."""
    from product_builder import add_origin

    from tools import watch_reviews_tool

    root = build_product(tmp_path / "product")
    add_origin(root)
    monkeypatch.setenv("QF_HOST_TOKEN", "reviewer-token")
    monkeypatch.setenv("QF_HOST_FILE", str(write_host(tmp_path / "host.json")))
    home = tmp_path / "home"
    (home / ".aspice_agent_secrets").mkdir(parents=True)
    (home / ".aspice_agent_secrets/.env").write_text(
        "QF_COMMAND_TO_START_REVIEW_SESSIONS=agent {prompt}\n"
    )
    monkeypatch.setenv("HOME", str(home))
    read = iter(versions)
    monkeypatch.setattr(watch_reviews_tool, "framework_version", lambda: next(read))
    restarts = []
    monkeypatch.setattr(watch_reviews_tool, "restart", lambda: restarts.append(1))
    real = watch_reviews_tool.Watcher

    def spy(*args, **kwargs):
        w = real(*args, **kwargs)
        w.paused = paused
        return w

    monkeypatch.setattr(watch_reviews_tool, "Watcher", spy)
    assert watch_reviews_tool.main(["--root", str(root), "--once"]) == 0
    return restarts


def test_the_watcher_restarts_itself_when_the_framework_moves_to_a_newer_version(
    tmp_path, monkeypatch, capsys
):
    """FB-86: a bump reaches the reviews without the person."""
    assert _main_once(tmp_path, monkeypatch, [(5, 0, 12), (5, 0, 13)]) == [1]
    assert "The framework moved to 5.0.13: restarting from it" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("versions", "paused"),
    [
        ([(5, 0, 12), (5, 0, 12)], False),  # nothing moved
        ([(5, 0, 12), (5, 0, 11)], False),  # a branch pinned before: never back
        ([(5, 0, 12), (5, 0, 13)], True),  # paused: only the person releases it
    ],
)
def test_the_watcher_does_not_restart_otherwise(tmp_path, monkeypatch, versions, paused):
    assert _main_once(tmp_path, monkeypatch, versions, paused) == []


def test_the_framework_version_is_read_from_its_pyproject(tmp_path):
    from tools.watch_reviews_tool import framework_version

    (tmp_path / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "5.0.13"\n')
    assert framework_version(tmp_path) == (5, 0, 13)
    assert framework_version(tmp_path / "nowhere") is None
    assert framework_version() is not None  # this framework's own


def test_a_describe_session_at_the_usage_limit_is_tried_again_on_its_own(pulled):
    """FB-87: the describe sessions wait for the reset as the review does."""
    w, shown, head = pulled
    now = [0.0]
    w.clock = lambda: now[0]
    w.describe = _speaks("You've hit your session limit · resets 11:50am (Europe/Berlin)")
    w.command = lambda prompt: pytest.fail("the review must not start")
    w.once()
    said = " ".join(line.strip("# ") for line in shown[-1].splitlines())
    assert "usage limit was reached" in said and "tries this head again" in said
    assert (7, head) in w.limited
    w.describe = _sessions()

    def review(prompt):
        w.host.posted.append(Review(AGENT, "APPROVED", head))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    now[0] = 10 * 60
    w.once()
    assert "approved" in shown[-1] and w.stopped == {} and w.limited == {}


def _reviewed_again(w, head):
    """The same head reviewed once more, as after a fix that touches no test."""
    w.done.clear()
    w.host.posted.clear()

    def review(prompt):
        w.host.posted.append(Review(AGENT, "APPROVED", head))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    w.once()


def test_a_test_file_described_before_is_not_described_again(pulled):
    """FB-88: a round describes only the test files whose content changed."""
    w, shown, head = pulled
    w.describe = _sessions()
    _reviewed_again(w, head)
    expecter = _sessions()
    w.describe = lambda prompt: (
        pytest.fail("described again") if prompt.startswith("Describe the tests") else None
    ) or expecter(prompt)
    _reviewed_again(w, head)
    described = (w.config.root / f".qf/reviews/7-{head[:7]}.tests.yaml").read_text()
    assert "test: test_the_form_takes_the_sign_in" in described
    assert "approved" in shown[-1]


def test_a_design_told_before_is_not_told_again(redesigned):
    w, shown, head = redesigned
    w.describe = lambda prompt: [sys.executable, "-c", STORYTELLER]
    _reviewed_again(w, head)
    w.describe = lambda prompt: pytest.fail("told again")
    _reviewed_again(w, head)
    assert "gap: true" in (w.config.root / f".qf/reviews/7-{head[:7]}.stories.yaml").read_text()
    assert "approved" in shown[-1]


def test_a_description_is_kept_by_content_and_instructions(tmp_path):
    from tools.watch_reviews_tool import _key

    (tmp_path / "t.py").write_text("assert 1")
    first = _key("rules", tmp_path, ["t.py"])
    assert _key("rules", tmp_path, ["t.py"]) == first
    assert _key("new rules", tmp_path, ["t.py"]) != first
    (tmp_path / "t.py").write_text("assert 2")
    assert _key("rules", tmp_path, ["t.py"]) != first
    criterion = {"requirement": "REQ-0049", "criteria": [{"criterion": 1, "text": "a"}]}
    kept = _key("rules", tmp_path, ["t.py"], criterion)
    assert kept != _key("rules", tmp_path, ["t.py"])
    changed = {**criterion, "criteria": [{"criterion": 1, "text": "b"}]}
    assert _key("rules", tmp_path, ["t.py"], changed) != kept


def test_expected_cases_told_before_are_not_told_again(pulled):
    """FB-89: the same criteria and glossary give the same cases in every round."""
    w, shown, head = pulled
    w.describe = _sessions()
    _reviewed_again(w, head)
    listed = w.config.root / f".qf/reviews/7-{head[:7]}.expected.yaml"
    before = listed.read_text()
    w.describe = lambda prompt: pytest.fail(f"described again: {prompt[:40]}")
    _reviewed_again(w, head)
    assert listed.read_text() == before
    assert "approved" in shown[-1]


def _next_head(w, head, change, files):
    """The author pushes a new head on top of `head`; the pull request changes `files`."""
    import subprocess

    from product_builder import commit_all, git_head

    from tools.read_host_tool import PullRequest

    root = w.config.root
    subprocess.run(["git", "-C", str(root), "checkout", "-q", "--detach", head], check=True)
    change(root)
    commit_all(root, "the next head of pull request #7")
    new = git_head(root)
    push = ["git", "-C", str(root), "push", "-q", "-f", "origin", "HEAD:refs/pull/7/head"]
    subprocess.run(push, check=True)
    subprocess.run(["git", "-C", str(root), "checkout", "-q", "main"], check=True)
    posted = w.host.posted
    w.host.pull_request = lambda repo, number: PullRequest(
        7, "dev-alice", new, tuple(files), tuple(posted)
    )
    return new


def _feedback(root):
    (root / "FRAMEWORK_FEEDBACK.md").write_text("FB-91 — a new entry\n")


def test_a_later_round_is_told_what_changed_since_the_last_review(changed):
    """FB-90: a round reviews from the last one, not the whole pull request again."""
    w, shown, head = changed
    w.host.posted.append(Review(AGENT, "CHANGES_REQUESTED", head))

    def fix(root):
        (root / "NOTES.md").write_text("a note, fixed")
        (root / "OTHER.md").write_text("another note")

    new = _next_head(w, head, fix, ["NOTES.md", "OTHER.md"])
    prompts = []

    def review(prompt):
        prompts.append(prompt)
        w.host.posted.append(Review(AGENT, "APPROVED", new))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    w.once()
    assert (
        f"You reviewed this pull request before, at {head[:7]} (changes_requested); since then "
        "2 file(s) changed: NOTES.md, OTHER.md. This is a later round" in prompts[0]
    )
    assert "approved" in shown[-1]
    assert "The pull request changes 2 file(s): NOTES.md, OTHER.md; read each" in prompts[0]


def test_an_approval_carries_over_when_nothing_the_review_read_changed(changed):
    """FB-89: a merge of main that moves only the feedback log keeps the approval."""
    w, shown, head = changed
    w.host.posted.append(Review(AGENT, "APPROVED", head, body="- [x] correctness"))
    new = _next_head(w, head, _feedback, ["NOTES.md"])
    posted = []
    w.post = lambda number, at, body: posted.append((number, at, body))
    w.command = lambda prompt: pytest.fail("nothing the review read changed")
    w.once()
    ((number, at, body),) = posted
    assert (number, at) == (7, new)
    assert body.startswith(f"Carried over from {head[:7]}: since then only FRAMEWORK_FEEDBACK.md")
    assert body.endswith("- [x] correctness")
    assert shown[-1].endswith(f"approval of {head[:7]} carried over")


@pytest.mark.parametrize(
    ("change", "files", "decision"),
    [
        (lambda root: (root / "NOTES.md").write_text("changed"), ["NOTES.md"], "APPROVED"),
        (_feedback, ["NOTES.md"], "CHANGES_REQUESTED"),  # nothing approved to carry
    ],
)
def test_an_approval_is_not_carried_over_otherwise(changed, change, files, decision):
    w, shown, head = changed
    w.host.posted.append(Review(AGENT, decision, head))
    new = _next_head(w, head, change, files)
    w.post = lambda *args: pytest.fail("carried over")
    reviewed = []

    def review(prompt):
        reviewed.append(prompt)
        w.host.posted.append(Review(AGENT, "APPROVED", new))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    w.once()
    assert len(reviewed) == 1 and "This is a later round" in reviewed[0]


def test_the_feedback_log_carries_over_also_when_the_pull_request_changes_it(changed):
    """D1 A: the framework's feedback log is never what the review read."""
    w, shown, head = changed
    w.host.posted.append(Review(AGENT, "APPROVED", head, body="- [x] correctness"))
    _next_head(w, head, _feedback, ["NOTES.md", "FRAMEWORK_FEEDBACK.md"])
    posted = []
    w.post = lambda number, at, body: posted.append(body)
    w.command = lambda prompt: pytest.fail("only the feedback log changed")
    w.once()
    assert len(posted) == 1 and shown[-1].endswith("carried over")


def _main_moves(root):
    """main gets a file of its own, reviewed there."""
    import subprocess

    from product_builder import commit_all

    subprocess.run(["git", "-C", str(root), "checkout", "-q", "main"], check=True)
    (root / "MAIN.md").write_text("merged from main\n")
    commit_all(root, "a change reviewed on main")


def test_files_now_as_on_the_default_branch_carry_over(changed):
    """D1 A: a merge of main brings files reviewed there; the approval stays."""
    w, shown, head = changed
    _main_moves(w.config.root)
    w.main_ref = lambda: "main"
    w.host.posted.append(Review(AGENT, "APPROVED", head, body="- [x] correctness"))

    def merge(root):
        (root / "MAIN.md").write_text("merged from main\n")
        _feedback(root)

    _next_head(w, head, merge, ["NOTES.md"])
    posted = []
    w.post = lambda number, at, body: posted.append(body)
    w.command = lambda prompt: pytest.fail("only main's files changed")
    w.once()
    assert len(posted) == 1
    assert "FRAMEWORK_FEEDBACK.md, MAIN.md" in posted[0]


def test_a_blocked_carry_over_names_the_files_in_the_line_and_the_log(changed):
    """D4 A: an approval that cannot carry over says why, where it is kept."""
    w, shown, head = changed
    _main_moves(w.config.root)
    w.main_ref = lambda: "main"
    w.host.posted.append(Review(AGENT, "APPROVED", head))

    def edit(root):
        (root / "MAIN.md").write_text("not as on main\n")
        (root / "NOTES.md").write_text("changed")

    new = _next_head(w, head, edit, ["NOTES.md", "MAIN.md"])
    w.post = lambda *args: pytest.fail("carried over")

    def review(prompt):
        w.host.posted.append(Review(AGENT, "APPROVED", new))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    w.once()
    why = f"Full review although {head[:7]} was approved: changed since, not carried over: "
    assert any(why + "MAIN.md, NOTES.md." in line for line in shown)
    log = w.config.root / f".qf/reviews/7-{new[:7]}.log"
    assert log.read_text().splitlines()[0] == why + "MAIN.md, NOTES.md."


def test_a_review_adds_its_cost_to_the_ledger_under_its_pull_request(watcher, tmp_path):
    w, host, shown, _ = watcher
    w.settings = {"QF_COSTS_DIR": str(tmp_path / "costs")}
    result = {"type": "result", "result": "approved", "total_cost_usd": 1.1, "modelUsage": {}}

    def review(prompt):
        host.posted.append(Review(AGENT, "APPROVED", "7" * 40))
        return [sys.executable, "-c", f"import json; print(json.dumps({result!r}))"]

    w.command = review
    w.once()
    (row,) = ledger_rows(tmp_path / "costs")
    assert (row["pr"], row["branch"], row["kind"], row["stage"], row["cost_usd"]) == (
        7,
        None,
        "reviewer",
        "quality_assurance",
        1.1,
    )
    assert (w.config.root / ".qf/reviews/7-7777777.log").read_text() == "approved"


def test_an_answer_that_leaves_a_criterion_out_is_asked_again(pulled):
    """D5 A: the watcher's checklist names every criterion; a refused answer is asked
    once more, told why, and kept after that with what it still leaves out logged."""
    w, shown, head = pulled
    prompts = []

    def sessions(prompt):
        prompts.append(prompt)
        if prompt.startswith("Describe the tests"):
            return [sys.executable, "-c", DESCRIBER]
        return [sys.executable, "-c", HALF]

    w.describe = sessions
    _reviewed_again(w, head)
    expected = [p for p in prompts if p.startswith("List the cases")]
    assert len(expected) == 2
    assert "## Your checklist" in expected[0] and "criterion 2" in expected[0]
    assert "Your first answer was refused: it leaves out" in expected[1]
    log = w.config.root / f".qf/reviews/7-{head[:7]}.expected.log"
    assert "Left out after asking twice:" in log.read_text()
    assert "approved" in shown[-1]


def test_the_tests_checklist_names_every_test_of_the_files(pulled):
    """D5 A: the watcher lists the tests itself, so none is left out unseen."""
    w, shown, head = pulled
    prompts = []

    def sessions(prompt):
        prompts.append(prompt)
        return _sessions()(prompt)

    w.describe = sessions
    _reviewed_again(w, head)
    described = next(p for p in prompts if p.startswith("Describe the tests"))
    assert "Describe exactly these 1 tests" in described
    assert "- st/software/test_sign_in_form.py :: test_the_form_takes_the_sign_in" in described


def test_the_watcher_checks_the_preconditions_once_for_the_reviewer(watcher, monkeypatch):
    """E2: the account and read_config are checked by the watcher, and the session
    is told to skip them."""
    import agent.read_config_tool

    w, host, shown, _ = watcher
    monkeypatch.setattr(agent.read_config_tool, "read_config", lambda root: (object(), []))
    w.login = lambda: AGENT
    prompts = []

    def review(prompt):
        prompts.append(prompt)
        host.posted.append(Review(AGENT, "APPROVED", "7" * 40))
        return [sys.executable, "-c", "print('approved')"]

    w.command = review
    w.once()
    assert f"The watcher checked the preconditions for you: gh acts as {AGENT}" in prompts[0]
    assert "Skip the runbook's Preconditions" in prompts[0]


@pytest.mark.parametrize(
    ("account", "said"),
    [("dev-alice", "The token acts as dev-alice"), (AGENT, "configuration is not valid")],
)
def test_a_failed_precondition_stops_before_the_session(watcher, account, said):
    w, host, shown, _ = watcher
    w.login = lambda: account
    w.command = lambda prompt: pytest.fail("the review must not start")
    w.once()
    text = " ".join(" ".join(line.strip("# ") for line in s.splitlines()) for s in shown)
    assert "REVIEW STOPPED" in text and said in text


def test_cases_keep_the_test_the_last_approval_found(pulled):
    """P2 B: an expected case whose test file is unchanged since the approval keeps
    its test; the reviewer gives only the rest."""
    import yaml

    from product_builder import SOFTWARE_TEST

    from tools.post_review_tool import render

    w, shown, head = pulled
    w.describe = _sessions()
    _reviewed_again(w, head)
    listed = w.config.root / f".qf/reviews/7-{head[:7]}.expected.yaml"
    cases = yaml.safe_load(listed.read_text())
    found = f"{SOFTWARE_TEST}::test_the_form_takes_the_sign_in"
    record = {
        "person": "none",
        "findings": [],
        "expected": [{**c, "test": found} for c in cases[:1]]
        + [{**c, "test": "missing"} for c in cases[1:]],
    }
    w.host.posted[:] = [Review(AGENT, "APPROVED", head, body=render(set(), "", (), record))]

    def note(root):
        (root / "NOTES.md").write_text("a note\n")

    new = _next_head(w, head, note, [SOFTWARE_TEST, "NOTES.md"])
    w.main_ref = None
    prompts = []

    def review(prompt):
        prompts.append(prompt)
        w.host.posted.append(Review(AGENT, "APPROVED", new))
        return [sys.executable, "-c", "print('reviewed')"]

    w.command = review
    w.once()
    numbered = yaml.safe_load(
        (w.config.root / f".qf/reviews/7-{new[:7]}.cases.yaml").read_text()
    )
    assert [c["id"] for c in numbered] == [f"E{i}" for i in range(1, len(cases) + 1)]
    assert numbered[0]["test"] == found
    assert all(c["test"] is None for c in numbered[1:])  # missing is asked again
    assert f"--described .qf/reviews/7-{new[:7]}" in prompts[0]
    assert "do not copy them into your record" in prompts[0]
