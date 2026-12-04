"""tools/run_stack_commands_tool.py — declared commands run once per tree."""

import shlex
import sys

from product_builder import build_python_product

from tools.read_product_config_tool import read_product_config
from tools.run_stack_commands_tool import read_stack, run_command, tree_key

PY = shlex.quote(sys.executable)


def _counting_entry(root):
    """A suite that counts its own runs and writes a results file."""
    script = (
        "import pathlib;p=pathlib.Path('runs.txt');p.write_text(p.read_text()+'x' "
        "if p.exists() else 'x');pathlib.Path('build').mkdir(exist_ok=True);"
        "pathlib.Path('build/r.xml').write_text('<testsuites/>')"
    )
    return {
        "run": f'{PY} -c "{script}"',
        "tool": "python",
        "version": "1",
        "version_command": "echo python 1",
        "results": "build/r.xml",
    }


def test_a_command_runs_once_per_tree(tmp_path):
    root = build_python_product(tmp_path)
    (root / ".gitignore").write_text((root / ".gitignore").read_text() + "runs.txt\n")
    config = read_product_config(root)
    entry = _counting_entry(root)
    first = run_command(config, "suites", "unit", entry)
    second = run_command(config, "suites", "unit", entry)
    assert (root / "runs.txt").read_text() == "x"
    assert first == second
    assert first.version_output == "python 1"
    assert first.result_paths[0].read_text() == "<testsuites/>"
    assert ".qf/runs/" in first.results[0]


def test_any_edit_runs_it_again(tmp_path):
    root = build_python_product(tmp_path)
    (root / ".gitignore").write_text((root / ".gitignore").read_text() + "runs.txt\n")
    config = read_product_config(root)
    entry = _counting_entry(root)
    before = tree_key(root)
    run_command(config, "suites", "unit", entry)
    (root / "docs" / "glossary.md").write_text("changed")
    assert tree_key(root) != before
    run_command(config, "suites", "unit", entry)
    assert (root / "runs.txt").read_text() == "xx"


def test_an_edit_to_a_file_not_yet_committed_runs_it_again(tmp_path):
    """D49: a new unit's file changes before its first commit."""
    root = build_python_product(tmp_path)
    (root / ".gitignore").write_text((root / ".gitignore").read_text() + "runs.txt\n")
    config = read_product_config(root)
    entry = _counting_entry(root)
    (root / "new_unit.py").write_text("ANSWER = 1\n")
    run_command(config, "suites", "unit", entry)
    before = tree_key(root)
    (root / "new_unit.py").write_text("ANSWER = 2\n")
    assert tree_key(root) != before
    run_command(config, "suites", "unit", entry)
    assert (root / "runs.txt").read_text() == "xx"


def test_without_the_cache_nothing_is_kept_and_stale_results_go(tmp_path):
    root = build_python_product(tmp_path)
    config = read_product_config(root)
    (root / "build").mkdir()
    (root / "build" / "r.xml").write_text("stale")
    entry = {
        "run": "true",
        "tool": "sh",
        "version": "1",
        "version_command": "true",
        "results": "build/r.xml",
    }
    run = run_command(config, "suites", "unit", entry, cache=False)
    assert run.results == []
    assert not (root / ".qf" / "runs").exists()


def test_a_missing_or_broken_stack_reads_as_none(tmp_path):
    root = build_python_product(tmp_path)
    config = read_product_config(root)
    assert read_stack(config)["contract"] == "stack.v2"
    config.stack_file.write_text("contract: stack.v2\n")
    assert read_stack(config) is None
    config.stack_file.unlink()
    assert read_stack(config) is None


def test_the_stack_is_read_with_the_plans_suites(tmp_path):
    """Checks and scanners come from the stack's rows; the suites from the plan,
    each with the version of the test_runner its tool names."""
    root = build_python_product(tmp_path)
    stack = read_stack(read_product_config(root))
    runner = next(r for r in stack["areas"] if r["area"] == "test_runner")
    assert sorted(stack["checks"]) == ["format", "lint"]
    assert sorted(stack["security_scans"]) == ["dependencies", "secrets"]
    assert list(stack["suites"]) == ["unit"]
    assert stack["suites"]["unit"]["version"] == runner["version"]
    assert stack["suites"]["unit"]["version_command"] == runner["version_command"]
    assert stack["test_files"] == ["**/test_*.py"]
    assert "integration_test_files" not in stack


def test_a_suite_without_its_test_runner_or_plan_is_left_out(tmp_path):
    from product_builder import edit_plan

    root = build_python_product(tmp_path)
    config = read_product_config(root)
    edit_plan(root, lambda p: p["unit"]["suites"]["unit"].update(tool="nose"))
    assert read_stack(config)["suites"] == {}
    config.verification_plan_file.unlink()
    assert read_stack(config)["suites"] == {}


def test_a_run_can_be_kept_under_its_own_key(tmp_path):
    from tools.run_stack_commands_tool import kept_run

    root = build_python_product(tmp_path)
    (root / ".gitignore").write_text((root / ".gitignore").read_text() + "runs.txt\n")
    config = read_product_config(root)
    entry = _counting_entry(root)
    assert kept_run(config, "commit-abc", "suites", "unit") is None
    run_command(config, "suites", "unit", entry, key="commit-abc")
    (root / "docs" / "glossary.md").write_text("changed")  # another tree, same key
    run_command(config, "suites", "unit", entry, key="commit-abc")
    assert (root / "runs.txt").read_text() == "x"
    assert kept_run(config, "commit-abc", "suites", "unit") is not None


def test_measurements_are_kept_with_the_run_and_stale_ones_go(tmp_path):
    root = build_python_product(tmp_path)
    config = read_product_config(root)
    script = (
        "import pathlib;d=pathlib.Path('build/m');d.mkdir(parents=True,exist_ok=True);"
        "(d/'bench.json').write_text('{}')"
    )
    entry = {
        "run": f'{PY} -c "{script}"',
        "tool": "python",
        "version": "1",
        "version_command": "echo python 1",
        "results": "build/r.xml",
        "measurements": "build/m/*.json",
    }
    (root / "build" / "m").mkdir(parents=True)
    (root / "build" / "m" / "old.json").write_text("{}")
    run = run_command(config, "suites", "bench", entry, cache=False)
    assert [p.name for p in run.measurement_paths] == ["bench.json"]
    kept = run_command(config, "suites", "bench", entry)
    assert ".qf/runs/" in kept.measurements[0]


def test_the_products_toolchain_goes_first_on_the_commands_path(tmp_path):
    """FB-80: the product's toolchain is not the framework's Python; the folder the
    product's .env names is first on the PATH of the commands, and only theirs."""
    root = build_python_product(tmp_path / "p")
    toolchain = root / "toolchain"
    toolchain.mkdir()
    (toolchain / "toolchain-probe").write_text("#!/bin/sh\necho from the toolchain\n")
    (toolchain / "toolchain-probe").chmod(0o755)
    entry = {"run": "toolchain-probe", "tool": "probe", "version": "1", "version_command": "echo 1"}
    config = read_product_config(root)
    assert run_command(config, "checks", "probe", entry, cache=False).exit_code == 127
    (root / ".env").write_text("QF_PATH_TO_PRODUCT_TOOLCHAIN=toolchain\n")
    run = run_command(config, "checks", "probe", entry, cache=False)
    assert (run.exit_code, run.output) == (0, "from the toolchain")


def test_every_suite_of_the_software_section_gives_its_test_files(tmp_path):
    """FB-14: the e2e and bench files are software-level tests too, not only the
    files of the suite named software."""
    from product_builder import edit_plan, write_software_plan

    root = build_python_product(tmp_path)
    write_software_plan(root)

    def split(plan):
        suites = plan["software"]["suites"]
        suites["software"]["test_files"] = ["software/**/test_*.py"]
        suites["e2e"]["test_files"] = ["e2e/**/test_*.py"]
        suites["bench"]["test_files"] = ["bench/**/test_*.py", "software/**/test_*.py"]

    edit_plan(root, split)
    stack = read_stack(read_product_config(root))
    assert stack["software_test_files"] == [
        "software/**/test_*.py",
        "e2e/**/test_*.py",
        "bench/**/test_*.py",
    ]


def test_a_kept_run_is_read_from_any_folder(tmp_path, monkeypatch):
    """FB-17: a run kept with --root . is read with --root .. too; a record naming
    files no folder finds is run again, never a crash."""
    import json

    from tools.run_stack_commands_tool import RUNS_DIR, kept_run

    root = build_python_product(tmp_path)
    (root / ".gitignore").write_text((root / ".gitignore").read_text() + "runs.txt\n")
    monkeypatch.chdir(root)
    entry = _counting_entry(root)
    run = run_command(read_product_config("."), "suites", "unit", entry, key="commit-abc")
    assert all(p.is_absolute() for p in run.result_paths)
    monkeypatch.chdir(root / "docs")  # another folder of the product
    kept = kept_run(read_product_config(".."), "commit-abc", "suites", "unit")
    assert kept is not None and kept.result_paths[0].read_text() == "<testsuites/>"
    record = root / RUNS_DIR / "commit-abc" / "suites-unit.json"
    old = json.loads(record.read_text())
    old["results"] = [".qf/runs/commit-abc/suites-unit/results/r.xml"]  # as before FB-17
    record.write_text(json.dumps(old))
    assert kept_run(read_product_config(".."), "commit-abc", "suites", "unit") is None
