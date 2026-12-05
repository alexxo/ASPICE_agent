"""tools/run_approver_bot_session_tool.py — the approver_bot's chat, in the chosen mode."""

import subprocess

import pytest
import yaml
from product_builder import (
    AGENT,
    HOST_REPO,
    PERSON,
    add_origin,
    build_product,
    git_head,
    note,
    pull_request,
    review,
    write_host,
)
from test_verify_approver_bot_decisions_gate import ALL, BOT, DISPUTED, ROUTINE, with_bot

from tools.read_host_tool import FileHost
from tools.read_product_config_tool import ApproverBotConfig, read_product_config
from tools.run_approver_bot_session_tool import (
    COUNT,
    MARKER,
    MODE_ENV,
    RESTART_AFTER,
    RETRY,
    STOPPED,
    Refused,
    choose_mode,
    decide,
    next_items,
    request_retry,
    run,
)
from tools.start_session_tool import SessionError

READY = "Wait: a review by lead-bob (the reviewer agent and the author disagree): approve on GitHub"


@pytest.fixture
def product(tmp_path):
    root = build_product(tmp_path / "product")
    subprocess.run(["git", "-C", str(root), "branch", "-M", "main"], check=True)
    add_origin(root)
    return root


def _answers(*given):
    given = list(given)
    return lambda prompt: given.pop(0)


# ── the mode menu ──────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("criticality", "mode", "orchestrator", "warned"),
    [
        ("standard", "bot_decides_all", "claude {prompt}", True),
        ("standard", "bot_decides_all", "claude --model sonnet {prompt}", False),
        ("high", "bot_decides_all", "claude {prompt}", False),
        ("standard", "bot_decides_routine", "claude {prompt}", False),
    ],
)
def test_it_warns_when_it_takes_red_lines_on_the_orchestrators_model(
    criticality, mode, orchestrator, warned
):
    from tools.run_approver_bot_session_tool import same_model

    shown = []
    bot = ApproverBotConfig(criticality, tuple(ALL), "links_only", True)
    values = {"QF_COMMAND_TO_START_ORCHESTRATOR_SESSION": orchestrator}
    assert same_model(bot, mode, lambda p: ["claude", p], values, shown.append) is warned
    assert bool(shown) is warned


def test_without_a_configuration_the_approver_bot_does_not_run():
    shown = []
    assert choose_mode(ApproverBotConfig(), _answers(), shown.append) is None
    assert "there is no such file" in shown[0]


def test_the_menu_offers_only_the_allowed_modes():
    shown = []
    bot = ApproverBotConfig("standard", tuple(ROUTINE), "links_only", True)
    assert choose_mode(bot, _answers("x", "3"), shown.append) == "bot_decides_routine"
    assert [line.split(":")[0].strip() for line in shown[1:4]] == [
        "1 person_decides",
        "2 bot_proposes_person_decides",
        "3 bot_decides_routine",
    ]
    assert "bot_decides_all" not in "\n".join(shown)


# ── the launcher ───────────────────────────────────────────────────────────


class Chat:
    def __init__(self, ends_after=2):
        self.polls, self.ends_after, self.code, self.stopped = 0, ends_after, None, False

    def poll(self):
        self.polls += 1
        if self.code is None and self.polls >= self.ends_after:
            self.code = 0
        return self.code

    def terminate(self):
        self.stopped, self.code = True, -15

    def wait(self, timeout=None):
        return self.code

    def kill(self):
        self.code = -9


def _home(tmp_path, command="claude {prompt}"):
    home = tmp_path / "home"
    (home / ".aspice_agent_secrets" / "approver_bot_github_token").mkdir(parents=True)
    (home / ".aspice_agent_secrets" / "approver_bot_github_token" / "acme").write_text("tok\n")
    (home / ".aspice_agent_secrets" / ".env").write_text(
        f"QF_COMMAND_TO_START_APPROVER_BOT_SESSION={command}\n"
    )
    return home


def _launch(root, home, answers, chats, stopping=lambda: False):
    started, shown = [], []

    def start(argv, cwd, env):
        started.append((argv, env))
        return chats[len(started) - 1]

    code = run(
        root, env={}, ask=_answers(*answers), start=start, sleep=lambda s: None,
        out=shown.append, stopping=stopping, home=home, memory_ready=lambda c, b: None,
    )  # fmt: skip
    return code, started, shown


def test_the_chat_gets_the_chosen_mode_its_token_and_its_label(product, tmp_path):
    with_bot(product)
    code, started, _ = _launch(product, _home(tmp_path), ["2"], [Chat()])
    argv, env = started[0]
    assert code == 0
    framework = (product / ".framework").resolve().as_posix()
    assert argv == ["claude", f"Follow {framework}/agent/run_approver_bot_agent.md. "
                    f"<framework> is {framework}: write it in full in every command. "
                    "Your mode: bot_proposes_person_decides."]  # fmt: skip
    assert env[MODE_ENV] == "bot_proposes_person_decides"
    assert env["QF_HOST_TOKEN"] == env["GH_TOKEN"] == "tok"
    assert "qf.kind=approver_bot" in env["OTEL_RESOURCE_ATTRIBUTES"]


def test_choosing_person_decides_starts_no_chat(product, tmp_path):
    with_bot(product)
    code, started, shown = _launch(product, _home(tmp_path), ["1"], [])
    assert code == 0 and started == [] and shown[-1].startswith("person_decides")


def test_without_its_command_the_launcher_names_it(product, tmp_path):
    with_bot(product)
    home = _home(tmp_path)
    (home / ".aspice_agent_secrets" / ".env").write_text("")
    with pytest.raises(SessionError, match="QF_COMMAND_TO_START_APPROVER_BOT_SESSION"):
        _launch(product, home, ["2"], [])


def test_after_its_decisions_a_fresh_chat_starts(product, tmp_path):
    with_bot(product)
    first, second = Chat(ends_after=99), Chat()

    def stopping():  # the first chat asks for a fresh one after its decisions
        if first.polls == 1:
            (product / MARKER).parent.mkdir(parents=True, exist_ok=True)
            (product / MARKER).write_text("decisions: 10\n")
        return False

    code, started, shown = _launch(product, _home(tmp_path), ["2"], [first, second], stopping)
    assert code == 0 and len(started) == 2 and first.stopped
    assert "a fresh one starts" in shown[-2]


def test_a_stop_signal_ends_the_chat(product, tmp_path):
    with_bot(product)
    chat = Chat(ends_after=99)
    code, started, shown = _launch(
        product, _home(tmp_path), ["2"], [chat], stopping=lambda: chat.polls >= 1
    )
    assert code == 0 and chat.stopped and shown[-1].startswith("Stop signal")


# ── deciding ───────────────────────────────────────────────────────────────


def _decide(root, tmp_path, pull, verdict="approve", mode="bot_decides_routine"):
    host = FileHost(write_host(tmp_path / "host.json", pulls=[pull]))
    posted = []
    said = decide(
        read_product_config(root), host, HOST_REPO, pull["number"], verdict,
        "The requirement says 5.", [("docs/requirements/login.md", "linked: REQ-0047")],
        lambda *a: posted.append(a), mode=mode, model="claude",
    )  # fmt: skip
    return said, posted


def test_a_routine_question_is_approved_with_its_record(product, tmp_path):
    head = git_head(with_bot(product))
    pull = pull_request(1, head, reviews=[review(AGENT, head, record=DISPUTED)])
    said, posted = _decide(product, tmp_path, pull)
    ((repo, number, at, event, body),) = posted
    assert (repo, number, at, event) == (HOST_REPO, 1, head, "APPROVE")
    assert "```yaml approver_bot_decision\n" in body and "verdict: approve" in body
    assert body.startswith("> ┃ **APPROVER_BOT** approves in the person's place.")
    assert said.endswith("approved in the person's place.")
    kept = product / ".qf/approver_bot_memory/decisions" / f"1-{head[:7]}.yaml"
    kept = yaml.safe_load(kept.read_text())
    assert kept["posted"] == "APPROVE" and kept["pull_request"] == 1


def test_a_red_line_is_posted_as_the_persons_question(product, tmp_path):
    head = git_head(with_bot(product, modes=ALL))
    pull = pull_request(
        1, head, files=["quality_framework_config.yaml"], reviews=[review(AGENT, head)]
    )
    said, posted = _decide(product, tmp_path, pull, mode="bot_decides_all")
    event, body = posted[0][3], posted[0][4]
    assert event == "COMMENT" and "verdict: ask_person" in body
    assert "the person decides (it changes the product's settings" in said


def test_a_proposal_is_never_an_approval(product, tmp_path):
    head = git_head(with_bot(product))
    pull = pull_request(1, head, reviews=[review(AGENT, head, record=DISPUTED)])
    _, posted = _decide(product, tmp_path, pull, mode="bot_proposes_person_decides")
    assert posted[0][3] == "COMMENT" and "the person decides" in posted[0][4]


def test_a_mode_no_longer_allowed_is_refused(product, tmp_path):
    head = git_head(with_bot(product, modes=["person_decides", "bot_proposes_person_decides"]))
    pull = pull_request(1, head, reviews=[review(AGENT, head, record=DISPUTED)])
    with pytest.raises(Refused, match="no longer allows mode bot_decides_routine"):
        _decide(product, tmp_path, pull)


def test_its_decisions_end_the_chat_after_a_while(product, tmp_path):
    head = git_head(with_bot(product))
    pull = pull_request(1, head, reviews=[review(AGENT, head, record=DISPUTED)])
    (product / COUNT).parent.mkdir(parents=True, exist_ok=True)
    (product / COUNT).write_text(str(RESTART_AFTER - 1))
    _decide(product, tmp_path, pull)
    assert (product / MARKER).is_file()


# ── stopped reviews and what waits ─────────────────────────────────────────


def _stopped(root, number=21, head="8ef4e54" + "0" * 33, **more):
    folder = root / STOPPED
    folder.mkdir(parents=True, exist_ok=True)
    record = {"pull_request": number, "head": head, "why": "stories failed", "log": "x.log"}
    record.update({"changed_work": False, "retried": False, **more})
    (folder / f"{number}-{head}.yaml").write_text(yaml.safe_dump(record))
    return head


def test_a_stopped_review_is_retried_once_on_request(product):
    head = _stopped(with_bot(product))
    said = request_retry(read_product_config(product), 21, mode="bot_decides_routine")
    assert (product / RETRY / f"21-{head}").is_file() and "reviews it again" in said


@pytest.mark.parametrize(
    ("mode", "more", "why"),
    [
        ("bot_proposes_person_decides", {}, "the person retries"),
        ("bot_decides_routine", {"changed_work": True}, "only the person resumes"),
        ("bot_decides_routine", {"retried": True}, "the person decides"),
    ],
)
def test_a_retry_is_refused_where_the_person_decides(product, mode, more, why):
    _stopped(with_bot(product), **more)
    with pytest.raises(Refused, match=why):
        request_retry(read_product_config(product), 21, mode=mode)


def test_what_waits_lists_stops_and_pull_requests_for_a_person(product, tmp_path):
    head = git_head(with_bot(product))
    _stopped(product)
    waiting = pull_request(1, head, reviews=[review(AGENT, head, record=DISPUTED)])
    ask_me = note("/approver_bot-ask-me", "2026-12-02T10:00:00Z", author=PERSON, bot=False)
    asked = pull_request(2, head, notes=[ask_me])
    decided = pull_request(3, head, reviews=[{**review(BOT, head), "state": "COMMENTED"}])
    signs = {head: READY}
    host = FileHost(write_host(tmp_path / "h.json", pulls=[waiting, asked, decided], signs=signs))
    items = next_items(read_product_config(product), host, HOST_REPO)
    assert [(i["kind"], i.get("pull_request")) for i in items] == [
        ("stopped_review", 21),
        ("decision", 1),
    ]


def test_a_pull_request_is_served_only_once_ready_for_the_person(product, tmp_path):
    """FB-25 of Create_00: not before the reviewer agent approved the head, and with
    the results not before CI's checkpoint-4 comment names the head (D150 A)."""
    from tools.post_checkpoint_review_tool import MARK

    head = git_head(with_bot(product))
    unreviewed = pull_request(1, head)
    results = pull_request(2, head, branch="checkpoint/4", reviews=[review(AGENT, head)])
    posted = note(f"{MARK}\n<!-- head: {head} items: x -->\nresults", "2026-12-05T04:47:32Z")
    ready = pull_request(3, head, branch="checkpoint/4", reviews=[review(AGENT, head)],
                         notes=[posted])  # fmt: skip
    pulls = [unreviewed, results, ready]
    host = FileHost(write_host(tmp_path / "h.json", pulls=pulls, signs={head: READY}))
    items = next_items(read_product_config(product), host, HOST_REPO)
    assert [i.get("pull_request") for i in items if i["kind"] == "decision"] == [3]


def test_an_overrule_reaches_the_approver_bots_memory(product, tmp_path):
    head = git_head(with_bot(product))
    pull = pull_request(1, head, reviews=[review(AGENT, head, record=DISPUTED)])
    _decide(product, tmp_path, pull)
    body = "/approver_bot-overrule\n10 is right: typos"
    said = note(body, "2026-12-02T11:00:00Z", author=PERSON, bot=False)
    host = FileHost(write_host(tmp_path / "h.json", pulls=[{**pull, "notes": [said]}]))
    items = next_items(read_product_config(product), host, HOST_REPO)
    assert items[0] == {"kind": "overrule", "pull_request": 1, "reason": "10 is right: typos"}
    kept = (product / ".qf/approver_bot_memory/decisions" / f"1-{head[:7]}.yaml").read_text()
    assert "overruled: '10 is right: typos'" in kept
    again = next_items(read_product_config(product), host, HOST_REPO)
    assert all(i["kind"] != "overrule" for i in again)  # told once


# ── the orchestrator's choices (D130 A) ────────────────────────────────────

from tools.run_approver_bot_session_tool import (  # noqa: E402
    CHOICES,
    LISTENING,
    SESSION,
    answer_choice,
    choice_id,
    hand_choice,
    model_of,
    overrule_choice,
    read_answer,
    running_mode,
)

CHOICE = {
    "question": "Deliver the design now?",
    "options": "We could wait for the fix, or deliver the design now.",
    "select": ["wait for the fix", "deliver now"],
    "proposal": {"choice": 1, "why": "CI stays red"},
}
SOURCE = [("docs/decisions/ADR-0004.md", "linked: names the delivery")]


def _running(root, mode):
    import os

    (root / SESSION).parent.mkdir(parents=True, exist_ok=True)
    (root / SESSION).write_text(yaml.safe_dump({"mode": mode, "pid": os.getpid()}))
    (root / LISTENING).write_text("now\n")  # its chat looked for work just now


def _handed(root, choice, mode, select=2):
    """The orchestrator hands the choice over; the approver_bot answers on its first look."""
    _running(root, mode)
    config = read_product_config(root)
    said = []

    def answer(seconds):
        if not said:
            said.append(answer_choice(config, choice_id(choice), select, "ADR-0004 says so.",
                                      SOURCE, mode=mode, model="claude"))  # fmt: skip

    return hand_choice(root, choice, 60, sleep=answer)[0], said


@pytest.mark.parametrize(
    ("mode", "routine", "kind"),
    [
        ("bot_proposes_person_decides", True, "proposal"),
        ("bot_decides_routine", False, "proposal"),
        ("bot_decides_routine", True, "answer"),
        ("bot_decides_all", True, "answer"),
        ("bot_decides_all", False, "proposal"),  # high: a choice not routine is the person's
    ],
)
def test_a_choice_is_decided_only_when_routine_in_a_deciding_mode(product, mode, routine, kind):
    with_bot(product, modes=ALL)
    answer, said = _handed(product, {**CHOICE, "routine": routine}, mode)
    assert answer["kind"] == kind and answer["select"] == 2
    assert answer["sources"] == [{"source": SOURCE[0][0], "why": SOURCE[0][1]}]
    assert ("decided" in said[0]) is (kind == "answer")


def test_without_an_approver_bot_running_the_choice_is_not_handed(product):
    with_bot(product)
    assert running_mode(product) is None
    assert hand_choice(product, CHOICE, 60, sleep=lambda s: pytest.fail("waited")) == (None, None)
    _running(product, "person_decides")
    assert running_mode(product) is None
    (product / SESSION).write_text(yaml.safe_dump({"mode": "bot_decides_all", "pid": 2**22 + 7}))
    assert running_mode(product) is None  # its process ended


def test_no_answer_in_time_leaves_the_choice_to_the_person(product):
    with_bot(product)
    _running(product, "bot_proposes_person_decides")
    now = [1000.0]

    def sleep(seconds):
        now[0] += 30

    import os

    os.utime(product / LISTENING, (now[0], now[0]))
    found = hand_choice(product, CHOICE, 60, sleep=sleep, clock=lambda: now[0])
    assert found == (None, "gave no answer in 60 s")
    config = read_product_config(product)
    with pytest.raises(Refused, match="No choice"):
        answer_choice(config, choice_id(CHOICE), 2, "late", SOURCE,
                      mode="bot_proposes_person_decides", now=now[0] + 1)  # fmt: skip


def test_without_a_select_it_leaves_the_choice_to_the_person(product):
    with_bot(product, modes=ALL)
    answer, said = _handed(product, {**CHOICE, "routine": True}, "bot_decides_routine", None)
    assert answer["kind"] == "proposal" and "select" not in answer
    assert said == [f"choice {choice_id({**CHOICE, 'routine': True})}: left to the person."]


def test_a_waiting_choice_comes_first_in_what_waits(product, tmp_path):
    with_bot(product)
    _running(product, "bot_proposes_person_decides")
    folder = product / CHOICES
    folder.mkdir(parents=True)
    cid = choice_id(CHOICE)
    (folder / f"{cid}.yaml").write_text(yaml.safe_dump({"choice": CHOICE, "expires": 2**40}))
    host = FileHost(write_host(tmp_path / "host.json", pulls=[]))
    items = next_items(read_product_config(product), host, HOST_REPO)
    assert items[0] == {"kind": "choice", "choice": cid, **CHOICE}


def test_an_overruled_answer_reaches_the_approver_bot_once(product, tmp_path):
    with_bot(product, modes=ALL)
    _handed(product, {**CHOICE, "routine": True}, "bot_decides_routine")
    cid = choice_id({**CHOICE, "routine": True})
    assert read_answer(product, cid)["kind"] == "answer"
    assert overrule_choice(product, cid, "we wait for every fix")
    host = FileHost(write_host(tmp_path / "host.json", pulls=[]))
    config = read_product_config(product)
    first = next_items(config, host, HOST_REPO)
    assert first == [{"kind": "overrule", "choice": cid, "reason": "we wait for every fix"}]
    assert next_items(config, host, HOST_REPO) == []
    assert not overrule_choice(product, "0" * 12, "no such answer")


@pytest.mark.parametrize(
    ("argv", "model"),
    [
        (["claude", "p", "--model", "claude-opus-5-5"], "claude-opus-5-5"),
        (["codex", "--model=gpt-x", "p"], "gpt-x"),
        (["/usr/local/bin/claude", "p"], "claude"),
    ],
)
def test_the_record_names_the_model_of_the_command(argv, model):
    assert model_of(argv) == model


def test_the_launcher_says_it_runs_while_it_runs(product, tmp_path):
    with_bot(product)
    seen = []

    class Look(Chat):
        def poll(self):
            seen.append(running_mode(product))
            return super().poll()

    _launch(product, _home(tmp_path), ["2"], [Look()])
    assert seen[0] == "bot_proposes_person_decides"
    assert not (product / SESSION).exists()


def test_a_chat_that_stopped_looking_is_not_waited_for(product):
    """D133: the card says at once that the approver_bot is not listening."""
    import os

    with_bot(product)
    _running(product, "bot_decides_all")
    old = 1_000_000
    os.utime(product / LISTENING, (old, old))
    found = hand_choice(product, CHOICE, 480, sleep=lambda s: pytest.fail("waited"),
                        clock=lambda: old + 601)  # fmt: skip
    assert found == (None, "is not listening: its chat stopped looking for work")
    assert not (product / CHOICES).exists()


def test_on_standard_from_stage_4_it_answers_any_choice_and_lists_it(product):
    from product_builder import approve_checkpoint

    from tools.run_approver_bot_session_tool import red_lines_since_release

    with_bot(product, modes=ALL, criticality="standard")
    for n in (1, 2, 3):
        approve_checkpoint(product, n)
    answer, _ = _handed(product, {**CHOICE, "routine": False}, "bot_decides_all")
    assert answer["kind"] == "answer"
    (line,) = red_lines_since_release(read_product_config(product))
    assert "Deliver the design now?" in line and "a choice not marked routine" in line


def test_a_red_line_taken_is_said_and_kept(product, tmp_path):
    from product_builder import approve_checkpoint

    with_bot(product, modes=ALL, criticality="standard")
    for n in (1, 2, 3):
        approve_checkpoint(product, n)
    head = git_head(product)
    pull = pull_request(1, head, files=["docs/architecture/x.md"], reviews=[review(AGENT, head)])
    said, posted = _decide(product, tmp_path, pull, mode="bot_decides_all")
    assert posted[0][3] == "APPROVE"
    assert "It decided red lines in the person's place: it changes the architecture" in posted[0][4]
    kept = product / ".qf/approver_bot_memory/decisions" / f"1-{head[:7]}.yaml"
    taken = yaml.safe_load(kept.read_text())["red_lines"]
    assert taken[0].startswith("it changes the architecture")
