"""tools/report_test_time_tool.py — every CI run tells the test time (D137-D140)."""

import json

from tools.report_test_time_tool import KEEP, Suite, line, main, report

JUNIT = """<testsuite>
<testcase classname="t" name="test_a" time="0.2"/>
<testcase classname="t" name="test_b" time="1.5"/>
<testcase classname="t" name="test_c" time="0.9"/>
<testcase classname="t" name="test_d" time="0.4"/>
</testsuite>"""


def test_the_line_names_time_budget_median_and_slowest(tmp_path):
    junit = tmp_path / "junit.xml"
    junit.write_text(JUNIT)
    said = line(Suite("unit", 45, 120, (junit,)), {"unit": [38, 40, 50]})
    assert said == (
        "test time: unit 45 s of 120 s (median 40 s of 3 runs, +12 %); "
        "slowest: test_b 1.5 s, test_c 0.9 s, test_d 0.4 s"
    )


def test_without_history_it_says_so():
    assert line(Suite("suite", 297, 420), {}) == (
        "test time: suite 297 s of 420 s (no earlier runs kept yet)"
    )


def test_a_selected_run_is_shown_but_never_recorded(tmp_path):
    history = tmp_path / "times.json"
    shown = []
    report([Suite("unit", 5, 120, full=False)], history, True, shown.append)
    assert shown == ["test time: unit 5 s of 120 s (selected tests only)"]
    assert json.loads(history.read_text()) == {}


def test_record_keeps_the_latest_runs_and_the_summary_page(tmp_path, monkeypatch):
    history = tmp_path / "times.json"
    history.write_text(json.dumps({"suite": list(range(1, KEEP + 1))}))
    page = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(page))
    assert main(["--name", "suite", "--seconds", "300", "--history", str(history), "--record"]) == 0
    kept = json.loads(history.read_text())["suite"]
    assert len(kept) == KEEP and kept[-1] == 300 and kept[0] == 2
    assert page.read_text().startswith("## Test time\n\n- suite 300 s (median")
