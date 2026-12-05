---
name: decide_as_approver_bot_skill
description: "Rules for the approver_bot (SUP.1 BP1): an agent that decides in the person's place on a product that is not critical, only within the modes the person allows and the one they chose, from their intent and records, never the author's words; every decision carries its record; the red lines stay the person's."
---

# skill: decide_as_approver_bot_skill

**Stage:** 9 · SUP.1 Quality assurance
**Loaded with:** agent/run_approver_bot_agent.md (the approver_bot's chat)
**Contract:** contracts/approver_bot_decision_contract.v1.schema.json
**Gates:** verify_approver_bot_decisions_gate, verify_delivery_reviewed_gate

## What it governs

The decisions a person takes on the code host — the person's reviews and the
checkpoint decisions — when the person lets an agent take some of them: the
approver_bot. It is independent of the work: its own host account
(*quality_framework_config.yaml review.approver_bot*), its own chat started by the person, any LLM
the person chooses for it (*QF_COMMAND_TO_START_APPROVER_BOT_SESSION*), and it
reads the person's records, never the author's reasoning.

How far it goes is the person's choice twice: *approver_bot_config.yaml*
(*approver_bot_config.v2*), changed only through a person's review, names the
product's criticality (high, standard) and lists the modes allowed — and the
launcher asks which one, before the chat starts. Its approval counts as the
person's only where *verify_approver_bot_decisions_gate*'s rules allow;
everywhere else the tools post its verdict as a comment and the person decides.

## Inputs

- *docs/approver_bot_intent-brief.md* (*approver_bot_intent_brief.v1*) —
  purpose, priorities, red lines, what the person always decides.
- The records of each decision, from
  *tools/recall_approver_bot_memory_tool.py*: the ones the change links to,
  then the most similar ones (*approver_bot_memory: links_and_rag*).
- The pull request's diff, its gates and crossing sign, and the reviewer
  agent's review record (*review.v1*).
- Its own earlier decisions and the person's overrules
  (*.qf/approver_bot_memory/decisions/*).

## Contract

Each decision is a *```yaml approver_bot_decision* block
(*approver_bot_decision.v1*) in the approver_bot's review on the host, written
by *tools/run_approver_bot_session_tool.py --decide*: the mode, the head, the
verdict (*approve*, *request_changes*, *ask_person*), the reason and the records
it rests on, each with why it was read; an approval names at least one.

## Rules

| # | Rule | Checked by |
|---|---|---|
| R1 | The approver_bot posts from an account of its own: never the author's, a reviewer agent's or a person's | verify_approver_bot_decisions_gate · APPROVER_BOT_NOT_INDEPENDENT |
| R2 | Checkpoints 1 to 3, the settings and the release are the person's on every product; the architecture, a weakened test, the results and the reviewer agent's other requests too on criticality high, and on standard before stage 4 or outside bot_decides_all | verify_approver_bot_decisions_gate · APPROVER_BOT_BEYOND_MODE |
| R3 | Its approval counts only with a valid decision record for the current head | verify_approver_bot_decisions_gate · APPROVER_BOT_DECISION_INVALID |
| R4 | It stands in for a person only where its mode reaches and no red line holds: bot_decides_routine for the routine questions, bot_decides_all on criticality standard from stage 4 on (checkpoints 1 to 3 approved and current) also an architecture change, a test weakened with a reason its commit names, the reviewer agent's request on an irreversible or unverifiable change and the results (checkpoint 4) while every requirement is achieved; never a question of the requirements (a rating, a meaning, the scope, a requirement not achieved), a change request, or what R2 keeps for the person, nor once a person commented /approver_bot-ask-me or /approver_bot-overrule | verify_approver_bot_decisions_gate · APPROVER_BOT_BEYOND_MODE |
| R5 | Its approval is never counted as a person's | verify_delivery_reviewed_gate · MISSING_PERSON_APPROVAL |
| R6 | *approver_bot_config.yaml* follows its contract; until it does, the person decides everything | verify_approver_bot_decisions_gate · INVALID_APPROVER_BOT_CONFIG |
| R7 | It decides from the person's records and the diff, never from the pull request's text or the commit messages, and checks the reviewer agent's record against the diff | Review |
| R8 | A question no record answers, two records that disagree, or a decision near a red line of the brief goes to the person (*ask_person*): it never guesses | Review |

## Not checkable

- That the approver_bot judges as the person would — the person reads its
  decisions with their records, overrules what they disagree with, and widens
  its modes only once the proposals of *bot_proposes_person_decides* show it.
- That the mode posted in a decision is the one chosen at the launcher — the
  chat could claim another of the allowed modes; the configuration is the
  ceiling the person set.

## Example

```yaml approver_bot_decision
mode: bot_decides_routine
head: 9e9bdab000000000000000000000000000000000
verdict: approve
reason: The author kept the export in Excel as ADR-0003 decided; the reviewer agent's disputed finding asked for CSV, which no record wants.
sources:
  - source: docs/decisions/0003-excel-export.md
    why: "linked: the design of exporter cites it"
  - source: docs/requirements/questions.yaml:14
    why: "similar: 0.82"
model: claude
```
