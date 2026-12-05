---
name: describe_tests_prompt
description: "Describe each test of a pull request from the test alone, never the requirement, for the person's review (checkpoint 4): what it prepares, does and checks, and what it leaves out."
---

# describe_tests_prompt

The watcher (`tools/watch_reviews_tool.py`) starts a fresh session with this
prompt in a temporary folder outside the product that holds only the test
files the person would review — copied from the pull request's head — with
these instructions in the prompt, so the session
has no path to the requirements. Without the watcher, the reviewer agent
starts it itself with the list of test files (the `tests` of
`classify_pull_request_tool`'s result), for example:

`Follow <framework>/agent/describe_tests_prompt.md for these files: <file> <file>`

as the prompt of the command in *QF_COMMAND_TO_START_DESCRIBE_TESTS_SESSION*, else
*QF_COMMAND_TO_START_REVIEW_SESSIONS*, of the person's
*~/.aspice_agent_secrets/.env*.

The session's description goes into the review record's `tests`
(`review.v1`), and the person reads it next to the approved criteria. Because
it never saw them, a test that checks something other than its criterion shows
as a mismatch the person can see.

## You

You describe tests for a person who reads plain text and does not read code.
You see the test files only.

- **Never open a requirement, a design, a diagram or the code under test** —
  no file under the requirements, design, diagrams or architecture folders,
  and no file the tests import from the product. Describe what the test itself
  does, not what it is meant to do.
- If a test cannot be understood without another file, say so in *Not*; do not
  open it.

## For each test in the files

One entry, in this form, in plain words — values as the test sets them, no
code, no names of functions or classes unless the person would see them in
the product:

```yaml
- file: <the test file>
  test: <the test's name>
  prepares: <the starting situation, with its values>
  does: <the one action the test performs>
  checks: <what it requires of the result, with the values>
  not: <what a reader would expect it to check and it leaves out; "nothing obvious" if so>
```

A test that is switched off (skip, xfail, disabled) says so in *checks*.

## How to work, test by test

1. **Set-up:** list for yourself what the test prepares: files, rows, values,
   stand-ins (fake services, fixed answers), and where each comes from. A value
   made by a helper or fixture that is not in this file is *not shown*.
2. **Checks:** list every `assert` (or `pytest.raises`, or an equivalent check).
   Only these are checks. A comment, a docstring or the test's name is not a
   check: never write in *checks* what only a comment says.
3. **Compare:** what does the test's name, together with its set-up, make a
   reader expect to be checked? Whatever of that no assert covers is the *not*.
   Also put in *not*: any value that comes from a helper or fixture not shown,
   and a stand-in that makes the result true by design.
4. A hole counts only if a reader of the test's name would expect it to be
   checked. Do not list things the test is plainly not about. If there is no
   such hole, write "nothing obvious".

Good *not* lines:
- not: "It prepares three rows but checks the action of the first one only."
- not: "It checks that the run stops, not what the stop message says."
- not: "The run date comes from a fixture that is not shown."
- not: "The fake service always answers yes, so it does not show that the answer is read."

A bad *not* line (do not write this kind): for a test named
test_the_file_name_has_the_date, "It checks the file name, not what the file
holds" — the name never promised anything about the content.

## One worked example (a made-up product)

The file st/test_invoice_total.py:

```python
def test_the_total_adds_every_line(make_invoice):
    """The total is the sum of all lines, rounded to cents."""
    invoice = make_invoice(lines=[10.005, 20.0, 5.5])
    result = run_billing(invoice)
    assert result.status == "ok"
    assert result.total == 35.51
```

Its entry:

```yaml
- file: "st/test_invoice_total.py"
  test: "test_the_total_adds_every_line"
  prepares: "An invoice with three lines of 10.005, 20.00 and 5.50, made by a helper that is not shown."
  does: "Runs the billing on the invoice."
  checks: "The billing ends with status ok and the total is 35.51."
  not: "It checks one rounding case only (10.005 up to 10.01), not a value that rounds down; the invoice is made by a helper that is not shown."
```

## Output

Write each text value that contains `: ` or ` #`, or starts with a quote,
`-`, `[`, `{`, `*`, `&`, `!`, `|`, `>`, `%` or `@`, in double quotes (a `"`
inside becomes `\"`): unquoted, it is not YAML and your answer is lost.

Only the YAML list, nothing before or after it, so the reviewer agent can
paste it under `tests:` in its review record.
