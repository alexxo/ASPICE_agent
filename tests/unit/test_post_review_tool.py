"""tools/post_review_tool.py — the reviewer agent's review, with the checklist in its fixed form."""

import json

import pytest
import yaml
from product_builder import AUTHOR, add_origin, build_product

from tools import post_review_tool
from tools.post_review_tool import CHECKLIST, checklist, main, render, required_items
from tools.read_host_tool import GitHubHost
from tools.read_product_config_tool import read_product_config

WITHOUT_LOGGING = ("correctness", "style", "traceability")
READ = "8c36504" + "0" * 33  # the head the reviewer read
PUSHED = "37c1dc9" + "0" * 33  # a head pushed while it read


def test_the_checklist_reads_back_what_was_rendered():
    assert checklist(render(set())) == {item: True for item in CHECKLIST}
    assert checklist(render({"logging"}, "No end event in lockout.py:12.")) == {
        "correctness": True,
        "style": True,
        "traceability": True,
        "logging": False,
    }


def test_a_body_without_the_checklist_has_none():
    assert checklist("LGTM") is None


def test_text_after_the_checklist_is_not_read_as_an_item():
    body = render(set(), "Findings:\n- [ ] logging is fine")
    assert checklist(body) == {item: True for item in CHECKLIST}


@pytest.mark.parametrize(
    ("files", "items"),
    [
        (["src/auth_service/lockout.py", "docs/requirements/login.md"], CHECKLIST),
        (["docs/requirements/login.md", "docs/diagrams/login.sequence.json"], WITHOUT_LOGGING),
        (["source.md"], WITHOUT_LOGGING),  # a name that only starts like the code folder
    ],
)
def test_logging_is_asked_only_of_a_change_with_code(tmp_path, files, items):
    config = read_product_config(build_product(tmp_path / "product", git=False))
    assert required_items(config, files) == items


def test_the_checklist_holds_the_items_asked_for():
    assert checklist(render(set(), items=WITHOUT_LOGGING)) == dict.fromkeys(WITHOUT_LOGGING, True)


def test_an_approval_with_a_failing_item_is_refused():
    with pytest.raises(SystemExit) as exit_:
        main(["--pull-request", "1", "--decision", "approve", "--failing", "style"])
    assert exit_.value.code == 2


def test_a_request_for_changes_needs_the_items_and_the_findings():
    with pytest.raises(SystemExit):
        main(["--pull-request", "1", "--decision", "request_changes"])


def _record(tmp_path, record=None) -> str:
    path = tmp_path / "review.yaml"
    path.write_text(yaml.safe_dump(record or {"person": "none", "findings": []}))
    return str(path)


def test_without_its_own_token_the_reviewer_posts_nothing(tmp_path, capsys):
    argv = ["--pull-request", "1", "--head", READ, "--decision", "approve"]
    assert main([*argv, "--record", _record(tmp_path)]) == 2
    assert "QF_HOST_TOKEN" in capsys.readouterr().err


def test_an_approval_carries_the_review_record():
    with pytest.raises(SystemExit) as exit_:
        main(["--pull-request", "1", "--decision", "approve"])
    assert exit_.value.code == 2


def test_a_record_that_breaks_review_v1_is_refused(tmp_path, capsys):
    bad = _record(tmp_path, {"person": {"condition": 6, "reason": "risky"}, "findings": []})
    with pytest.raises(SystemExit):
        main(["--pull-request", "1", "--head", READ, "--decision", "approve", "--record", bad])
    assert "review.v1" in capsys.readouterr().err


def test_the_record_travels_as_a_review_block():
    from tools.classify_pull_request_tool import review_record

    record = {"person": {"condition": 2, "reason": "REQ-0014 reads two ways"}, "findings": []}
    body = render(set(), "", CHECKLIST, record)
    assert review_record(body) == (record, None)
    assert checklist(body) == dict.fromkeys(CHECKLIST, True)


def _host(monkeypatch, files, head=READ):
    pull = {"user": {"login": AUTHOR}, "head": {"sha": head}, "merged": False}
    changed = [{"filename": f} for f in files]

    def get(self, path):
        if path.endswith("/pulls/4"):
            return pull
        return changed if "/pulls/4/files" in path else []

    monkeypatch.setattr(GitHubHost, "_get", get)


@pytest.fixture
def reviewed(tmp_path, monkeypatch):
    root = build_product(tmp_path / "product")
    add_origin(root)
    monkeypatch.setenv("QF_HOST_TOKEN", "reviewer-token")
    sent = []

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    def urlopen(request, timeout):
        sent.append(request)
        return Response()

    monkeypatch.setattr(post_review_tool.urllib.request, "urlopen", urlopen)
    return root, sent


@pytest.mark.parametrize(
    ("files", "items"),
    [
        (["src/auth_service/lockout.py"], CHECKLIST),
        (["docs/requirements/login.md"], WITHOUT_LOGGING),
    ],
)
def test_the_review_is_posted_on_the_head_it_read(reviewed, monkeypatch, files, items):
    root, sent = reviewed
    _host(monkeypatch, files)
    argv = ["--root", str(root), "--pull-request", "4", "--head", READ, "--decision", "approve"]
    assert main([*argv, "--record", _record(root.parent)]) == 0
    (request,) = sent
    assert request.full_url.endswith("/repos/acme/login/pulls/4/reviews")
    assert request.get_header("Authorization") == "Bearer reviewer-token"
    payload = json.loads(request.data)
    assert (payload["commit_id"], payload["event"]) == (READ, "APPROVE")
    assert checklist(payload["body"]) == dict.fromkeys(items, True)


def test_an_item_not_asked_for_cannot_fail(reviewed, monkeypatch, tmp_path, capsys):
    root, sent = reviewed
    _host(monkeypatch, ["docs/requirements/login.md"])
    findings = tmp_path / "findings.md"
    findings.write_text("No end event.")
    args = ["--root", str(root), "--pull-request", "4", "--head", READ]
    args += ["--decision", "request_changes"]
    assert main([*args, "--failing", "logging", "--findings", str(findings)]) == 2
    assert "changes no code" in capsys.readouterr().err
    assert sent == []


# ── the head it read (FB-11) and a record too long for one body (FB-16) ────


def test_an_approval_of_a_head_that_moved_on_is_refused(reviewed, monkeypatch, capsys):
    root, sent = reviewed
    _host(monkeypatch, ["docs/requirements/login.md"], head=PUSHED)
    argv = ["--root", str(root), "--pull-request", "4", "--head", READ, "--decision", "approve"]
    assert main([*argv, "--record", _record(root.parent)]) == 3
    assert sent == [] and "moved on while you reviewed" in capsys.readouterr().err


def test_a_request_for_changes_goes_on_the_head_it_read(reviewed, monkeypatch, tmp_path):
    root, sent = reviewed
    _host(monkeypatch, ["docs/requirements/login.md"], head=PUSHED)
    findings = tmp_path / "findings.md"
    findings.write_text("No end event.")
    args = ["--root", str(root), "--pull-request", "4", "--head", READ]
    args += ["--decision", "request_changes", "--failing", "style", "--findings", str(findings)]
    assert main(args) == 0
    assert json.loads(sent[0].data)["commit_id"] == READ


def test_a_short_head_is_refused():
    with pytest.raises(SystemExit):
        main(["--pull-request", "1", "--head", "8c36504", "--decision", "approve"])


def _test(n):
    return {
        "file": "tests/software/test_export.py",
        "test": f"test_{n}",
        "prepares": "x" * 300,
        "does": "Exports it.",
        "checks": "Every row.",
        "not": "The order.",
    }


LONG = {"person": "none", "findings": [], "tests": [_test(n) for n in range(400)]}


def test_a_long_record_continues_in_parts_that_join_again():
    from product_builder import AGENT

    from tools.classify_pull_request_tool import review_record
    from tools.post_review_tool import BODY_LIMIT, split
    from tools.read_host_tool import Note

    body, parts = split(set(), "", CHECKLIST, LONG, READ)
    assert len(body) <= BODY_LIMIT and len(parts) > 1
    assert all(len(p) <= BODY_LIMIT for p in parts)
    notes = [Note(n, AGENT, p, "2026-12-03T10:00:00Z") for n, p in enumerate(parts, 1)]
    joined, why = review_record(body, notes, AGENT)
    assert why is None and joined["tests"] == LONG["tests"]
    assert review_record(body, notes[1:], AGENT)[0] is None  # a part missing
    assert review_record(body, notes, "someone-else")[0] is None  # only its own account
    assert split(set(), "", CHECKLIST, {"person": "none", "findings": []}, READ)[1] == []


def _described(tmp_path, cases):
    prefix = tmp_path / "7-abc1234"
    tests = [
        {
            "file": "st/test_a.py",
            "test": "test_a",
            "prepares": "p",
            "does": "d",
            "checks": "c",
            "not": "nothing obvious",
        }
    ]
    (tmp_path / "7-abc1234.tests.yaml").write_text(yaml.safe_dump(tests))
    (tmp_path / "7-abc1234.cases.yaml").write_text(yaml.safe_dump(cases))
    return str(prefix)


CASES = [
    {"id": "E1", "requirement": "REQ-0001", "criterion": 1, "case": "one", "test": "st/a::t1"},
    {"id": "E2", "requirement": "REQ-0001", "criterion": 2, "case": "two", "test": None},
]


def test_the_record_is_completed_from_the_watchers_files(tmp_path):
    """P2 B: the reviewer writes only the open cases; the tool adds the lists."""
    from tools.post_review_tool import fill

    prefix = _described(tmp_path, CASES)
    record = {"person": "none", "findings": [], "cases": {"E2": "missing"}}
    filled, why = fill(record, prefix)
    assert why == ""
    assert "cases" not in filled and filled["tests"][0]["file"] == "st/test_a.py"
    assert filled["expected"] == [
        {"requirement": "REQ-0001", "criterion": 1, "case": "one", "test": "st/a::t1"},
        {"requirement": "REQ-0001", "criterion": 2, "case": "two", "test": "missing"},
    ]


def test_a_kept_test_can_be_corrected_by_the_reviewer(tmp_path):
    from tools.post_review_tool import fill

    prefix = _described(tmp_path, CASES)
    record = {"person": "none", "findings": [], "cases": {"E1": "st/b::t9", "E2": "st/a::t2"}}
    filled, _ = fill(record, prefix)
    assert [e["test"] for e in filled["expected"]] == ["st/b::t9", "st/a::t2"]


@pytest.mark.parametrize(
    ("given", "said"),
    [({}, "no test given for E2"), ({"E2": "missing", "E9": "x"}, "ids")],
)
def test_a_case_without_a_test_or_an_unknown_id_posts_nothing(tmp_path, given, said):
    from tools.post_review_tool import fill

    prefix = _described(tmp_path, CASES)
    _, why = fill({"person": "none", "findings": [], "cases": given}, prefix)
    assert said in why
