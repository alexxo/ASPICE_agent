"""agent/ask_person_tool.py — every decision put to a person, in one plain pattern."""

import pytest
import yaml

from agent.ask_person_tool import check, main, render, reply

PASSWORD = {
    "question": "What happens when the user enters a wrong password?",
    "options": "We could block the account immediately, or give the user two more chances.",
    "select": ["block immediately", "give two more chances"],
    "proposal": {"choice": 2, "why": "the sign-in diagram shows three attempts"},
}


def test_the_terminal_shows_question_options_select_and_proposal():
    assert render(check(PASSWORD)).splitlines() == [
        "Question: What happens when the user enters a wrong password?",
        "Options: We could block the account immediately, or give the user two more chances.",
        "Select your option: 1. block immediately, 2. give two more chances",
        "Proposed: 2. give two more chances — the sign-in diagram shows three attempts.",
        "Your answer [Y / 1 / 2]:",
    ]


def test_an_issue_gets_numbered_options_answered_by_comment():
    text = render(PASSWORD, markdown=True)
    assert text.startswith("**How to answer:** comment on this issue exactly the command")
    assert "**Select your option:**\n1. block immediately\n2. give two" in text
    assert "[ ]" not in text
    assert text.endswith(
        "**Proposed:** 2. give two more chances — the sign-in diagram shows three attempts."
    )


@pytest.mark.parametrize(("typed", "selected"), [("Y", 2), ("y", 2), ("1", 1), (" 2 ", 2)])
def test_a_listed_number_or_y_selects(typed, selected):
    assert reply(PASSWORD, typed) == selected


@pytest.mark.parametrize("typed", ["3", "0", "yes", "block", ""])
def test_anything_else_selects_nothing(typed):
    assert reply(PASSWORD, typed) is None


def test_without_a_proposal_y_is_not_an_answer():
    plain = {k: v for k, v in PASSWORD.items() if k != "proposal"}
    assert reply(plain, "Y") is None
    assert render(plain).endswith("Your answer [1 / 2]:")


def test_a_proposal_must_be_one_of_the_options():
    with pytest.raises(ValueError, match="the proposal is not one of the options"):
        check({**PASSWORD, "proposal": {"choice": 3, "why": "a guess"}})


def test_a_requirement_id_is_refused():
    with pytest.raises(ValueError, match="not a valid choice.v1 at 'question'"):
        check({**PASSWORD, "question": "Is REQ-0012 right?"})


def test_the_command_line_asks_again_on_a_wrong_answer(tmp_path, capsys):
    path = tmp_path / "choice.yaml"
    path.write_text(yaml.safe_dump(PASSWORD))
    assert main(["--file", str(path), "--answer", "Y"]) == 0
    assert capsys.readouterr().out == "2\n"
    assert main(["--file", str(path), "--answer", "maybe"]) == 1
    assert "selects no option: answer Y or 1 to 2" in capsys.readouterr().err


# ── with the approver_bot (D130 A) ─────────────────────────────────────────

PROPOSES = {
    "mode": "bot_proposes_person_decides",
    "choice": "3f9a1c2b7d40",
    "kind": "proposal",
    "select": 1,
    "reason": "ADR-0004 blocks at once.",
    "sources": [{"source": "docs/decisions/ADR-0004.md", "why": "linked"}],
    "model": "claude",
}


def test_the_approver_bots_proposal_stands_out_with_a_bar():
    assert render(PASSWORD, answer=PROPOSES).splitlines()[3:] == [
        "Proposed by the orchestrator: 2. give two more chances — the sign-in diagram "
        "shows three attempts.",
        "┃ APPROVER_BOT proposes: 1. block immediately",
        "┃ Why: ADR-0004 blocks at once.",
        "┃ Records: docs/decisions/ADR-0004.md",
        "Your answer [1 / 2]:",
    ]


def test_y_answers_only_when_the_proposals_agree():
    assert reply(PASSWORD, "Y", PROPOSES) is None
    agree = {**PROPOSES, "select": 2}
    assert reply(PASSWORD, "Y", agree) == 2
    assert render(PASSWORD, answer=agree).endswith("Your answer [Y / 1 / 2]:")


def test_a_choice_it_leaves_to_the_person_says_why():
    left = {k: v for k, v in PROPOSES.items() if k != "select"}
    lines = render(PASSWORD, answer=left).splitlines()
    assert lines[-2:] == ["┃ APPROVER_BOT leaves it to you: ADR-0004 blocks at once.",
                          "Your answer [Y / 1 / 2]:"]  # fmt: skip


def test_its_decision_ends_the_question(tmp_path, capsys, monkeypatch):
    from tools import run_approver_bot_session_tool as bot

    decided = {**PROPOSES, "mode": "bot_decides_routine", "kind": "answer", "select": 2}
    monkeypatch.setattr(bot, "hand_choice", lambda root, choice, wait: (decided, None))
    path = tmp_path / "choice.yaml"
    path.write_text(yaml.safe_dump({**PASSWORD, "routine": True}))
    code = main(["--file", str(path), "--approver-bot-wait", "60", "--root", str(tmp_path)])
    out = capsys.readouterr().out.splitlines()
    assert code == 3
    assert "┃ APPROVER_BOT decided (bot_decides_routine): 2. give two more chances" in out
    assert out[-2].startswith("┃ To overrule") and out[-1] == "Decided: 2"


def test_without_an_approver_bot_the_card_is_printed_at_once(tmp_path, capsys):
    path = tmp_path / "choice.yaml"
    path.write_text(yaml.safe_dump(PASSWORD))
    code = main(["--file", str(path), "--approver-bot-wait", "60", "--root", str(tmp_path)])
    assert code == 0 and capsys.readouterr().out.startswith("Question:")


def test_a_silent_approver_bot_is_named_on_the_card(tmp_path, capsys, monkeypatch):
    """D133: one runs but gave nothing — the person sees why, and answers."""
    from tools import run_approver_bot_session_tool as bot

    monkeypatch.setattr(
        bot, "hand_choice", lambda root, choice, wait: (None, "gave no answer in 480 s")
    )
    path = tmp_path / "choice.yaml"
    path.write_text(yaml.safe_dump(PASSWORD))
    code = main(["--file", str(path), "--approver-bot-wait", "480", "--root", str(tmp_path)])
    out = capsys.readouterr().out.splitlines()
    assert code == 0
    assert out[-2:] == ["┃ APPROVER_BOT gave no answer in 480 s.", "Your answer [Y / 1 / 2]:"]
