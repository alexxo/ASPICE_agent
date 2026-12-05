---
name: enforce_test_first_skill
description: "Rules for test first in SWE.4: the tester, who never sees the code, commits per component the unit tests and one stub per unit in one test-only commit, every test fails on the last test-only commit that changed it, no unit's code comes before its test, and no test changes together with code."
---

# skill: enforce_test_first_skill

**Stage:** 5 · SWE.4 Software unit verification — unit tests first (BP1); also loaded at stage 6
**Loaded with:** create_unit_tests_plugin, and create_unit_code_plugin at stage 6
**Contract:** contracts/verification_plan_contract.v1.schema.json
**Gates:** verify_test_first_gate, check_verification_plan_gate, check_time_budget_gate

## What it governs

Test first, made checkable. At stage 5 the tester writes, for one component at a
time, the unit tests and one stub per unit, without seeing any code; the stubs
only make the tests compile, so every new test fails or errors on them and
none passes (the red run). A new test of a unit already built guards what the
code does and may pass. At stage 6 the coder replaces the stubs and must leave the tests alone.
The tester also writes the unit section of the verification plan, before the
first test.

## Inputs

- The **approved requirements** — the acceptance criteria of the requirements
  each component meets (*meets* in the architecture).
- The **detailed design** in *paths.detailed_design_dir* — the units, their
  inputs and outputs with type, range and unit of measure, and their calls.
- The **interfaces** of the architecture, and their test doubles.
- The **tech stack** — its *test_runner* rows, the tools a suite can run with.
- **quality_framework_config.yaml** — *paths.code_dir*, *paths.verification_plan_file*.
- **Not** the code: the tester never reads *paths.code_dir* beyond the files it
  writes itself.
- On a retry: the **findings** of the previous attempt.

## Contract

The verification plan: one ```yaml verification_plan block (*verification_plan.v1*)
in *paths.verification_plan_file*, with the unit section — techniques,
pass/fail, entry and exit criteria, infrastructure, selection, regression,
minimum coverage and, optionally, the *time_budget* of the unit suite and of
each unit test (default: 120 s and 0.5 s). Its *suites* hold the unit suite:
the *tool* that runs it — a *test_runner* row of the stack, which gives its
version — the *run* command, where it writes its JUnit XML *results* and its
Cobertura XML *coverage*, the *test_files* patterns that tell a test from code,
and optionally *run_selected* with *selected_form* (see
*run_verification_suites_skill*).

The tests and stubs follow the stack, not a schema:

- A **test** is a file matching the unit suite's *test_files* under *paths.code_dir*; it names
  the unit it verifies with *@unit[&lt;unit-id&gt;]*. One test per acceptance
  criterion of the requirements the component meets, and one per range limit of
  every input (*min*, *max*, and just outside, which must be rejected).
- A **stub** is a code file with the unit's signature (its inputs and outputs)
  and a default return (*0*, *false*, empty, *null*) — nothing else — marked
  *@unit[&lt;unit-id&gt;]*. It is generated from the detailed design only.
- Both lie in a folder named after the component, at any depth of
  *paths.code_dir* (a hyphen may be written as an underscore).
- **One test-only commit per component**: its tests, its stubs and, the first
  time, the verification plan — no other code.

## Rules

| # | Rule | Checked by |
|---|---|---|
| R1 | The verification plan exists, holds exactly one block, and the block follows its contract | check_verification_plan_gate · MISSING_VERIFICATION_PLAN, UNREADABLE_BLOCK, MULTIPLE_PLANS, SCHEMA_VIOLATION |
| R2 | Every unit of the detailed design has a stub and at least one test, both marked with its ID | verify_test_first_gate · MISSING_STUB, MISSING_UNIT_TEST |
| R3 | A component's tests and stubs arrive in a test-only commit: no code other than stubs, and no test left uncommitted | verify_test_first_gate · CODE_IN_TEST_COMMIT, TEST_NOT_COMMITTED |
| R4 | At the last test-only commit that added or changed it, the unit suite runs and writes its results, and the test fails or errors — never passes, except a new test of a file whose units are all built (a commit of code without tests came first), which guards what the code does; a changed test of a built unit still fails unless it keeps every check of its first version, its literal values aside — a format fix, a renamed value, an added case (only a Python test's checks can be read) — or the commit's message names the drop and its reason, `Drops-check: <test> — <reason>`, when a retired behaviour made a check wrong; a new one in a commit that removes a test from its file still fails, and so does a new one keeping only a part of the checks of a test an earlier commit of the pull request removed, unless the drop is named. A file that cannot be collected errors, and that is red. Tests are judged one by one: a commit that adds or changes one test of a built unit's file judges that test alone. A test changes when the commit changes code among its lines: blank lines, comments and docstrings change nothing, and a removed test changes no other. Code changed before the file's first test (imports, fixtures, helpers) needs one of the file's tests to fail on that commit, or, in a built unit's file, the commit's message names it and the reason, `Changes-fixture: <file> — <reason>`, for a person to see. A test fixed on a retry is judged as fixed; a commit that mixes tests and code is rewritten, not followed by another | verify_test_first_gate · RED_RUN_WITHOUT_RESULTS, TEST_NOT_FAILING |
| R5 | No file of a unit's code is committed before the unit's test | verify_test_first_gate · CODE_BEFORE_TEST |
| R6 | No commit changes a test together with code: the coder leaves the tests alone, and a wrong test goes back to the tester as a finding | verify_test_first_gate · TEST_CHANGED_WITH_CODE |
| R7 | The gate reads the pull request's commits (base..HEAD), so the product is a git repository | verify_test_first_gate · NOT_A_GIT_REPOSITORY |
| R8 | Each test asserts what its acceptance criterion or range limit says, and the techniques of the plan are the ones used | Review |
| R9 | A unit test tests one unit's logic and rules with test doubles for what it calls: no database, network, process or clock, so it stays within the unit test budget | check_time_budget_gate · TEST_OVER_BUDGET |
| R10 | Every suite runs with a *test_runner* of the stack, and every unit-level suite a requirement names has a command in the unit section | check_verification_plan_gate · UNKNOWN_TOOL, UNKNOWN_INSTRUMENT |

## Not checkable

The reviewer agent confirms at the pull request, and a person on the
important or risky pull requests (checkpoint 4):

- Each test asserts the right thing: the *Then* of its acceptance criterion,
  or the rejection at a range limit — not merely that something was returned.
- The tester did not read the code.
- The plan's techniques, criteria and infrastructure are the ones really used.

## Example

```yaml verification_plan
contract: verification_plan.v1
unit:
  techniques:
    - one test per acceptance criterion of the requirements the component meets
    - boundary values at every range limit (min, max, just outside)
  pass_fail_criteria: every selected unit test passes; a failing test blocks the merge
  entry_criteria:
    - the detailed design of the component is merged
  exit_criteria:
    - every unit test passes
    - line coverage reaches the minimum below
  infrastructure:
    - JUnit 5 test runner
    - Mockito for test doubles
  selection: every unit test on every pull request
  regression: all unit tests run again on every change
  coverage: {metric: lines, minimum: 80}
  suites:
    unit:
      tool: maven
      run: mvn -q test
      results: target/surefire-reports/TEST-*.xml
      coverage: target/site/cobertura/coverage.xml
      run_selected: mvn -q test -Dtest={tests}
      selected_form: names
      test_files: ["**/*Test.java"]
```

A test and its stub, in the component's folder:

```java
// src/test/java/com/acme/auth_service/CountFailuresTest.java
// @unit[count-failures]
@Test void locksAtTheFifthFailure() {
    assertTrue(new CountFailures().locked(5));
}

// src/main/java/com/acme/auth_service/CountFailures.java — the stub
// @unit[count-failures]
class CountFailures { boolean locked(int failedAttempts) { return false; } }
```
