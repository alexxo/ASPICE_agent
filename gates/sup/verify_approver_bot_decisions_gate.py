"""verify_approver_bot_decisions_gate — SUP.1 BP1: the approver_bot decides only where allowed.

The approver_bot is an agent that decides in the person's place, within the
modes the person allows in approver_bot_config.yaml (approver_bot_config.v2)
and the one they chose when
its session started. It posts from its own host account, quality_framework_config.yaml
review.approver_bot, so its approval never counts as a person's: it stands in
for one only through this module's rules, which verify_delivery_reviewed_gate
and record_checkpoint_tool apply.

It stands in for a person when its latest review of the pull request's current
head approves it and carries a valid decision record — a fenced
```yaml approver_bot_decision block (approver_bot_decision.v1) naming that head,
verdict approve and the records it rests on — and its mode reaches what the
pull request asks a person for:

- bot_decides_routine: the routine questions — reviewer findings closed
  without a change, open questions of a design's stories;
- bot_decides_all: the same; on a product of criticality standard, from stage
  4 on — checkpoints 1 to 3 approved and current — also the technical red
  lines of the later stages: a change of the architecture, a test weakened
  with a reason its commit names (Drops-check, a fixture line), the reviewer
  agent's request because a change cannot be undone or cannot be verified
  (conditions 4, 5), and the results of software verification (checkpoint 4)
  while every requirement is achieved (D134-D136, D148 A).

Never, whatever the mode or the criticality: the checkpoint decisions 1 to 3
(diagrams, requirements, stack: the person's own review, D135 A); a change of
the product's settings (quality_framework_config.yaml, .gitmodules, approver_bot_config.yaml,
llm_models_config.yaml); the
release (checkpoint 5); a question of the requirements — the reviewer agent's
request because a rating looks too low (condition 1), about a meaning
(condition 2) or the scope (condition 3), and results that show a requirement
not achieved — for a requirement that must change is the person's (D148 A).
Never on a product of criticality high, nor before stage 4: a change of the
architecture; a weakened test; the results (checkpoint 4); the reviewer
agent's request because a change cannot be undone or cannot be verified
(conditions 4, 5). Nor once a person
commented /approver_bot-ask-me (they decide it themselves) or
/approver_bot-overrule (they took its decision back) on the pull request. A
mode the configuration
no longer allows does not count on an open pull request; a merged one keeps the
decision it was merged on.

The gate makes misuse visible on an open pull request, until a person approves
its head: the approver_bot's account is the author's, a reviewer agent's or a
person's (APPROVER_BOT_NOT_INDEPENDENT); its approval of the head carries no valid decision
record (APPROVER_BOT_DECISION_INVALID); or it approved what its mode or a red
line keeps for a person (APPROVER_BOT_BEYOND_MODE). An approver_bot_config.yaml
that breaks its contract is reported too (INVALID_APPROVER_BOT_CONFIG): until it
is fixed, the person decides everything.

    python gates/sup/verify_approver_bot_decisions_gate.py [--root PRODUCT]
"""

from __future__ import annotations

import sys
from pathlib import Path

if __package__ in (None, ""):  # run as a script: make the framework's packages importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.emit_findings_tool import Finding  # noqa: E402
from tools.read_host_tool import PullRequest, Review, delivery, read_host  # noqa: E402
from tools.read_product_config_tool import (  # noqa: E402
    APPROVER_BOT_CONFIG_FILE,
    ApproverBotConfig,
    ConfigError,
    ProductConfig,
    read_approver_bot_config,
)
from tools.read_yaml_blocks_tool import yaml_blocks_in_text  # noqa: E402
from tools.run_gate_command_tool import run_gate_command  # noqa: E402
from tools.validate_contract_tool import validate  # noqa: E402

__all__ = [
    "ASK_ME",
    "BLOCK",
    "GATE",
    "OVERRULE",
    "decision_of",
    "person_commands",
    "red_lines",
    "stands_in",
    "taken_over",
    "wider",
]

GATE = "verify_approver_bot_decisions_gate"
BLOCK = "approver_bot_decision"
ROUTINE = "bot_decides_routine"
ALL = "bot_decides_all"
DECIDING = (ROUTINE, ALL)
ASK_ME = "/approver_bot-ask-me"
OVERRULE = "/approver_bot-overrule"
# the reviewer agent's request a standard product's approver_bot may decide: an
# irreversible change, an unverifiable one; a rating (1), a meaning (2) or the scope
# (3) is a question of the requirements, always the person's (D148 A)
WIDE_CONDITIONS = {4, 5}
WIDE_CHECKPOINTS = {4}  # results: the approver_bot's only in the wider rights (D136 A)
OWN = ((1, "diagrams"), (2, "requirements"), (3, "stack"))  # the person's own review


def decision_of(body: str) -> tuple[dict | None, str | None]:
    """The review's one approver_bot_decision block, checked, or None and why."""
    blocks = yaml_blocks_in_text(body or "", BLOCK, Path("review"))
    if len(blocks) != 1:
        return None, f"it holds {len(blocks)} ```yaml {BLOCK} blocks, not one"
    if blocks[0].error:
        return None, f"its {BLOCK} block cannot be read: {blocks[0].error}"
    violations = validate(blocks[0].data, BLOCK)
    if violations:
        first = violations[0]
        return None, f"its {BLOCK} block breaks {BLOCK}.v1 at '{first.path or 'the block'}': " + (
            first.message
        )
    return blocks[0].data, None


def red_lines(review, checkpoint: int | None, wide: bool = False) -> list[str]:
    """What keeps this pull request for a person; review is classify_pull_request_tool's
    Classification. wide: the approver_bot's wider rights — criticality standard,
    bot_decides_all, stage 4 onward (wider()) — which leave the person the
    checkpoints 1 to 3 and 5, the settings and a weakening no commit explains."""
    found = []
    if checkpoint is not None:
        if not (wide and checkpoint in WIDE_CHECKPOINTS):
            found.append(f"checkpoint {checkpoint} is the person's")
        return found
    for reason in review.reasons:
        settings = reason.startswith("changes the product's settings")
        if settings or (reason.startswith("changes the architecture") and not wide):
            found.append(f"it {reason}")
    if any(not (wide and w.declared) for w in review.weakenings):
        found.append("a test got weaker" + (" without a reason its commit names" if wide else ""))
    if review.proves and not wide:
        found.append("it brings the results (checkpoint 4)")
    request = review.request
    condition = request.get("condition") if request else None
    if request and not (wide and condition in WIDE_CONDITIONS):
        found.append(f"the reviewer agent asks a person (condition {condition})")
    return found


def not_achieved(config: ProductConfig) -> list[str]:
    """The requirements the tree's verification report shows not passed — a
    requirement that cannot be met as written, the person's — or ["the verification
    report"] when the tree has none yet."""
    import json

    from tools.write_verification_report_tool import REPORT, report_dir

    folder = report_dir(config)
    report = folder / REPORT if folder else None
    if report is None or not report.is_file():
        return ["the verification report (none for this tree)"]
    rows = json.loads(report.read_text()).get("software", [])
    return [r["requirement"] for r in rows if r["result"] not in ("passed", "sealed")]


def taken_over(review, checkpoint: int | None) -> list[str]:
    """The red lines the approver_bot decides only through its wider rights: what a
    person decides on a product of criticality high (for the release's list, R6)."""
    return [
        r for r in red_lines(review, checkpoint) if r not in red_lines(review, checkpoint, True)
    ]


def wider(config: ProductConfig, bot: ApproverBotConfig | None, mode: str) -> bool:
    """Whether the approver_bot has its wider rights: criticality standard, mode
    bot_decides_all, and the person's own review — checkpoints 1 to 3 — approved and
    current, so stage 4 onward (D134-D136)."""
    from tools.read_approvals_tool import approval_state

    if bot is None or not bot.standard or mode != ALL:
        return False
    return all(approval_state(config, n, what).status == "approved" for n, what in OWN)


def person_commands(config: ProductConfig, pull: PullRequest) -> dict[str, list[str]]:
    """The people's /approver_bot-ask-me and /approver_bot-overrule comments on the pull
    request: command → the text after it, one per comment."""
    people = {*config.review_people, config.review_architect}
    found: dict[str, list[str]] = {ASK_ME: [], OVERRULE: []}
    for note in pull.notes:
        if note.author not in people or note.bot:
            continue
        first, _, rest = note.body.strip().partition("\n")
        command, _, words = first.partition(" ")
        if command in found:
            found[command].append(" ".join([words, rest]).strip())
    return found


def _reaches(mode: str, checkpoint: int | None) -> bool:
    """Whether a mode decides this kind of pull request at all."""
    if checkpoint is not None:
        return mode == ALL
    return mode in DECIDING


def _latest(pull: PullRequest, account: str) -> Review | None:
    """The account's latest decision on the pull request (comments included: a
    proposal is a comment)."""
    found = [r for r in pull.reviews if r.author == account]
    return found[-1] if found else None


def stands_in(
    config: ProductConfig, pull: PullRequest, review, checkpoint: int | None = None
) -> tuple[bool, str]:
    """Whether the approver_bot's approval of the current head counts as the person's,
    and if not, why."""
    account = config.review_approver_bot
    if not account:
        return False, "no approver_bot is configured"
    latest = _latest(pull, account)
    if latest is None or latest.state != "APPROVED" or latest.commit != pull.head:
        return False, "the approver_bot has not approved the head"
    record, why = decision_of(latest.body)
    if record is None:
        return False, f"its approval carries no valid decision record: {why}"
    if record["head"] != pull.head or record["verdict"] != "approve":
        return False, "its decision record does not approve this head"
    commands = person_commands(config, pull)
    if commands[OVERRULE]:
        return False, "a person overruled it"
    if commands[ASK_ME]:
        return False, "a person decides it themselves"
    if not pull.merged:  # a merged pull request keeps the decision it was merged on
        try:
            bot = read_approver_bot_config(config.root)
        except ConfigError:
            return False, f"{APPROVER_BOT_CONFIG_FILE} breaks its contract"
        if not bot.allows(record["mode"]):
            return False, f"{APPROVER_BOT_CONFIG_FILE} does not allow mode {record['mode']}"
        wide = wider(config, bot, record["mode"])
    else:  # it keeps the rights it was merged with: the open pull request was checked then
        wide = record["mode"] == ALL
    lines = red_lines(review, checkpoint, wide)
    proves = checkpoint == 4 or bool(review is not None and review.proves)
    if wide and proves and not pull.merged:
        missed = not_achieved(config)
        if missed:  # a requirement that must change is the person's (D148 A)
            lines.append(f"requirements not achieved: {', '.join(missed)}")
    if lines:
        return False, "; ".join(lines)
    if not _reaches(record["mode"], checkpoint):
        return False, f"mode {record['mode']} does not decide this"
    return True, ""


def check(config: ProductConfig) -> list[Finding]:
    findings = []
    try:
        bot = read_approver_bot_config(config.root)
    except ConfigError as err:
        bot = None
        findings.append(Finding(err.rule, APPROVER_BOT_CONFIG_FILE, err.line, err.message))
    account = config.review_approver_bot
    if not account:
        return findings
    others = {*config.review_agents, *config.review_people, config.review_architect}
    if account in others:
        findings.append(
            Finding(
                "APPROVER_BOT_NOT_INDEPENDENT",
                "quality_framework_config.yaml",
                None,
                f"review.approver_bot {account} is also a reviewer agent or a person in "
                "quality_framework_config.yaml review: give the approver_bot an account of its "
                "own.",
            )
        )
    found = delivery(config.root, read_host())
    if found.on_main or found.pull_request is None:
        return findings
    return findings + _misuse(config, found.repo, found.pull_request, bot)


def _misuse(config, repo, pull: PullRequest, bot: ApproverBotConfig | None) -> list[Finding]:
    """What the approver_bot did on this open pull request beyond what it may."""
    from gates.sup.verify_delivery_reviewed_gate import person_review
    from tools.classify_pull_request_tool import review_record
    from tools.read_approvals_tool import checkpoint_of

    account = config.review_approver_bot
    where = f"{repo}#{pull.number}"
    latest = _latest(pull, account)
    if latest is None or latest.state != "APPROVED" or latest.commit != pull.head:
        return []
    bot_review = {account, *config.review_agents}
    people = [r for r in pull.approvals() if r.author not in bot_review and not r.bot]
    if people:  # a person decided the head: what the approver_bot did no longer counts
        return []
    if pull.author == account:
        return [
            Finding(
                "APPROVER_BOT_NOT_INDEPENDENT",
                ".",
                None,
                f"{where} was opened by the approver_bot's account {account}: it may not "
                "approve its own work.",
            )
        ]
    record, why = decision_of(latest.body)
    if record is None:
        return [
            Finding(
                "APPROVER_BOT_DECISION_INVALID",
                ".",
                None,
                f"The approver_bot's approval of {where} does not count: {why}. Post it with "
                "tools/run_approver_bot_session_tool.py --decide, or a person reviews the head.",
            )
        ]
    agents = set(config.review_agents)
    by_agent = [r for r in pull.approvals() if r.author in agents]
    review = person_review(
        config,
        pull,
        (
            review_record(by_agent[-1].body, pull.notes, by_agent[-1].author)[0]
            if by_agent
            else None
        ),
    )
    checkpoint = checkpoint_of(pull.branch)
    if checkpoint is None and not review.needed:
        return []  # nothing a person must decide: the approval only adds a voice
    ok, why = stands_in(config, pull, review, checkpoint)
    if ok:
        return []
    return [
        Finding(
            "APPROVER_BOT_BEYOND_MODE",
            ".",
            None,
            f"The approver_bot approved {where}, but that is the person's decision here: "
            f"{why}. A person reviews the head.",
        )
    ]


if __name__ == "__main__":
    sys.exit(run_gate_command(GATE, check, description=__doc__.splitlines()[0]))
