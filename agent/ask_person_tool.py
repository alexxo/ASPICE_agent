"""Print a decision for a person, always in the same plain pattern (choice.v1).

Every decision the framework puts to a person — a question of a round, a
checkpoint, an escalation, a review item on the code host, a stopped review —
is one choice.v1: the question, why this person is asked and what they answered
before (when either applies), the options explained in sentences, the options
to select by number, and a proposal when something decides one — printed as the
one card of tools/render_page_tool.py. This tool checks it and prints it; the
agent shows what it prints as it is, and takes only a listed number, or Y
where a proposal is offered.

    Question: What happens when the user enters a wrong password?
    Why you: A security requirement: who may sign in.
    Before: You answered: "lock the account after three attempts".
    Options: We could block the account immediately, or give the user two more chances.
    Select your option: 1. block immediately, 2. give two more chances
    Proposed: 2. give two more chances — the sign-in diagram shows three attempts.
    Your answer [Y / 1 / 2]:

    python agent/ask_person_tool.py --file CHOICE.yaml [--markdown]
        prints the choice; --markdown for an issue on the code host: numbered
        options, answered by the person's own comment, never by a tick
    python agent/ask_person_tool.py --file CHOICE.yaml --answer TEXT
        prints the number the answer selects; exits 1 when it selects none:
        ask again

With the approver_bot (D130 A):

    python agent/ask_person_tool.py --file CHOICE.yaml --approver-bot-wait S [--root P]
        hands the choice to the approver_bot when one runs for the product
        (.qf/approver_bot/session.yaml) and waits up to S seconds for its
        answer; its lines on the card start with ┃. Exits 3 when it decided
        in the person's place (bot_decides_routine or bot_decides_all, a
        choice marked routine): the last line is "Decided: N", the number to
        record. Otherwise exit 0: ask the person, as without it; Y is offered
        only when every proposal names the same option
    python agent/ask_person_tool.py --file CHOICE.yaml --overrule WHY [--root P]
        the person took the approver_bot's answer back: kept for its memory
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):  # run as a script: make the framework's packages importable
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import yaml  # noqa: E402

from tools.render_page_tool import card_markdown, card_text  # noqa: E402
from tools.validate_contract_tool import validate  # noqa: E402

__all__ = ["bot_lines", "check", "read_choice", "render", "reply"]


def check(choice: object) -> dict:
    """The choice, when it is a valid choice.v1 whose proposal is one of its options;
    else ValueError naming the first problem."""
    violations = validate(choice, "choice")
    if violations:
        first = violations[0]
        where = first.path or "the choice"
        raise ValueError(f"not a valid choice.v1 at '{where}': {first.message}")
    proposal = choice.get("proposal")
    if proposal and proposal["choice"] > len(choice["select"]):
        raise ValueError("the proposal is not one of the options")
    return choice


def read_choice(path: Path) -> dict:
    """A choice.v1 from a YAML file, or '-' for standard input."""
    text = sys.stdin.read() if str(path) == "-" else path.read_text(encoding="utf-8")
    try:
        return check(yaml.safe_load(text))
    except yaml.YAMLError as err:
        raise ValueError(f"{path} does not read: {err}") from err


def _bot():
    from tools import run_approver_bot_session_tool as bot

    return bot


def bot_lines(choice: dict, answer: dict) -> list[str]:
    """The approver_bot's lines on the card, each starting with the bar."""
    bar = _bot().BAR
    select = answer.get("select")
    if not select:
        return [f"{bar}APPROVER_BOT leaves it to you: {answer['reason']}"]
    label = f"{select}. {choice['select'][select - 1]}"
    if answer["kind"] == "answer":
        head = f"{bar}APPROVER_BOT decided ({answer['mode']}): {label}"
    else:
        head = f"{bar}APPROVER_BOT proposes: {label}"
    lines = [head, f"{bar}Why: {answer['reason']}"]
    if answer["sources"]:
        lines.append(f"{bar}Records: " + ", ".join(s["source"] for s in answer["sources"]))
    if answer["kind"] == "answer":
        lines.append(f'{bar}To overrule, tell the orchestrator "overrule: <why>".')
    return lines


def _proposed(choice: dict, answer: dict | None) -> set[int]:
    """The options proposed: the orchestrator's and the approver_bot's."""
    found = {choice["proposal"]["choice"]} if choice.get("proposal") else set()
    if answer and answer.get("select"):
        found.add(answer["select"])
    return found


def render(
    choice: dict, markdown: bool = False, ticks: bool = False, answer: dict | None = None
) -> str:
    """The card; with the approver_bot's answer, in the terminal, its lines and the
    orchestrator's proposal named as such."""
    if answer is None or markdown:
        return _render(choice, markdown, ticks)
    text = _render(choice).rsplit("\n", 1)[0]  # the card without its prompt
    text = text.replace("\nProposed: ", "\nProposed by the orchestrator: ", 1)
    lines = [text, *bot_lines(choice, answer)]
    if answer["kind"] != "answer":
        lines.append(_prompt(choice, answer))
    return "\n".join(lines)


def _prompt(choice: dict, answer: dict | None = None) -> str:
    numbers = " / ".join(str(i) for i in range(1, len(choice["select"]) + 1))
    return f"Your answer [{'Y / ' if len(_proposed(choice, answer)) == 1 else ''}{numbers}]:"


def _render(choice: dict, markdown: bool = False, ticks: bool = False) -> str:
    """The choice as the one card (tools/render_page_tool.py): in the terminal, or in
    Markdown for an issue on the code host, which the person answers by comment — or,
    with ticks, a box per option that an approval reads (checkpoint 4)."""
    select = choice["select"]
    proposal = choice.get("proposal")
    lines: dict[str, object] = {"Question": choice["question"]}
    if choice.get("why_you"):
        lines["Why you"] = choice["why_you"]
    if choice.get("before"):
        lines["Before"] = choice["before"]
    lines["Options"] = choice["options"]
    lines["Select"] = select
    if proposal:
        lines["Proposed"] = (
            f"{proposal['choice']}. {select[proposal['choice'] - 1]} — "
            f"{proposal['why'].rstrip('.')}."
        )
    if markdown:
        return card_markdown(lines, ticks)
    numbers = " / ".join(str(i) for i in range(1, len(select) + 1))
    return card_text(lines, ("Y / " if proposal else "") + numbers)


def reply(choice: dict, text: str, bot: dict | None = None) -> int | None:
    """The option an answer selects: a listed number, or Y for the proposal — when
    every proposal, the approver_bot's too, names the same one; None for anything
    else."""
    answer = text.strip()
    if answer.lower() == "y":
        proposed = _proposed(choice, bot)
        return next(iter(proposed)) if len(proposed) == 1 else None
    if answer.isdigit() and 1 <= int(answer) <= len(choice["select"]):
        return int(answer)
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--markdown", action="store_true")
    parser.add_argument("--answer")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="the product")
    parser.add_argument("--approver-bot-wait", type=int, metavar="SECONDS")
    parser.add_argument("--overrule", metavar="WHY")
    args = parser.parse_args(argv)
    try:
        choice = read_choice(args.file)
    except (ValueError, OSError) as err:
        print(str(err), file=sys.stderr)
        return 2
    if args.overrule is not None:
        cid = _bot().choice_id(choice)
        if not _bot().overrule_choice(args.root, cid, args.overrule):
            print(f"The approver_bot answered no choice {cid}.", file=sys.stderr)
            return 1
        print(f"Overruled: the approver_bot keeps it for choice {cid}.")
        return 0
    if args.answer is None:
        answer, silent = None, None
        if args.approver_bot_wait and not args.markdown:
            answer, silent = _bot().hand_choice(args.root, choice, args.approver_bot_wait)
        if silent:  # one runs, but gave nothing: say so on the card (D133)
            text = render(choice).rsplit("\n", 1)
            print(f"{text[0]}\n{_bot().BAR}APPROVER_BOT {silent}.\n{text[1]}")
            return 0
        print(render(choice, args.markdown, answer=answer))
        if answer and answer["kind"] == "answer":
            print(f"Decided: {answer['select']}")
            return 3
        return 0
    bot = _bot().read_answer(args.root, _bot().choice_id(choice))
    selected = reply(choice, args.answer, bot)
    if selected is None:
        yes = len(_proposed(choice, bot)) == 1
        allowed = ("Y or " if yes else "") + f"1 to {len(choice['select'])}"
        print(f"'{args.answer}' selects no option: answer {allowed}.", file=sys.stderr)
        return 1
    print(selected)
    return 0


if __name__ == "__main__":
    sys.exit(main())
