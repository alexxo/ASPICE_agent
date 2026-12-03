"""gates/swe/verify_test_first_gate.py — tests first, red on their commit, unchanged with code."""

import re

import pytest
from product_builder import (
    build_python_product,
    commit_all,
    unit_path,
    write_all_code,
    write_all_tests_and_stubs,
    write_code,
    write_stub,
    write_unit_test,
)

from gates.swe.verify_test_first_gate import GATE, check
from tools.read_product_config_tool import read_product_config


@pytest.fixture(autouse=True)
def _no_ci_base(monkeypatch):
    monkeypatch.delenv("QF_BASE", raising=False)


def _rules(root, base=None):
    return sorted(f.rule for f in check(read_product_config(root), base=base))


def _red(tmp_path):
    """Stage 5 done: every unit's stub and test in one test-only commit."""
    root = build_python_product(tmp_path)
    write_all_tests_and_stubs(root)
    commit_all(root, "test: units of every component")
    return root


def test_gate_name_follows_the_convention():
    assert GATE == "verify_test_first_gate"


def test_before_any_test_every_unit_is_missing_its_stub_and_test(tmp_path):
    rules = _rules(build_python_product(tmp_path))
    assert set(rules) == {"MISSING_STUB", "MISSING_UNIT_TEST"}
    assert len(rules) == 8  # four units


def test_a_red_test_only_commit_passes(tmp_path):
    assert _rules(_red(tmp_path)) == []


def test_code_after_its_tests_passes(tmp_path):
    root = _red(tmp_path)
    write_all_code(root)
    commit_all(root, "feat: the units")
    assert _rules(root) == []


def test_a_test_that_passes_against_its_stub_is_reported(tmp_path):
    root = build_python_product(tmp_path)
    write_all_tests_and_stubs(root)
    write_unit_test(root, "auth-service", "count-failures", assertion="run(1) == 0")
    commit_all(root, "test: units")
    assert _rules(root) == ["TEST_NOT_FAILING"]


def test_an_error_on_a_stub_counts_as_red(tmp_path):
    root = build_python_product(tmp_path)
    write_all_tests_and_stubs(root)
    write_unit_test(root, "auth-service", "count-failures", assertion="run(1).bit_count() == 9")
    (root / "src" / "auth_service" / "count_failures.py").write_text(
        "# @unit[count-failures]\n\n\ndef run(value):\n    return None\n"
    )
    commit_all(root, "test: units")
    assert _rules(root) == []


def test_tests_that_do_not_run_are_reported(tmp_path):
    root = build_python_product(tmp_path)
    write_all_tests_and_stubs(root)
    plan_file = root / "docs" / "verification-plan.md"
    plan_file.write_text(plan_file.read_text().replace("build/unit.xml", "build/nowhere.xml", 1))
    commit_all(root, "test: units")
    assert "RED_RUN_WITHOUT_RESULTS" in _rules(root)


def test_code_committed_before_its_test_is_reported(tmp_path):
    root = build_python_product(tmp_path)
    write_code(root, "auth-service", "count-failures")
    commit_all(root, "feat: count failures first")
    write_all_tests_and_stubs(root)
    write_code(root, "auth-service", "count-failures")  # keep the real code, not a stub
    commit_all(root, "test: units")
    assert "CODE_BEFORE_TEST" in _rules(root)


def test_a_test_commit_that_changes_code_is_reported(tmp_path):
    root = _red(tmp_path)
    write_all_code(root)
    commit_all(root, "feat: the units")
    write_code(root, "web-app", "signin-form", sdoc="REQ-0049")
    write_unit_test(root, "web-app", "signin-form", assertion="run(2) == 3")
    commit_all(root, "test and code together")
    assert _rules(root) == ["TEST_CHANGED_WITH_CODE"]


def test_new_tests_with_changed_code_are_reported(tmp_path):
    root = _red(tmp_path)
    write_all_code(root)
    commit_all(root, "feat: the units")
    write_code(root, "web-app", "signin-form", sdoc="REQ-0049")
    write_unit_test(root, "web-app", "signin-form-extra")
    commit_all(root, "a new test with a code change")
    assert "CODE_IN_TEST_COMMIT" in _rules(root)


def test_a_weakened_test_alone_must_still_be_red(tmp_path):
    root = _red(tmp_path)
    write_all_code(root)
    commit_all(root, "feat: the units")
    write_unit_test(root, "auth-service", "open-session", assertion="run(1) is not None")
    commit_all(root, "test: loosen open-session")
    assert _rules(root) == ["TEST_NOT_FAILING"]


def test_an_uncommitted_test_is_reported(tmp_path):
    root = _red(tmp_path)
    write_unit_test(root, "auth-service", "count-failures", assertion="run(2) == 3")
    assert _rules(root) == ["TEST_NOT_COMMITTED"]


def test_commits_already_on_main_are_not_read_again(tmp_path):
    root = build_python_product(tmp_path, branch=None)
    write_code(root, "auth-service", "count-failures")
    commit_all(root, "legacy code on main")
    write_all_tests_and_stubs(root)
    write_code(root, "auth-service", "count-failures")
    commit_all(root, "legacy tests on main")
    assert _rules(root) == []  # on main, the range is empty


def test_an_explicit_base_sets_the_range(tmp_path):
    root = build_python_product(tmp_path, branch=None)
    write_stub(root, "web-app", "signin-form")
    write_code(root, "web-app", "signin-form")
    commit_all(root, "code first")
    first = _rules(root, base="HEAD~1")
    assert "CODE_BEFORE_TEST" in first


def test_outside_git_the_order_cannot_be_shown(tmp_path):
    root = _red(tmp_path)
    import shutil

    shutil.rmtree(root / ".git")
    assert _rules(root) == ["NOT_A_GIT_REPOSITORY"]


def test_a_commits_red_run_is_kept_and_not_run_again(tmp_path):
    root = _red(tmp_path)
    assert _rules(root) == []
    kept = list((root / ".qf" / "runs").glob("commit-*/suites-unit.json"))
    assert len(kept) == 1
    run_dir = kept[0].parent / "suites-unit" / "results"
    for result in run_dir.iterdir():  # what was kept now says every test passed
        result.write_text(re.sub(r"<failure.*?</failure>", "", result.read_text(), flags=re.S))
    assert _rules(root) == ["TEST_NOT_FAILING"] * 6  # read from what was kept


def test_a_test_fixed_in_a_later_test_only_commit_is_judged_as_fixed(tmp_path):
    root = build_python_product(tmp_path)
    write_all_tests_and_stubs(root)
    write_unit_test(root, "auth-service", "count-failures", assertion="run(1) == 0")
    commit_all(root, "test: units, one passing on its stub")
    assert _rules(root) == ["TEST_NOT_FAILING"]
    write_unit_test(root, "auth-service", "count-failures")
    commit_all(root, "test: count-failures fixed")
    assert _rules(root) == []


def _add_test(root, body):
    """A second test in count-failures' test file, after its code exists."""
    path = root / unit_path("auth-service", "count-failures", test=True)
    path.write_text(
        path.read_text() + f"\n\n# the reviewer's finding 1\ndef test_more():\n    {body}\n"
    )


def test_a_new_test_in_a_built_units_file_is_judged_alone(tmp_path):
    """FB-51: the file's other tests pass on the code they already have."""
    root = _red(tmp_path)
    write_all_code(root)
    commit_all(root, "feat: the units")
    _add_test(root, "assert run(2) == 4")
    commit_all(root, "test: a reviewer's finding on count-failures")
    assert _rules(root) == []


def test_a_new_test_passing_on_the_built_code_guards_it(tmp_path):
    """FB-81: a reviewer's missing case of behaviour the code already has."""
    root = _red(tmp_path)
    write_all_code(root)
    commit_all(root, "feat: the units")
    path = root / unit_path("auth-service", "count-failures", test=True)
    path.write_text(path.read_text().replace("import run\n", "import run\n\nTWO = 2\n"))
    _add_test(root, "assert run(TWO) == 3")
    commit_all(root, "test: a missing case of the built count-failures")
    assert _rules(root) == []


def test_a_new_test_passing_before_its_unit_is_built_is_reported(tmp_path):
    root = _red(tmp_path)
    _add_test(root, "assert run(2) == 0")  # the stub's default
    commit_all(root, "test: a test that passes on the stub")
    write_all_code(root)
    commit_all(root, "feat: the units")
    findings = check(read_product_config(root))
    assert [f.rule for f in findings] == ["TEST_NOT_FAILING"]
    assert "test_more passes" in findings[0].message


def test_a_test_file_that_cannot_be_collected_is_red(tmp_path):
    """FB-81: a name the design adds to a built unit is not there yet."""
    root = _red(tmp_path)
    write_all_code(root)
    commit_all(root, "feat: the units")
    path = root / unit_path("auth-service", "count-failures", test=True)
    path.write_text(path.read_text().replace("import run\n", "import LIMIT, run\n"))
    _add_test(root, "assert run(LIMIT) == 6")
    commit_all(root, "test: a name the change request adds")
    assert _rules(root) == []


def test_a_test_is_judged_at_its_own_commit_when_a_later_one_changes_the_file(tmp_path):
    root = _red(tmp_path)
    write_all_code(root)
    commit_all(root, "feat: the units")
    write_unit_test(root, "auth-service", "count-failures", assertion="run(1) is not None")
    commit_all(root, "test: loosen count-failures")  # passes: reported at this commit
    path = root / unit_path("auth-service", "count-failures", test=True)
    path.write_text(path.read_text() + "\n\ndef test_last():\n    assert run(3) == 0\n")
    commit_all(root, "test: one more, red")
    assert _rules(root) == ["TEST_NOT_FAILING"]


def _built(tmp_path):
    """Stage 6 done, and count-failures' test file holds a second test."""
    root = _red(tmp_path)
    _add_test(root, "assert run(2) == 3")  # red on the stub, green on the code
    commit_all(root, "test: a second test")
    write_all_code(root)
    commit_all(root, "feat: the units")
    return root, root / unit_path("auth-service", "count-failures", test=True)


def test_a_changed_helper_before_the_tests_needs_a_failing_test(tmp_path):
    root, path = _built(tmp_path)
    path.write_text(path.read_text().replace("import run\n", "import run\n\nLIMIT = 5\n"))
    commit_all(root, "test: a helper for the tests")
    findings = check(read_product_config(root))
    assert [f.rule for f in findings] == ["TEST_NOT_FAILING"]
    assert "before its tests" in findings[0].message


def test_a_changed_helper_named_openly_may_pass(tmp_path):
    """FB-9: a fixture made faster keeps every check; the commit says so, a person sees it."""
    root, path = _built(tmp_path)
    path.write_text(path.read_text().replace("import run\n", "import run\n\nLIMIT = 5\n"))
    name = path.relative_to(root).as_posix()
    commit_all(root, f"test: a faster fixture\n\nChanges-fixture: {name} — the time budget")
    assert _rules(root) == []


def test_a_finding_on_a_changed_helper_names_the_open_way(tmp_path):
    root, path = _built(tmp_path)
    path.write_text(path.read_text().replace("import run\n", "import run\n\nLIMIT = 5\n"))
    commit_all(root, "test: a helper for the tests")
    (finding,) = check(read_product_config(root))
    assert f"Changes-fixture: {path.relative_to(root).as_posix()} — <reason>" in finding.message


def test_a_changed_helper_with_a_failing_test_judges_that_test_alone(tmp_path):
    """FB-52: a double follows a changed interface; the other tests pass on the built unit."""
    root, path = _built(tmp_path)
    text = path.read_text().replace("import run\n", "import run\n\nLIMIT = 5\n")
    path.write_text(text.replace("run(2) == 3", "run(2) == LIMIT"))
    commit_all(root, "test: a reviewer's finding on count-failures")
    assert _rules(root) == []


def test_a_changed_docstring_or_comment_judges_no_test(tmp_path):
    """FB-52: the tester's assumptions live in docstrings."""
    root, path = _built(tmp_path)
    text = path.read_text().replace("from ", '"""D8: a new assumption."""\nfrom ', 1)
    text = text.replace("finding 1", "finding 1, reworded")
    path.write_text(text.replace("    assert run(1)", '    """D9: another."""\n    assert run(1)'))
    commit_all(root, "test: the assumptions of D8 and D9")
    assert _rules(root) == []


def test_a_renamed_test_does_not_mark_its_neighbour(tmp_path):
    """FB-52: the old name is no boundary in the new file."""
    root, path = _built(tmp_path)
    text = path.read_text().replace("def test_count_failures():\n    assert run(1) == 2", "")
    path.write_text(text + "\n\ndef test_renamed():\n    assert run(1) == 3\n")
    commit_all(root, "test: a renamed criterion")
    assert _rules(root) == []
    text = path.read_text()
    path.write_text(text.replace("def test_more", "def test_more_renamed"))
    commit_all(root, "test: only a name changed")
    findings = check(read_product_config(root))
    assert [f.rule for f in findings] == ["TEST_NOT_FAILING"]
    assert "test_more_renamed is new" in findings[0].message


def test_a_test_renamed_later_still_bounds_its_neighbour_where_it_was_added(tmp_path):
    """FB-66: at an older commit the test still has its old name; its lines are its own."""
    root, path = _built(tmp_path)
    path.write_text(path.read_text() + "\n\ndef test_last():\n    assert run(3) == 0\n")
    commit_all(root, "test: one more, red on the built code")
    path.write_text(path.read_text().replace("def test_last", "def test_last_renamed"))
    commit_all(root, "test: its honest name")
    assert _rules(root) == []


@pytest.mark.parametrize(
    "changed",
    [
        "def test_more():\n    assert (\n        run(2) == 3\n    )",  # the stack's format fix
        "def test_more():\n    assert run(2) == 3.0",  # a value renamed by the design
        "def test_more():\n    assert run(2) == 3\n    assert run(5) == 6",  # a case added
    ],
)
def test_a_changed_test_of_a_built_unit_that_keeps_its_checks_may_pass(tmp_path, changed):
    """FB-85: the code is built and right, so the changed test cannot fail."""
    root, path = _built(tmp_path)
    path.write_text(path.read_text().replace("def test_more():\n    assert run(2) == 3", changed))
    commit_all(root, "test: what the coder reported on count-failures")
    assert _rules(root) == []


def test_a_changed_test_of_a_built_unit_that_changes_a_check_is_reported(tmp_path):
    root, path = _built(tmp_path)
    path.write_text(path.read_text().replace("assert run(2) == 3", "assert run(2) > 0"))
    commit_all(root, "test: loosen the second test")
    path.write_text(
        path.read_text().replace("assert run(2) > 0", "assert (\n        run(2) > 0\n    )")
    )
    commit_all(root, "test: format it")  # judged here, against its first version
    findings = check(read_product_config(root))
    assert [f.rule for f in findings] == ["TEST_NOT_FAILING"]
    assert "dropped or changed a check" in findings[0].message


def test_a_removed_test_judges_no_test(tmp_path):
    root, path = _built(tmp_path)
    first = "def test_count_failures():\n    assert run(1) == 2"
    path.write_text(path.read_text().replace(first, ""))
    commit_all(root, "test: a criterion withdrawn")
    assert _rules(root) == []


def test_a_changed_test_that_keeps_its_checks_may_pass_where_a_test_is_removed(tmp_path):
    """FB-95: a retired criterion's test goes, and a double shared with the rest changes it."""
    root, path = _built(tmp_path)
    first = "def test_count_failures():\n    assert run(1) == 2"
    text = path.read_text().replace(first, "")
    path.write_text(text.replace("assert run(2) == 3", "assert (\n        run(2) == 3\n    )"))
    commit_all(root, "test: a criterion withdrawn, the rest follows")
    assert _rules(root) == []


def test_a_new_test_passing_where_a_test_is_removed_is_reported(tmp_path):
    """FB-81: it may be the removed one renamed or replaced, no new case."""
    root, path = _built(tmp_path)
    first = "def test_count_failures():\n    assert run(1) == 2"
    path.write_text(path.read_text().replace(first, "def test_replaced():\n    assert run(1) > 0"))
    commit_all(root, "test: a criterion replaced")
    findings = check(read_product_config(root))
    assert [f.rule for f in findings] == ["TEST_NOT_FAILING"]
    assert "test_replaced is new" in findings[0].message


def test_a_check_dropped_openly_may_pass(tmp_path):
    """FB-96: a retired behaviour made the check wrong; the commit says so."""
    root, path = _built(tmp_path)
    path.write_text(path.read_text().replace("    assert run(2) == 3\n", "    assert run(2)\n"))
    commit_all(root, "test: the retired case goes\n\nDrops-check: test_more — D16 retired it")
    assert _rules(root) == []


def test_a_check_dropped_without_saying_so_is_reported(tmp_path):
    root, path = _built(tmp_path)
    path.write_text(path.read_text().replace("    assert run(2) == 3\n", "    assert run(2)\n"))
    commit_all(root, "test: the retired case goes")
    findings = check(read_product_config(root))
    assert [f.rule for f in findings] == ["TEST_NOT_FAILING"]
    assert "Drops-check: test_more" in findings[0].message


TWO_CHECKS = "def test_more():\n    assert run(2) == 3\n    assert run(4) == 5"


def _removed_then_added_again(tmp_path, message):
    """test_more gets a second check, goes, and comes back as test_back with the first."""
    root, path = _built(tmp_path)
    path.write_text(
        path.read_text().replace("def test_more():\n    assert run(2) == 3", TWO_CHECKS)
    )
    commit_all(root, "test: two checks")
    path.write_text(path.read_text().replace(TWO_CHECKS, ""))
    commit_all(root, "test: a criterion withdrawn")
    path.write_text(path.read_text() + "\n\ndef test_back():\n    assert run(2) == 3\n")
    commit_all(root, message)
    return root


def test_a_test_removed_then_added_again_with_fewer_checks_is_reported(tmp_path):
    """FB-96: two commits loosen a test as one would."""
    root = _removed_then_added_again(tmp_path, "test: a missing case")
    findings = check(read_product_config(root))
    assert [f.rule for f in findings] == ["TEST_NOT_FAILING"]
    assert "test_back is new" in findings[0].message and "test_more" in findings[0].message


def test_a_test_added_again_with_its_drop_named_may_pass(tmp_path):
    message = "test: the first case back\n\nDrops-check: test_back — the second is retired"
    assert _rules(_removed_then_added_again(tmp_path, message)) == []


def test_an_integration_test_changed_with_code_is_reported(tmp_path):
    from product_builder import (
        write_all_integration_tests,
        write_component_test,
        write_events_code,
    )

    root = _red(tmp_path)
    write_all_code(root)
    commit_all(root, "feat: units")
    write_all_integration_tests(root)
    commit_all(root, "test: components and flows")
    assert _rules(root) == []  # a test-only commit of integration tests needs no red run
    write_events_code(root)
    write_component_test(root, "web-app", assertion="run(1) is not None")
    commit_all(root, "feat: events, and a loosened component test")
    assert _rules(root) == ["TEST_CHANGED_WITH_CODE"]


def test_a_software_test_changed_with_code_is_reported(tmp_path):
    from product_builder import write_all_software_tests, write_e2e_test, write_events_code

    root = _red(tmp_path)
    write_all_code(root)
    commit_all(root, "feat: units")
    write_all_software_tests(root)
    commit_all(root, "test: requirements")
    assert _rules(root) == []  # a test-only commit of software tests needs no red run
    write_events_code(root)
    write_e2e_test(root, assertion="run(1) is not None")
    commit_all(root, "feat: events, and a loosened end-to-end test")
    assert _rules(root) == ["TEST_CHANGED_WITH_CODE"]


def test_an_uncommitted_software_test_is_reported(tmp_path):
    from product_builder import E2E_TEST, write_e2e_test, write_software_plan

    root = _red(tmp_path)
    write_software_plan(root)  # the plan's software section says which files are its tests
    commit_all(root, "docs: the software-level plan")
    write_e2e_test(root)
    findings = check(read_product_config(root))
    assert [(f.rule, f.file) for f in findings] == [("TEST_NOT_COMMITTED", E2E_TEST)]


def _install(root, command):
    """The stack's package_manager row installs with command."""
    import yaml

    stack_file = root / "docs" / "architecture" / "stack.yaml"
    stack = yaml.safe_load(stack_file.read_text())
    rows = [r for r in stack["areas"] if r["area"] != "package_manager"]
    rows.append({"area": "package_manager", "tool": "pip", "version": "24.0", "run": command})
    stack["areas"] = rows
    stack_file.write_text(yaml.safe_dump(stack, sort_keys=False))
    commit_all(root, "build: install the dependencies")


def test_the_red_run_installs_with_the_package_manager_first(tmp_path):
    """FB-14: the red run's checkout is fresh; what the suite runs is installed there."""
    root = build_python_product(tmp_path)
    plan_file = root / "docs" / "verification-plan.md"
    needs = plan_file.read_text().replace(
        " -m pytest -q", " -m pytest -q --rootdir=. -c installed.ini", 1
    )
    plan_file.write_text(needs)  # the suite runs only where the install wrote its file
    _install(root, "printf '[pytest]\\n' > installed.ini")
    write_all_tests_and_stubs(root)
    commit_all(root, "test: units")
    assert _rules(root) == []


def test_a_failed_install_is_a_red_run_without_results(tmp_path):
    root = build_python_product(tmp_path)
    _install(root, "echo no network; exit 3")
    write_all_tests_and_stubs(root)
    commit_all(root, "test: units")
    findings = check(read_product_config(root))
    assert {f.rule for f in findings} == {"RED_RUN_WITHOUT_RESULTS"}
    assert (
        "exited 3" in findings[0].message and "the install (echo no network" in findings[0].message
    )
