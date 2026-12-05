"""The orchestrator's launcher: a fresh session after each merged pull request."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest
import yaml
from product_builder import QF, commit_all

from tools.run_orchestrator_session_tool import (
    MARKER,
    SETTING,
    STARTED,
    RestartError,
    main,
    request_done,
    request_restart,
    run,
)
from tools.start_session_tool import SessionError


def _product(tmp_path: Path, command: str | None = "claude {prompt}") -> Path:
    root = tmp_path / "Create_00_Input_excel"
    root.mkdir()
    (root / "quality_framework_config.yaml").write_text(yaml.safe_dump(QF), encoding="utf-8")
    if command is not None:
        (root / ".env").write_text(f"{SETTING}={command}\n", encoding="utf-8")
    commit_all(root, "start")
    return root


def _merge(root: Path, number: int) -> int:
    commit_all(root, f"Merge pull request #{number} from team/feature")
    done = subprocess.run(
        ["git", "-C", str(root), "log", "-1", "--format=%ct"], capture_output=True, text=True
    )
    return int(done.stdout)


def _feature_document(root: Path, when: int) -> Path:
    doc = root / ".qf" / "tasks" / "requirements.md"
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text("next step: stage 3\n", encoding="utf-8")
    os.utime(doc, (when, when))
    return doc


def test_a_restart_after_the_merge_and_an_updated_feature_document_writes_the_marker(tmp_path):
    root = _product(tmp_path)
    merged = _merge(root, 12)
    _feature_document(root, merged + 60)
    assert request_restart(root, 12) == []
    assert (root / MARKER).read_text(encoding="utf-8") == "pull_request: 12\n"


def test_a_feature_document_older_than_the_merge_writes_no_marker(tmp_path):
    root = _product(tmp_path)
    merged = _merge(root, 12)
    _feature_document(root, merged - 3600)
    findings = request_restart(root, 12)
    assert [f.rule for f in findings] == ["STATE_DOCUMENT_NOT_UPDATED"]
    assert findings[0].file == ".qf/tasks/requirements.md"
    assert not (root / MARKER).exists()


def test_without_a_feature_document_the_tools_say_where_the_product_stands(tmp_path):
    root = _product(tmp_path)
    _merge(root, 3)
    assert request_restart(root, 3) == []
    assert (root / MARKER).is_file()


def test_a_pull_request_not_merged_into_the_branch_cannot_ask_for_a_restart(tmp_path):
    root = _product(tmp_path)
    _merge(root, 12)
    with pytest.raises(RestartError, match="#13 is not merged"):
        request_restart(root, 13)
    assert not (root / MARKER).exists()
    assert main(["--request-restart", "--pull-request", "13", "--root", str(root)]) == 2


def test_the_request_prints_its_findings_and_exits_1(tmp_path, capsys):
    root = _product(tmp_path)
    merged = _merge(root, 12)
    _feature_document(root, merged - 3600)
    assert main(["--request-restart", "--pull-request", "12", "--root", str(root)]) == 1
    assert json.loads(capsys.readouterr().out)["findings"][0]["rule"] == (
        "STATE_DOCUMENT_NOT_UPDATED"
    )


class FakeSession:
    """A session that runs a few polls and, as its last action, may ask for a restart."""

    def __init__(self, root: Path, asks: bool):
        self.root, self.asks, self.polls, self.code, self.stopped = root, asks, 0, None, False

    def poll(self):
        self.polls += 1
        if self.code is None and self.polls == 3:
            if self.asks:
                (self.root / MARKER).parent.mkdir(parents=True, exist_ok=True)
                (self.root / MARKER).write_text("pull_request: 7\n", encoding="utf-8")
            else:
                self.code = 0
        return self.code

    def terminate(self):
        self.stopped, self.code = True, -15

    def wait(self, timeout=None):
        return self.code

    def kill(self):
        self.code = -9


def _launch(root, sessions, keys, env=None, stopping=lambda: False):
    started, notes, lines = [], [], []

    def start(argv, cwd, env):
        started.append((argv, cwd, env))
        return sessions[len(started) - 1]

    code = run(
        root,
        env=env or {},
        start=start,
        notify=notes.append,
        key_pressed=lambda seconds: keys.pop(0),
        sleep=lambda seconds: None,
        out=lines.append,
        stopping=stopping,
    )
    return code, started, notes, lines


def test_a_merged_pull_request_ends_the_session_and_starts_a_fresh_one(tmp_path):
    root = _product(tmp_path)
    first, second = FakeSession(root, asks=True), FakeSession(root, asks=False)
    code, started, notes, lines = _launch(root, [first, second], keys=[False])
    assert code == 0 and len(started) == 2
    assert first.stopped and not second.stopped
    assert started[0][0] == ["claude", "Follow .framework/agent/run_aspice_agent.md."]
    assert notes == ["Create_00_Input_excel: PR #7 merged, a fresh session starts in 15 s"]
    assert lines == ["PR #7 merged. A fresh session starts in 15 s. Press any key to stay."]
    assert not (root / MARKER).exists()


def test_a_key_in_the_countdown_keeps_the_ended_session_and_starts_none(tmp_path):
    root = _product(tmp_path)
    code, started, _, lines = _launch(root, [FakeSession(root, asks=True)], keys=[True])
    assert code == 0 and len(started) == 1
    assert lines[-1].startswith("Staying: no new session.")


def test_a_session_the_person_ends_stops_the_launcher(tmp_path):
    root = _product(tmp_path)
    (root / MARKER).parent.mkdir(parents=True)
    (root / MARKER).write_text("pull_request: 1\n", encoding="utf-8")  # an old one
    code, started, notes, _ = _launch(root, [FakeSession(root, asks=False)], keys=[])
    assert code == 0 and len(started) == 1 and notes == []


class RunningSession(FakeSession):
    """A session that runs until it is ended."""

    def poll(self):
        self.polls += 1
        return self.code


def test_a_stop_signal_ends_the_session_and_starts_no_new_one(tmp_path):
    """D120: the end-of-day script stops the launcher; the session is kept for resume."""
    root = _product(tmp_path)
    session = RunningSession(root, asks=False)
    code, started, notes, lines = _launch(
        root, [session], keys=[], stopping=lambda: session.polls >= 2
    )
    assert code == 0 and len(started) == 1 and session.stopped and notes == []
    assert lines == [
        "Stop signal: the session ended and no new one starts. Resume it with your agent."
    ]


def test_a_stop_signal_in_the_countdown_starts_no_fresh_session(tmp_path):
    root = _product(tmp_path)
    first = FakeSession(root, asks=True)
    code, started, _, lines = _launch(root, [first], keys=[False], stopping=lambda: first.stopped)
    assert code == 0 and len(started) == 1
    assert lines[-1].startswith("Stop signal:")
    assert not (root / MARKER).exists()


@pytest.mark.parametrize("found", ["wp_publisher", "started-by-hand"])
def test_the_session_carries_its_own_product_label_whatever_the_profile_says(tmp_path, found):
    root = _product(tmp_path)
    profile = {"OTEL_RESOURCE_ATTRIBUTES": f"qf.scope=product,qf.product={found}"}
    _, started, _, _ = _launch(root, [FakeSession(root, asks=False)], keys=[], env=profile)
    assert started[0][2]["OTEL_RESOURCE_ATTRIBUTES"] == (
        "qf.scope=product,qf.product=Create_00_Input_excel"
    )


def test_without_the_setting_the_launcher_names_it(tmp_path):
    root = _product(tmp_path, command=None)
    with pytest.raises(SessionError, match=SETTING):
        run(root, env={}, start=None)


def test_a_command_without_the_prompt_is_refused(tmp_path):
    root = _product(tmp_path, command="claude")
    with pytest.raises(SessionError, match="no {prompt}"):
        run(root, env={}, start=None)


# ── a fresh session after a task or a stage (D132 B) ───────────────────────


def _started(root: Path, when: int) -> None:
    (root / STARTED).parent.mkdir(parents=True, exist_ok=True)
    (root / STARTED).write_text(f"{when}\n", encoding="utf-8")
    os.utime(root / STARTED, (when, when))


def test_a_finished_task_with_an_updated_document_asks_for_a_fresh_session(tmp_path):
    root = _product(tmp_path)
    _started(root, 1_000_000)
    _feature_document(root, 1_000_060)
    assert request_done(root, "unit tests of\nreader") == []
    assert (root / MARKER).read_text(encoding="utf-8") == "done: unit tests of reader\n"


def test_a_document_not_updated_in_this_session_writes_no_marker(tmp_path):
    root = _product(tmp_path)
    _feature_document(root, 1_000_000)
    _started(root, 1_000_060)
    assert [f.rule for f in request_done(root, "a task")] == ["STATE_DOCUMENT_NOT_UPDATED"]
    assert not (root / MARKER).exists()


def test_a_session_the_launcher_did_not_start_cannot_ask(tmp_path):
    root = _product(tmp_path)
    with pytest.raises(RestartError, match="not started by the launcher"):
        request_done(root, "a task")
    assert main(["--request-restart", "--root", str(root)]) == 2


def test_the_launcher_marks_the_start_and_names_what_was_done(tmp_path):
    root = _product(tmp_path)

    class Done(FakeSession):
        def poll(self):
            assert (self.root / STARTED).is_file()
            if self.polls == 2 and self.asks:
                (self.root / MARKER).parent.mkdir(parents=True, exist_ok=True)
                (self.root / MARKER).write_text("done: stage 5 recorded\n", encoding="utf-8")
                self.asks = False
            return super().poll()

    first, second = Done(root, asks=True), FakeSession(root, asks=False)
    code, started, notes, lines = _launch(root, [first, second], keys=[False])
    assert code == 0 and len(started) == 2
    assert lines == [
        "Done: stage 5 recorded. A fresh session starts in 15 s. Press any key to stay."
    ]
    assert notes == [
        "Create_00_Input_excel: Done: stage 5 recorded, a fresh session starts in 15 s"
    ]
