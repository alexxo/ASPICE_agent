"""Post the reviewer agent's review of a pull request, with the checklist in its fixed form.

The reviewer agent posts from its own account — its token in QF_HOST_TOKEN for
its session — never the author's: GitHub forbids approving one's own pull
request, and verify_delivery_reviewed_gate counts only approvals from the accounts in
quality_framework_config.yaml review.agents. The review is given on the head the reviewer read
(--head, the full SHA the watcher names): never on a head pushed while it read
(FB-11, D126), and an approval is refused once the pull request has moved on.
An approval needs every checklist item the pull request asks for checked
(required_items: logging only when it changes code) and the review record
(--record, a review.v1 YAML file): whether the reviewer asks for a person, what
became of every finding, and the tests described for the person's review; it
goes into the body as a ```yaml review block. A request for changes names the
items that fail (--failing) and the findings (--findings, a text file).

Started by the watcher, the reviewer writes only its own part of the record —
person, findings, gaps, summary, and under `cases` the test of each expected
case the watcher left open (`E7: <file>::<test>` or `missing`) — and posts with
--described .qf/reviews/<n>-<sha7>: the tool puts in the watcher's described
tests and stories and its numbered expected cases, each with its test, so the
lists are never copied by hand (P2 B). A case left without a test, or an id
the watcher did not give, posts nothing.

GitHub refuses a body over 65,536 characters. A record too long for one body
keeps its person and findings in the review; its longest lists (tests,
expected, stories, gaps) go, cut into numbered parts, into comments posted on
the pull request just before it, each a ```yaml review_part block
(review_part.v1); the record names them by `parts`, and review_record joins
them again (FB-16, D127).

    python tools/post_review_tool.py --pull-request N --head SHA --decision approve \\
        --record review.yaml [--described .qf/reviews/N-SHA7]
    python tools/post_review_tool.py --pull-request N --head SHA --decision request_changes \\
        --failing correctness --findings findings.md
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

if __package__ in (None, ""):  # run as a script: make the framework's packages importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.read_host_tool import API, HOST_TOKEN, GitHubHost, HostError, repository  # noqa: E402
from tools.read_product_config_tool import (  # noqa: E402
    ConfigError,
    ProductConfig,
    read_product_config,
)

__all__ = [
    "BODY_LIMIT",
    "CHECKLIST",
    "MARK",
    "TooLarge",
    "checklist",
    "fill",
    "render",
    "required_items",
    "split",
]

CHECKLIST = ("correctness", "style", "traceability", "logging")
MARK = "<!-- qf-review-checklist -->"
_ITEM = re.compile(r"^\s*- \[([ xX])\] (\w+)\s*$")
_SHA = re.compile(r"^[0-9a-f]{40}$")
BODY_LIMIT = 60_000  # GitHub refuses a body over 65,536 characters: a margin kept
LISTS = ("tests", "expected", "stories", "gaps")  # what may continue in comments
PART_MARK = "<!-- qf-review-part -->"


class TooLarge(Exception):
    """One entry of the record alone is longer than a body may be."""


def required_items(config: ProductConfig, files) -> tuple[str, ...]:
    """The checklist items a pull request's review answers: every one, but logging
    only when the pull request changes a file under paths.code_dir."""
    code = config.relative(config.code_dir).rstrip("/") + "/"
    if any(f.startswith(code) for f in files):
        return CHECKLIST
    return tuple(item for item in CHECKLIST if item != "logging")


def render(
    failing: set[str],
    findings: str = "",
    items: tuple[str, ...] = CHECKLIST,
    record: dict | None = None,
) -> str:
    """The review body: the checklist, the findings, then the review record."""
    lines = [MARK] + [f"- [{' ' if item in failing else 'x'}] {item}" for item in items]
    text = "\n".join(lines) + "\n"
    if findings.strip():
        text += f"\n{findings.strip()}\n"
    if record is not None:
        import yaml

        dumped = yaml.safe_dump(record, sort_keys=False, allow_unicode=True)
        text += f"\n```yaml review\n{dumped}```\n"
    return text


def split(
    failing: set[str],
    findings: str,
    items: tuple[str, ...],
    record: dict | None,
    head: str,
    limit: int = BODY_LIMIT,
) -> tuple[str, list[str]]:
    """The review's body and the comments, posted before it, that carry the
    lists the body cannot hold: the longest lists first, until the body fits."""
    import yaml

    body = render(failing, findings, items, record)
    if record is None or len(body) <= limit:
        return body, []
    dumped = yaml.safe_dump(record, sort_keys=True, allow_unicode=True)
    parts = hashlib.sha256(f"{head}\n{dumped}".encode()).hexdigest()[:12]
    kept, moved = {**record, "parts": parts}, {}
    for name in sorted(
        (n for n in LISTS if isinstance(record.get(n), list) and record[n]),
        key=lambda n: -len(yaml.safe_dump(record[n], allow_unicode=True)),
    ):
        moved[name] = kept.pop(name)
        body = render(failing, findings, items, kept)
        if len(body) <= limit:
            break
    if len(body) > limit:
        raise TooLarge(
            f"the review is {len(body)} characters without its lists: its findings or "
            f"summary must be shorter than {limit}"
        )
    comments = []
    for name, entries in moved.items():
        chunks = _chunks(entries, lambda chunk, n=name: _part(parts, head, n, 1, 1, chunk), limit)
        comments += [_part(parts, head, name, i, len(chunks), c) for i, c in enumerate(chunks, 1)]
    return body, comments


def _chunks(entries: list, size, limit: int) -> list[list]:
    chunks: list[list] = [[]]
    for entry in entries:
        if chunks[-1] and len(size([*chunks[-1], entry])) > limit:
            chunks.append([])
        chunks[-1].append(entry)
        if len(size(chunks[-1])) > limit:
            raise TooLarge(f"one entry alone is longer than {limit} characters: {str(entry)[:80]}")
    return chunks


def _part(parts: str, head: str, name: str, number: int, of: int, entries: list) -> str:
    import yaml

    block = {"parts": parts, "head": head, "list": name, "part": number, "of": of}
    dumped = yaml.safe_dump({**block, "entries": entries}, sort_keys=False, allow_unicode=True)
    return (
        f"{PART_MARK}\nThe review record of {head[:7]}, continued: `{name}`, part {number} of "
        f"{of}.\n\n```yaml review_part\n{dumped}```\n"
    )


def fill(record: dict, prefix: str) -> tuple[dict, str]:
    """The record completed from the watcher's described files at prefix: its
    tests and stories as they are, and its numbered expected cases with the test
    the watcher kept or the record's `cases` gives. Returns the record and, when
    it cannot be completed, why."""
    import yaml

    record = dict(record)
    given = record.pop("cases", None) or {}
    if not isinstance(given, dict):
        return record, "`cases` maps each case's id to its test (E7: <file>::<test>)."
    for what in ("tests", "stories"):
        found = Path(f"{prefix}.{what}.yaml")
        if found.is_file():
            record[what] = yaml.safe_load(found.read_text()) or []
    numbered = Path(f"{prefix}.cases.yaml")
    if not numbered.is_file():
        return record, (f"no case to give a test to: {numbered} does not exist" if given else "")
    cases = yaml.safe_load(numbered.read_text()) or []
    unknown = sorted(set(given) - {c["id"] for c in cases})
    if unknown:
        return record, f"`cases` names ids {numbered} does not have: {', '.join(unknown)}."
    expected, open_ = [], []
    for case in cases:
        test = given.get(case["id"]) or case.get("test")
        if not test:
            open_.append(case["id"])
            continue
        fields = {k: case[k] for k in ("requirement", "criterion", "case")}
        expected.append({**fields, "test": str(test)})
    if open_:
        return record, (
            f"no test given for {', '.join(open_)}: give each under `cases` "
            "(<file>::<test>, or missing)."
        )
    record["expected"] = expected
    return record, ""


def checklist(body: str) -> dict[str, bool] | None:
    """Each item of the review's checklist and whether it is checked; None
    without the checklist."""
    if MARK not in body:
        return None
    items: dict[str, bool] = {}
    for line in body.split(MARK, 1)[1].splitlines():
        found = _ITEM.match(line)
        if found:
            items[found.group(2)] = found.group(1) != " "
        elif items and line.strip():
            break
    return items


def _post(
    token: str, repo: str, number: int, head: str, event: str, body: str, api: str | None = None
) -> None:
    api = api or os.environ.get("GITHUB_API_URL", API)
    request = urllib.request.Request(
        f"{api.rstrip('/')}/repos/{repo}/pulls/{number}/reviews",
        data=json.dumps({"commit_id": head, "event": event, "body": body}).encode(),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30):
            pass
    except urllib.error.HTTPError as err:
        raise HostError(f"GitHub refused the review: HTTP {err.code}") from err


def _comment(token: str, repo: str, number: int, body: str, api: str | None = None) -> None:
    api = api or os.environ.get("GITHUB_API_URL", API)
    request = urllib.request.Request(
        f"{api.rstrip('/')}/repos/{repo}/issues/{number}/comments",
        data=json.dumps({"body": body}).encode(),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30):
            pass
    except urllib.error.HTTPError as err:
        raise HostError(f"GitHub refused a part of the review record: HTTP {err.code}") from err


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--pull-request", type=int, required=True)
    parser.add_argument(
        "--head",
        required=True,
        help="the full SHA of the head you reviewed, as the watcher names it",
    )
    parser.add_argument("--decision", choices=["approve", "request_changes"], required=True)
    parser.add_argument("--failing", nargs="*", default=[], choices=CHECKLIST)
    parser.add_argument("--findings", type=Path, help="text file with the findings")
    parser.add_argument("--record", type=Path, help="the review record, a review.v1 YAML file")
    parser.add_argument(
        "--described",
        help="the watcher's described files, .qf/reviews/<n>-<sha7>: into the record",
    )
    args = parser.parse_args(argv)
    findings = args.findings.read_text() if args.findings else ""
    if not _SHA.match(args.head):
        parser.error(f"--head {args.head}: the full 40-character SHA of the head you reviewed")
    if args.decision == "approve" and args.failing:
        parser.error("an approval needs every checklist item checked")
    if args.decision == "approve" and not args.record:
        parser.error("an approval carries the review record (--record)")
    record = None
    if args.record:
        import yaml

        from tools.validate_contract_tool import validate

        record = yaml.safe_load(args.record.read_text())
        if args.described and isinstance(record, dict):
            record, why = fill(record, args.described)
            if why:
                parser.error(f"{args.record}: {why}")
        problems = validate(record, "review")
        if problems:
            where = problems[0].path or "the record"
            parser.error(f"{args.record} breaks review.v1 at '{where}': {problems[0].message}")
    if args.decision == "request_changes" and not (args.failing and findings.strip()):
        parser.error("a request for changes names the failing items and the findings")
    token = os.environ.get(HOST_TOKEN)
    if not token:
        print(f"No {HOST_TOKEN}: set it to the reviewer agent's own token.", file=sys.stderr)
        return 2
    try:
        config = read_product_config(args.root)
    except ConfigError as err:
        print(err, file=sys.stderr)
        return 2
    try:
        repo = repository(args.root)
        host = GitHubHost(token, os.environ.get("GITHUB_API_URL", API))
        pull = host.pull_request(repo, args.pull_request)
        if pull is None:
            print(f"No pull request {args.pull_request} in {repo}.", file=sys.stderr)
            return 2
        items = required_items(config, pull.files)
        extra = sorted(set(args.failing) - set(items))
        if extra:
            print(
                f"{', '.join(extra)}: not asked of {repo}#{pull.number}, which changes no code.",
                file=sys.stderr,
            )
            return 2
        if args.decision == "approve" and pull.head != args.head:
            print(
                f"{repo}#{pull.number} moved on while you reviewed: you read {args.head[:7]}, "
                f"its head is now {pull.head[:7]}. Nothing was posted: an approval covers only "
                "the code it read, and the new head gets a review of its own.",
                file=sys.stderr,
            )
            return 3
        event = "APPROVE" if args.decision == "approve" else "REQUEST_CHANGES"
        try:
            body, parts = split(set(args.failing), findings, items, record, args.head)
        except TooLarge as err:
            print(f"Nothing was posted: {err}.", file=sys.stderr)
            return 2
        for part in parts:
            _comment(token, repo, pull.number, part)
        _post(token, repo, pull.number, args.head, event, body)
    except HostError as err:
        print(err, file=sys.stderr)
        return 2
    more = f", its record continued in {len(parts)} comment(s)" if parts else ""
    print(f"{args.decision} posted on {repo}#{pull.number} at {args.head[:7]}{more}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
