"""gates/sup/verify_approver_bot_decisions_gate.py — the approver_bot decides only where allowed."""

import subprocess

import pytest
import yaml
from product_builder import (
    AGENT,
    PERSON,
    add_origin,
    build_product,
    git_head,
    note,
    pull_request,
    review,
    write_host,
)

from gates.sup.verify_approver_bot_decisions_gate import GATE, check
from gates.sup.verify_delivery_reviewed_gate import check as delivery
from tools.read_product_config_tool import read_product_config

BOT = "qf-approver-bot"
DISPUTED = {
    "person": "none",
    "summary": "It locks an account after failed sign-ins.",
    "findings": [
        {
            "finding": "the limit is 10, the requirement says 5",
            "outcome": "disputed",
            "author_answer": "5 locks out users on a typo",
            "reviewer_position": "the requirement says 5",
        }
    ],
}
ROUTINE = ["person_decides", "bot_proposes_person_decides", "bot_decides_routine"]
ALL = [*ROUTINE, "bot_decides_all"]


@pytest.fixture
def product(tmp_path):
    root = build_product(tmp_path / "product")
    subprocess.run(["git", "-C", str(root), "branch", "-M", "main"], check=True)
    branch = "feature/REQ-0047-lockout"
    subprocess.run(["git", "-C", str(root), "checkout", "-q", "-b", branch], check=True)
    add_origin(root)
    return root


def with_bot(root, modes=ROUTINE, criticality="high", account=BOT):
    """quality_framework_config.yaml names the approver_bot's account;
    approver_bot_config.yaml allows the modes."""
    qf = yaml.safe_load((root / "quality_framework_config.yaml").read_text())
    qf["review"]["approver_bot"] = account
    (root / "quality_framework_config.yaml").write_text(yaml.safe_dump(qf, sort_keys=False))
    config = {
        "criticality": criticality,
        "approver_bot_allowed_modes": list(modes),
        "approver_bot_memory": "links_only",
    }
    (root / "approver_bot_config.yaml").write_text(yaml.safe_dump(config))
    return root


def decision(head, mode="bot_decides_routine", verdict="approve", block=True) -> dict:
    """The approver_bot's review of the head, with its decision record."""
    record = {
        "mode": mode,
        "head": head,
        "verdict": verdict,
        "reason": "The requirement says 5; ADR-0003 keeps it.",
        "sources": [{"source": "docs/requirements/login.md", "why": "linked: REQ-0047"}],
        "model": "claude",
    }
    body = "approves" + (
        f"\n\n```yaml approver_bot_decision\n{yaml.safe_dump(record)}```\n" if block else ""
    )
    return {**review(BOT, head), "body": body}


def _rules(root, tmp_path, monkeypatch, pull, gate=check):
    monkeypatch.setenv("QF_HOST_FILE", str(write_host(tmp_path / "host.json", pulls=[pull])))
    return sorted(f.rule for f in gate(read_product_config(root)))


def _disputed(head, *more, notes=()):
    return pull_request(1, head, reviews=[review(AGENT, head, record=DISPUTED), *more], notes=notes)


def test_gate_name_follows_the_convention():
    assert GATE == "verify_approver_bot_decisions_gate"


def test_without_an_approver_bot_nothing_is_checked(product, tmp_path, monkeypatch):
    head = git_head(product)
    assert _rules(product, tmp_path, monkeypatch, _disputed(head)) == []


def test_a_routine_question_it_decides_counts_as_the_persons(product, tmp_path, monkeypatch):
    head = git_head(with_bot(product))
    pull = _disputed(head, decision(head))
    assert _rules(product, tmp_path, monkeypatch, pull) == []
    assert _rules(product, tmp_path, monkeypatch, pull, delivery) == []


def test_its_approval_never_counts_as_a_persons_by_itself(product, tmp_path, monkeypatch):
    """Without a decision record the approver_bot is no person: the person still decides."""
    head = git_head(with_bot(product))
    pull = _disputed(head, decision(head, block=False))
    assert _rules(product, tmp_path, monkeypatch, pull) == ["APPROVER_BOT_DECISION_INVALID"]
    assert "MISSING_PERSON_APPROVAL" in _rules(product, tmp_path, monkeypatch, pull, delivery)


def test_a_mode_the_configuration_does_not_allow_does_not_count(product, tmp_path, monkeypatch):
    head = git_head(with_bot(product, modes=["person_decides", "bot_proposes_person_decides"]))
    pull = _disputed(head, decision(head))
    assert _rules(product, tmp_path, monkeypatch, pull) == ["APPROVER_BOT_BEYOND_MODE"]
    assert "MISSING_PERSON_APPROVAL" in _rules(product, tmp_path, monkeypatch, pull, delivery)


RED_LINES = ["quality_framework_config.yaml", "approver_bot_config.yaml", "docs/architecture/x.md"]


@pytest.mark.parametrize("changed", RED_LINES)
def test_a_red_line_stays_the_persons_in_every_mode(product, tmp_path, monkeypatch, changed):
    head = git_head(with_bot(product, modes=ALL))
    pull = pull_request(
        1, head, files=[changed], reviews=[review(AGENT, head), decision(head, "bot_decides_all")]
    )
    assert _rules(product, tmp_path, monkeypatch, pull) == ["APPROVER_BOT_BEYOND_MODE"]
    assert _rules(product, tmp_path, monkeypatch, pull, delivery) == ["MISSING_PERSON_APPROVAL"]


def test_a_persons_approval_settles_what_it_did(product, tmp_path, monkeypatch):
    head = git_head(with_bot(product, modes=["person_decides", "bot_proposes_person_decides"]))
    pull = _disputed(head, decision(head), review(PERSON, head))
    assert _rules(product, tmp_path, monkeypatch, pull) == []


@pytest.mark.parametrize("command", ["/approver_bot-overrule 5 is right", "/approver_bot-ask-me"])
def test_the_person_takes_the_decision_back(product, tmp_path, monkeypatch, command):
    head = git_head(with_bot(product))
    said = note(command, "2026-12-02T10:00:00Z", author=PERSON, bot=False)
    pull = _disputed(head, decision(head), notes=[said])
    assert _rules(product, tmp_path, monkeypatch, pull) == ["APPROVER_BOT_BEYOND_MODE"]
    assert "MISSING_PERSON_APPROVAL" in _rules(product, tmp_path, monkeypatch, pull, delivery)


def test_its_account_must_be_its_own(product, tmp_path, monkeypatch):
    head = git_head(with_bot(product, account=PERSON))
    assert _rules(product, tmp_path, monkeypatch, _disputed(head)) == [
        "APPROVER_BOT_NOT_INDEPENDENT"
    ]


def test_a_broken_configuration_is_reported(product, tmp_path, monkeypatch):
    head = git_head(with_bot(product))
    (product / "approver_bot_config.yaml").write_text("product_class: safety\n")
    pull = _disputed(head, decision(head))
    rules = _rules(product, tmp_path, monkeypatch, pull)
    assert rules == ["APPROVER_BOT_BEYOND_MODE", "INVALID_APPROVER_BOT_CONFIG"]


def _on_checkpoint_branch(root, checkpoint):
    subprocess.run(["git", "-C", str(root), "checkout", "-q", "-b", f"checkpoint/{checkpoint}"])
    return root


@pytest.mark.parametrize(("checkpoint", "counts"), [(2, False), (5, False)])
def test_checkpoints_1_to_3_and_5_stay_the_persons_in_mode_all(  # D135 A
    product, tmp_path, monkeypatch, checkpoint, counts
):
    head = git_head(_on_checkpoint_branch(with_bot(product, modes=ALL), checkpoint))
    pull = pull_request(
        9,
        head,
        branch=f"checkpoint/{checkpoint}",
        files=["docs/notes.md"],
        reviews=[review(AGENT, head), decision(head, "bot_decides_all")],
    )
    rules = _rules(product, tmp_path, monkeypatch, pull, delivery)
    assert "NO_PULL_REQUEST" not in rules
    assert ("MISSING_PERSON_APPROVAL" in rules) is not counts


def test_routine_mode_does_not_decide_a_checkpoint(product, tmp_path, monkeypatch):
    head = git_head(_on_checkpoint_branch(with_bot(product), 2))
    pull = pull_request(
        9, head, branch="checkpoint/2", files=["docs/notes.md"],
        reviews=[review(AGENT, head), decision(head)],
    )  # fmt: skip
    assert _rules(product, tmp_path, monkeypatch, pull) == ["APPROVER_BOT_BEYOND_MODE"]


# ── criticality standard: the red lines of stage 4 onward (D134-D136) ───────


def _stage_4(root, criticality="standard", modes=ALL):
    """The approver_bot configured, and checkpoints 1 to 3 approved: stage 4 onward."""
    from product_builder import approve_checkpoint

    with_bot(root, modes=modes, criticality=criticality)
    for n in (1, 2, 3):
        approve_checkpoint(root, n)
    return root


def _host_rules(root, tmp_path, monkeypatch, pull, gate=check):
    from product_builder import checkpoint_pulls

    pulls = [pull, *checkpoint_pulls(root)]
    monkeypatch.setenv("QF_HOST_FILE", str(write_host(tmp_path / "host.json", pulls=pulls)))
    return sorted(f.rule for f in gate(read_product_config(root)))


def _architecture(head):
    return pull_request(
        1, head, files=["docs/architecture/x.md"],
        reviews=[review(AGENT, head), decision(head, "bot_decides_all")],
    )  # fmt: skip


def test_on_standard_it_decides_an_architecture_change_from_stage_4(product, tmp_path, monkeypatch):
    head = git_head(_stage_4(product))
    pull = _architecture(head)
    assert _host_rules(product, tmp_path, monkeypatch, pull) == []
    assert "MISSING_PERSON_APPROVAL" not in _host_rules(
        product, tmp_path, monkeypatch, pull, delivery
    )


@pytest.mark.parametrize(
    ("criticality", "modes", "approved"),
    [
        ("high", ALL, True),  # a high product: every red line is the person's
        ("standard", ROUTINE, True),  # only bot_decides_all widens (D136 A)
        ("standard", ALL, False),  # before stage 4: checkpoints 1 to 3 not approved
    ],
)
def test_otherwise_an_architecture_change_stays_the_persons(
    product, tmp_path, monkeypatch, criticality, modes, approved
):
    if approved:
        _stage_4(product, criticality, modes)
    else:
        with_bot(product, modes=modes, criticality=criticality)
    head = git_head(product)
    rules = _host_rules(product, tmp_path, monkeypatch, _architecture(head))
    assert rules == ["APPROVER_BOT_BEYOND_MODE"]


def test_on_standard_the_settings_stay_the_persons(product, tmp_path, monkeypatch):
    head = git_head(_stage_4(product))
    pull = pull_request(
        1, head, files=["quality_framework_config.yaml"],
        reviews=[review(AGENT, head), decision(head, "bot_decides_all")],
    )  # fmt: skip
    assert _host_rules(product, tmp_path, monkeypatch, pull) == ["APPROVER_BOT_BEYOND_MODE"]


def _report(root, *results):
    """The tree's verification report, its software rows with these results."""
    import json

    from tools.read_product_config_tool import read_product_config as config_of
    from tools.write_verification_report_tool import REPORT, report_dir

    ignore = root / ".gitignore"  # as in a product: the kept runs never change the tree
    ignore.write_text((ignore.read_text() if ignore.is_file() else "") + ".qf/\n")
    folder = report_dir(config_of(root))
    folder.mkdir(parents=True, exist_ok=True)
    rows = [{"requirement": f"REQ-{i:04d}", "result": r} for i, r in enumerate(results, 1)]
    (folder / REPORT).write_text(json.dumps({"software": rows}))


@pytest.mark.parametrize(("checkpoint", "counts"), [(3, False), (4, True), (5, False)])
def test_on_standard_it_decides_the_results_but_not_the_release(
    product, tmp_path, monkeypatch, checkpoint, counts
):
    head = git_head(_on_checkpoint_branch(_stage_4(product), checkpoint))
    _report(product, "passed", "sealed")
    pull = pull_request(
        9, head, branch=f"checkpoint/{checkpoint}", files=["docs/notes.md"],
        reviews=[review(AGENT, head), decision(head, "bot_decides_all")],
    )  # fmt: skip
    rules = _host_rules(product, tmp_path, monkeypatch, pull, delivery)
    assert ("MISSING_PERSON_APPROVAL" in rules) is not counts


def test_wider_rights_leave_the_person_what_no_commit_explains():
    from types import SimpleNamespace

    from gates.sup.verify_approver_bot_decisions_gate import red_lines, taken_over
    from tools.classify_pull_request_tool import Weakening

    said = Weakening("t.py (abc1234)", "every check kept", "flaky on CI", True)
    silent = Weakening("t.py", "3 tests", "1 test(s) fewer")
    request = {"condition": 4}

    def pull(*weak, proves=(), reasons=()):
        return SimpleNamespace(reasons=reasons, weakenings=weak, proves=proves, request=request)

    assert red_lines(pull(said, proves=("REQ-0001",)), None, wide=True) == []
    assert red_lines(pull(silent), None, wide=True) == [
        "a test got weaker without a reason its commit names"
    ]
    assert taken_over(pull(said), None) == [
        "a test got weaker",
        "the reviewer agent asks a person (condition 4)",
    ]


def test_a_requirement_not_achieved_stays_the_persons(product, tmp_path, monkeypatch):
    """D148 A: results that show a requirement not met ask for a change of the
    requirements, which is the person's."""
    head = git_head(_on_checkpoint_branch(_stage_4(product), 4))
    _report(product, "passed", "failed")
    pull = pull_request(
        9, head, branch="checkpoint/4", files=["docs/notes.md"],
        reviews=[review(AGENT, head), decision(head, "bot_decides_all")],
    )  # fmt: skip
    assert "MISSING_PERSON_APPROVAL" in _host_rules(product, tmp_path, monkeypatch, pull, delivery)


@pytest.mark.parametrize(("condition", "kept"), [(1, True), (2, True), (3, True), (4, False)])
def test_a_question_of_the_requirements_is_never_the_bots(condition, kept):
    """D148 A: a rating, a meaning or the scope is the person's even with wider rights."""
    from types import SimpleNamespace

    from gates.sup.verify_approver_bot_decisions_gate import red_lines

    asked = SimpleNamespace(reasons=(), weakenings=(), proves=(), request={"condition": condition})
    assert bool(red_lines(asked, None, wide=True)) is kept
