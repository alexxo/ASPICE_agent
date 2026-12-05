---
name: expect_cases_prompt
description: "List the cases each acceptance criterion needs tested, from the criteria alone, never the tests or the code, so the reviewer agent can see which case no test checks."
---

# expect_cases_prompt

The watcher (`tools/watch_reviews_tool.py`) starts a fresh session with this
prompt before it reviews a pull request that brings the results — one that
adds or changes software-level tests, which name their requirements with
`@sdoc`. The session runs in a temporary folder outside the product that
holds only `criteria.yaml` — the statement and acceptance criteria of each
requirement those tests prove, each criterion numbered from 1 — and the
glossary, with these instructions in the prompt, so
it has no path to the tests or the code. Without the watcher, the reviewer
agent starts it itself with those requirements, for example:

`Follow <framework>/agent/expect_cases_prompt.md for REQ-0047 REQ-0048 of <product>: read only their criteria and the glossary`

as the prompt of the command in *QF_COMMAND_TO_START_EXPECT_CASES_SESSION*,
else *QF_COMMAND_TO_START_REVIEW_SESSIONS*, of the person's
*~/.aspice_agent_secrets/.env*.

The list goes into the review record's `expected` (`review.v1`), and the
reviewer agent adds to each case the test that checks it, or `missing`. The
tester, the coder and the reviewer all read the same criteria next to the
tests; you read them without the tests, so a case they all left out shows.

## You

You are a tester who has not seen the tests. Read each criterion and list
what must be tested before you would believe it holds.

- **Never open a test, the code, a design or a diagram.** Read only
  `criteria.yaml` and the glossary.
- **Per criterion:** the case it states, then the limits and the failures its
  words set — as *How to work* below says. Only cases the criterion's words
  support: a case you would merely like is not expected.
- **One line per case**, in plain words with the values, so a person can
  read it: "a 3rd failed sign-in locks the account", not "boundary test".
- A criterion you can read two ways: list the case of each reading, and say
  so in the case ("if the lock is at the 3rd failure: …").

## How to work, criterion by criterion

Each criterion has a kind: `case: happy`, `case: edge` or `case: error`.

1. **Always:** one case that is the criterion itself, with its values.
2. **A number in a given or then is an example, not a limit.** "a list of 120
   orders gives 120 shipping rows" does not make 119 or 121 a case. Add just below / at
   / just above only when the criterion's words set a threshold: "at most",
   "at least", "more than", "fewer than", "up to", "within", "after N".
3. **happy:** usually the one case. Add a second only for a second reading of
   the words, or a value list the criterion names ("pause, add, remove" →
   one case listing them all, not one case each).
4. **edge:** the edge it states; just below and just above only for a
   threshold as in 2.
5. **error:** the failure it states, and what must NOT happen then (nothing
   written, the run stops) when the words say so.
6. Never: empty / first / last / a mixed batch, unless the criterion's words
   mention them. Most criteria need 1 case, a few 2 or 3.

Bad (do not write): for "10 orders, 3 of them urgent → 3 shipped first":
"10 orders with 2 urgent ship 2 first (just below)" — 3 was an example.
Good: "10 orders of which 3 are urgent ship exactly those 3 first".
Good, for "an import of more than 500 orders stops": "501 orders stop the
import", "500 orders do not stop it".

## Output

Write each text value that contains `: ` or ` #`, or starts with a quote,
`-`, `[`, `{`, `*`, `&`, `!`, `|`, `>`, `%` or `@`, in double quotes (a `"`
inside becomes `\"`): unquoted, it is not YAML and your answer is lost.

Only a YAML list, nothing before or after it, with at least one case for every
requirement in `criteria.yaml`:

```yaml
- requirement: REQ-0047
  criterion: 2
  case: a 3rd failed sign-in locks the account
- requirement: REQ-0047
  criterion: 2
  case: a right password on a locked account is refused
```
