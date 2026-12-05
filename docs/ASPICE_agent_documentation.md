# ASPICE Agent

> **What this is:** the description of the ASPICE Agent as it is. Five parts: the principles; why ASPICE; the tale of the
> bridge; every ASPICE base practice with its final version and gate checks;
> how it is implemented. Appendix A records the forks: where the design chose
> between real options, and why. Appendix B records where the practices came
> from. The principles are the source of truth: every practice they name has a
> gate.

---

## 1. Principles

The framework enforces a best practice for building software products with AI
agents: a **diagram** of the functionality comes first, **requirements** are
derived from it, and **every requirement is tested**. The principles below say
*why*; every practice in § 4 is the checkable form of one of them, and every
practice has a gate.

- **Requirements-driven development** — think requirements through thoroughly before generating code.
- **Inspectability** — full traceability from requirements to tests and code.
- **Testability** — code structured so it can be verified in isolation.
  - Write tests first (TDD)
  - Testing across environments and configurations
  - Reusable test suite across features
- **Modularity** — separation of concerns and clear module boundaries.
- **Security** — defensive posture baked into the pipeline.
  - Reusable security test templates
  - Automated security scanning in CI
- **Static analysis** — lint and format rules configured once, applied consistently.
- **Documentation and code comments** — explain _why_, not _what_.
- **Version control discipline** — clean commits, meaningful messages, branching strategy.
- **Logging** — structured logging derived from the requirement spec.
- **Code review (four-eyes principle)** — human verification gate before merging.
- **Performance testing** — measure response times, query counts, memory usage.
- **Observability** — alerts for unusual patterns, failed authentication, unexpected errors.
- **Architecture governance** — the system-level frame changes only on its own track, with its own approvers, one change at a time.
- **Acceptance** — an increment ships only when it has been verified against a deployed system and accepted by the customer.
- **Feedback loop** — what production and the team learn flows back into the next iteration as tracked work.
- **Framework improvement** — weaknesses found in the framework are recorded and fixed upstream, never worked around.

### What happens to a principle

The rows have two levels of detail. This is not a fourth dimension — it is the
*what* at two resolutions:

```
PRINCIPLE (why)               →   PRACTICE (what, checkable)        →   GATE (how)
"Logging — structured             start/end/error events +              verify_log_events_gate
 logging derived from              an integration test that
 the requirement spec"             asserts them
```

- A **principle** is the quality property the framework is after. It is broad
  and cannot be checked directly.
- A **practice** is the concrete, checkable form of a principle. Every practice
  belongs to exactly one principle; a principle usually has several practices.
- A **gate** checks a practice. Several practices of the same kind may share
  one gate.

Everything else is an **attribute of a practice**, not another level: the V
stage where it is authored and verified, and the ASPICE process it serves.

| Level | What it answers | Where |
|---|---|---|
| Principle | Why | § 1 — 16 principles |
| Practice | What, checkably | § 4 — the final version of every base practice, and § 4.2 |
| Gate | How it is checked | *gates/* — one file per gate |
| *Attributes of a practice* | When (stage), ASPICE process | § 4 and *agent/stages.yaml* |


---

## 2. Why ASPICE

The framework does not invent its own process model. It adopts **Automotive
SPICE® (ASPICE)**, an established process assessment model published by VDA QMC
and recognised by auditors and customers, and defines *how* its processes are
carried out with agents, diagrams and gates.

**Why ASPICE.**

- **It is already a V.** Its engineering processes go down from requirements to
  units and back up through verification — the shape this framework is built on.
- **It defines the *what*, not the *how*.** ASPICE states processes, outcomes,
  base practices and the work products that serve as evidence; it leaves methods,
  tools and formats to each organisation. Diagram-first, TDD, markers and gates
  are this framework's *how*.
- **It avoids reinventing.** A custom process model would have to be defended
  and explained from scratch; ASPICE gives a shared vocabulary and a recognised
  structure for free.
- **It is assessable.** An assessor judges each base practice from evidence;
  every gate in § 4 produces such evidence.

**Version and source.** Automotive SPICE® Process Assessment Model **4.1** (VDA
QMC, August 2026), <https://vda-qmc.de/wp-content/uploads/2026/09/Automotive-SPICE-PAM-v41.pdf>.
Base-practice titles in § 4 are taken from that text. Version 4.1 has the same
base practices as 4.0, with editorial changes only.

**Scope.** SWE.1–SWE.6 (software engineering), VAL.1 (validation), SUP.1 (quality
assurance), SUP.8 (configuration management), SUP.9 (problem resolution) and
SUP.10 (change requests) — 66 base practices.

**SYS processes are out of scope; system-level requirements are verified in
SWE.6.** The system-level processes SYS.1–SYS.5 are not adopted: products built with this framework are pure software, so there is no
system architecture, no hardware and no system integration. The software *is*
the whole product. Therefore:

- Requirements keep both levels (SWE.1 BP2: **Level** — system or software). A
  system-level requirement describes the whole product as seen from outside.
- **SWE.6 verifies every requirement of both levels.** A system-level requirement
  is verified by a test of the whole product, usually end-to-end, with its
  marker, exactly like a software-level one. This covers what SYS.5 would verify
  for a pure-software product.
- **Most products have no system-level requirements.** Then there is nothing to
  verify at that level, and the gate passes without any tests — no placeholder
  test is needed. A test that exists but asserts nothing would also pass; that is
  left to the reviewer, as for every other test.
- A product that includes hardware or runs inside a larger system needs the SYS
  processes; that is a scope change, not something this framework covers.

**ASPICE is the floor, not the ceiling.** Where the principles ask for more than
ASPICE, the extra practices stay (§ 4.2).

**Why some principles are not mirrored by ASPICE base practices.** Two reasons:
ASPICE does not prescribe *how* to build, and part of what the principles ask for
lies outside the scope chosen in § 4.

| Principle (practices) | Why no ASPICE base practice mirrors it | Reason |
|---|---|---|
| Security (#16 templates, #29 scanning) | ASPICE covers security in a separate model, the cybersecurity extension, left out of scope | Scope |
| Observability (#37–#39 alerts, dashboards, health checks) | ASPICE stops at validation and delivery and has no operations process. The *specification* part maps (observability requirements, SWE.1); the *deployment* part does not | Scope (operations) |
| Framework improvement (#47) and Feedback loop (#41) | They are process improvement — the PIM.3 process, left out of scope | Scope |
| Testability (#15 ports, #23 environment and configuration) | ASPICE asks for testable designs but does not say how; ports, a composition root and fail-fast configuration are this framework's techniques | ASPICE states *what*, not *how* |
| Architecture governance (#4 architecture-only runs) | A mechanism of this framework's two tracks; ASPICE asks for change control, not a reduced run | This framework's method |

ASPICE is the floor, not the ceiling: it guarantees a well-run engineering
process, but says nothing about specific product qualities (security, operations)
or techniques (TDD, ports). The principles go further, which is why the
principles stay the source of truth and ASPICE a reference, not a limit. If the
scope is extended later, part of this section maps onto ASPICE: security onto the
cybersecurity model, #41 and #47 onto PIM.3.


### How Logging and Observability map to ASPICE

ASPICE has no process called "logging" or "observability" — and it does not
need one. For software, both are **requirements**: the system must emit
diagnosable events, and must make its health and misbehaviour visible. ASPICE
handles them the way it handles every requirement, through the same chain of
processes:

| Step | Logging (#22) | Observability (#37–39) | ASPICE process |
|---|---|---|---|
| Specified | Which events each feature emits, with which fields — the Logging principle says it is *"derived from the requirement spec"* | Alerts, dashboards and health checks as non-functional requirements | SWE.1 (and system requirements) |
| Designed | Logging is an architectural element: a port the modules write to | Telemetry, alerting and health endpoints in the architecture | SWE.2 |
| Implemented | Start/end/error events in the code | Health endpoint in the code | SWE.3 |
| Verified | An integration test asserts the events | Alerts tested in staging before production | SWE.5 (logging), SWE.6 (observability) |
| Used in operation | Logs are the evidence when something fails | Alerts detect the failure | SUP.9 Problem resolution |

**Consequence for the practices.** For this mapping to be real, logging and
observability exist **as requirements in the corpus**, not only as coding rules
— otherwise SWE.1 has nothing to trace. A requirement of kind
**observability** states which log events (*events*) and which alerts,
dashboards or health checks (*watched_by*) a feature needs. That chains it end
to end — requirement → test → alert — and gives SWE.1 something to trace.


---

## 3. The tale of the bridge


A plain-language view of how the ASPICE processes fit together and how the
ASPICE Agent works, told as the building of a bridge. Every bridge text in this
document — and every explanation the agent gives in bridge terms — uses exactly
the words of the glossary below, one bridge word per framework term.

### The glossary of the tale

**Roles — who does what**

| Framework term | Bridge term |
|---|---|
| ASPICE Agent (the orchestrator) | foreman |
| Architect (checkpoints 1–3) | chief architect |
| Customer (wishes, checkpoint 5) | the village |
| Reviewer agent (every pull request) | fellow craftsman |
| Person approving the results and answering what is wanted (checkpoint 4) | quality auditor |

**ASPICE processes — the professions** (an ASPICE process is a profession of the V)

| Process | Bridge term |
|---|---|
| SWE.1 Software requirements | scribe |
| SWE.2 Software architecture | planner |
| SWE.3 Software detailed design and unit construction | craftsmen |
| SWE.4 Software unit verification | piece tester |
| SWE.5 Component and integration verification | assembler |
| SWE.6 Software verification | bridge tester |
| SUP.1 Quality assurance | quality auditor |
| SUP.8 Configuration management | librarian |
| SUP.9 Problem resolution management | repair book |
| SUP.10 Change request management | change desk |
| VAL.1 Validation | the village crosses |

**The machinery of the framework**

| Framework term | Bridge term |
|---|---|
| Stage | step of the site schedule |
| *agent/stages.yaml* | site schedule |
| Starting a product (*tools/create_product_tool.py*) | construction site setup |
| Plugin (fills a slot) | crew |
| Framework plugin (*derive_…_plugin*, shipped with the framework) | village crew |
| External plugin (e.g. Archify, installed on the machine) | outside crew |
| Archify | drawing studio |
| Slot | job |
| *quality_framework_config.yaml* slot table | contract register |
| Framework skill (rules) | rulebook |
| Contract (schema) | standard form |
| Adapter | translator |
| Gate | inspector |
| Finding | defect slip |
| Retry (at most 3) | round of defect slips |
| Escalation | handed to the chief architect |
| Checkpoint, approval | seal |
| Pull request | delivery, at the delivery desk |
| CI run | inspection round |
| Merge status (*qf/merge*) | crossing sign |
| Baseline (release tag) | official baseline |

**Work products**

| Framework term | Bridge term |
|---|---|
| Wish (*W-01*) | village wish |
| Requirement (*REQ-0011*) | requirement card |
| Glossary | village dictionary |
| System-level diagram (stage 1) | big plan |
| Invariants file | rules sheet |
| Diagram-wishes file | wish-links sheet |
| Tech stack | materials |
| Stack area | material kind |
| Area marked not needed | struck off the list |
| Decision record (ADR) | decision note |
| Component | big piece |
| External actor or system | outside party |
| Interface | joint |
| Composition root | assembly sheet |
| Test double | mockup |
| Detailed design | piece plan |
| Unit | beam |
| Calls | connections |
| Structure diagram (stage 4) | piece drawing |
| Sequence diagram | load drawing |
| Range and unit of measure | limits (e.g. *holds 0–2 t*) |
| Unit test | unit test bench |
| Stub (a unit that only returns a default) | empty beam |
| Lint, format and static-analysis tools | workshop standards |
| Environment variables (configuration) | beam settings |
| Code | the beam itself |
| *code_dir* (where code and tests are stored) | warehouse |
| Folder | rack |
| *@unit* / *@sdoc* marker | beam label / card stamp |
| Verification plan | test plan |
| Validation scenario | crossing scenario |
| Component or integration test | assembly test |
| *integration_tests_dir* | assembly yard |
| Flow (an approved sequence diagram, *@flow*) | route |
| Integration order (the plan's integration section) | assembly schedule |
| Software-level test | bridge test |
| *software_tests_dir* | testing ground |
| End-to-end test (*e2e* suite) | full-span test |
| Measurements file | measurement log |
| Verification report | site logbook |
| Alert, dashboard, health-check definitions | alarms and gauges |
| Non-conformance (a fault left unfixed) | fault note |
| Security scan | safety sweep |
| Framework version (pinned submodule) | rulebook edition |
| Release record (*releases_dir*) | baseline entry |
| Validation record (*validation_records_dir*) | crossing log |
| Problem record (an issue labelled *problem*) | crack entry |
| Test marked *@problem[n]* | crack bench |
| Retrospective action (an issue labelled *retro-action*) | lesson card |
| Change request (an issue labelled *change-request*) | work order |
| */approve-change* | the chief architect's signature |

### The bridge, part 1 — the professions of the V

The village needs a **bridge**. To build it without disasters, the professions follow
a path shaped like a **V**: going down they *plan*, at the bottom they *build*,
going up they *test*.

**Going down — planning (left side of the V)**

- **SWE.1 — the scribe.** Writes a **requirement card** for every part of the
  sealed big plan: what it must do (*"the bridge shall carry two carts at
  once"*), how to check it, and how important it is.
- **SWE.2 — the planner.** Draws the **big plan**: pillars, deck, railings, and
  how they connect. Only the big pieces, not every nail.
- **SWE.3 — the craftsmen.** Draw each **piece plan** (*this beam is 3 m long and
  holds 2 t*) and **build the beam itself**.

**At the bottom — building.** Every beam is made.

**Going up — testing (right side of the V).** Each tester verifies the planning
profession directly opposite:

| Tester | What it tests | Against |
|---|---|---|
| SWE.4 — the piece tester | Each beam on its own, on its **unit test bench**: does it hold 2 t? | SWE.3, the piece plans |
| SWE.5 — the assembler | The big pieces together: do pillar and deck fit at their **joints**? | SWE.2, the big plan |
| SWE.6 — the bridge tester | The whole bridge: does it carry two carts? | SWE.1, the requirement cards |

**At the top — the real test.** **VAL.1 — the village crosses.** The testers ask
*"did we build it **right**?"* (verification). VAL.1 asks *"did we build the
**right thing**?"* (validation): real carts, in the rain, on market day, in
**crossing scenarios** written from the village's own wishes.

**The professions that are always there (SUP).** They build nothing, but without them
the work falls apart:

| Profession | Role |
|---|---|
| SUP.1 — the quality auditor | Checks that the professions follow the rules, without being one of them |
| SUP.8 — the librarian | Keeps every version of every card and plan — the **official baseline** — so anyone knows exactly which bridge was built |
| SUP.9 — the repair book | A crack is recorded, its cause investigated, fixed, and closed only once tested |
| SUP.10 — the change desk | When the village changes its mind (*"now wider"*), the change is recorded, its effect studied, and approved **before** anyone touches anything |

```
        SWE.1 scribe ─────────────── SWE.6 bridge tester ── VAL.1 the village crosses
           SWE.2 planner ──────── SWE.5 assembler
              SWE.3 craftsmen ── SWE.4 piece tester
                     (building)

   SUP.1 quality auditor · SUP.8 librarian · SUP.9 repair book · SUP.10 change desk
                        (present the whole time)
```

In this framework: the **diagram** is the planner's big plan, the
**requirements** are the scribe's requirement cards, the **tests** are the unit test benches,
and the **gates** are the inspectors.

### The bridge, part 2 — crews, standard forms and translators

A plain-language view of plugins, contracts, adapters, gates and findings
(§ 5).

Every profession is played by a **crew**. The **foreman** (the ASPICE Agent) walks the
**site schedule** and, at every step, hires the crew for that **job**: a
**drawing studio** (e.g. *Archify*) draws the plans, and **village crews** (the
framework's own methods, e.g. *derive_requirements_plugin*) write the cards and
plan the pieces. Any crew can be replaced by another that does the same job; the
**contract register** (*quality_framework_config.yaml*, the slot table) records which crew does which
job.

**The problem.** Every crew works its own way. If the inspectors had to learn
every crew's drafting style, they would need retraining with every new crew, and
would make mistakes.

**The answer — standard forms.** The village prints its own **standard forms**,
and every piece of work must end up on them. These are the **contracts**:

| Standard form | On the bridge | In the framework |
|---|---|---|
| The requirement card | Number, statement, how to check it, which part of the big plan it comes from | *requirement.v1* |
| The plan sheet | Every pillar and beam numbered, every joint labelled | *diagram.v1* |
| The rules sheet | Rules no drawing can show: *no cart crosses before the railings are on* | *invariants.v1* |
| The defect slip | Which rule, which card, which line, what to fix | *findings.v1* |
| The seal | The chief architect's signature on the exact work approved | the merge of the approved *checkpoint/&lt;n&gt;* pull request |

**Two ways onto the standard forms:**

- **A crew writes straight onto the village's forms.** When it is hired, it
  receives the **rulebook** of its job (the framework skill, e.g.
  *write_requirements_skill*) together with its own way of working: *work your
  way, but your cards come out on our form.*
- **The drawing studio keeps its own drafting style**, because people need to
  look at the drawings. So the village employs a **translator** (the adapter), who
  copies every pillar and joint from the studio's drawing onto the plan sheet.
  **The village employs the translator, not the studio**: a studio tracing its own
  work could leave out a pillar and nobody would notice.

**The rules sheet.** Some rules cannot be drawn, and the studio's drafting style
has no symbol for them. They are written on a separate **rules sheet**, numbered
INV-1, INV-2, and stapled to the big plan; the translator copies them onto the plan
sheet too.

**The inspectors** (the gates) read only the village's standard forms, never a
crew's own drawings. With the plan sheet in one hand and the requirement cards in the
other, an inspector checks that every card names a part of the plan that exists,
and that every part has at least one card. Every problem goes on a **defect
slip**, handed back to the crew; after three **rounds of defect slips**, the
problem is **handed to the chief architect**.

**The seal** (the approval). When the chief architect approves the work, it is
sealed. If anyone changes a line afterwards, the seal breaks — the recorded hash
no longer matches — and the approval no longer counts.

```
 Drawing studio ──drawing──► Translator ──► Plan sheet ─┐
   (Archify)                  (adapter)   (diagram.v1) │
                     Rules sheet ──────────────┘       ├──► Inspector ──► Defect slips
                    (invariants.v1)                    │     (gate)       (findings.v1)
 Village crew + rulebook ──────► Requirement cards ────┘                      │
 (method plugin) (framework skill)     (requirement.v1)                        ▼
        ▲                                             back to the crew (3 rounds)
        └─────────────────────────────────────────── then the chief architect
```

**In one line:** crews can change, standard forms never do. Whoever produces the
work fits it onto the form, or the village's translator does it for them, and the
inspectors only ever read forms.

### The bridge, part 3 — the steps of the site schedule

What each step of the site schedule does, in the words of the glossary: one
description per step. In each step, the first
mention of a bridge word carries the framework's name in parentheses, e.g.
*drawing studio (plugin Archify)*; the inspectors' gate names and rule IDs are
in square brackets, e.g. *[UNCOVERED_WISH]*.

**How to read a step's label** — *Step 1 · SWE.2, the planner · seal 1*:

| Part | Means |
|---|---|
| *Step 1* | Its place in the site schedule (*agent/stages.yaml*): the order in which the foreman (ASPICE Agent) runs the steps |
| *SWE.2* | The ASPICE process whose base practices the step produces evidence for |
| *the planner* | The profession doing the work, in bridge words |
| *seal 1* | The human approval (checkpoint) that closes the step, if any |

The five seals (checkpoints): **1** the chief architect (architect) approves the
big plan (diagrams) · **2** the chief architect approves the requirement cards
(requirements) · **3** the chief architect approves the materials (tech stack) ·
**4** the quality auditor (person) approves the results of the whole bridge
tested (software verification), card by card · **5** the village (customer) accepts or rejects the
bridge (product). A step without a seal closes when its inspectors (gates)
pass. Steps 12 and 13 are not in the sequence: they run when a crack (defect) is
found or a village wish (wish) changes; a change also needs the chief
architect's approval, recorded with the change rather than as a seal.

**Step 1 — the big plan is drawn** · SWE.2, the planner · seal 1

The foreman (ASPICE Agent) hands the village wishes (wishes *W-01*, …) to the
drawing studio (plugin Archify) together with the rulebook for drawings
(framework skill *draw_diagram_skill*). The studio draws two kinds of drawing.
The big plan (system-level diagram) shows the whole village at a glance: its
pillars and how they carry each other. One big plan always draws the pillars
themselves (architecture diagram), since each becomes a big piece at step 3
[NO_ARCHITECTURE_DIAGRAM]; a plan of the work's order (workflow) may hang
beside it, never instead. For every feature, a load drawing
(sequence diagram) shows each step in detail. The studio staples two sheets to
every drawing: the rules sheet (invariants file, *INV-1*, …) and the wish-links
sheet (diagram-wishes file), naming the village wish every pillar (node) and
joint (edge or message) answers. Every village wish that asks for behaviour is
answered in a load drawing [WISH_NOT_IN_SEQUENCE]. The translator (adapter) copies the
drawing onto the plan sheet (standard form *diagram.v1*), and the inspectors
(gates) check it: every part numbered and labelled, every joint joining parts
that exist, no pillar standing alone [ORPHAN_NODE], every rule naming parts that
exist, every part of a load drawing a pillar of the big plan, under the same
name [UNKNOWN_PARTICIPANT], and every village wish answered somewhere
[UNCOVERED_WISH]. Then the
chief architect (architect) corrects the big plan and puts the seal (checkpoint
1 approval) on it. Once a requirement card (requirement) is written from it, the
seal must be older than that card; if anyone redraws a line, the seal breaks
[APPROVAL_OUTDATED] and the work goes back to this step.

**Step 2 — the requirement cards are written** · SWE.1, the scribe · seal 2

The foreman (ASPICE Agent) hands the sealed big plan and load drawings (approved
diagrams) to a village crew (framework plugin) with its way of working (method
*derive_requirements_plugin*) and three rulebooks (framework skills): how to
write a requirement card (*write_requirements_skill*), how to keep the village
dictionary (glossary, *define_glossary_terms_skill*), and how to make a
performance requirement measurable (*specify_nfr_measurement_skill*). The crew
writes the requirement cards at two levels. System-level cards come from every
pillar, joint and rule of the big plan, and software-level cards from every
participant and rule of the load drawings. Each software-level card names the
system-level card it refines, and each message of a load drawing becomes a test
condition (acceptance criterion) on a card. A step is written once, at the level
that details it. The inspectors (gates) check the requirement cards
against the big plan in both directions — every card names a part that exists,
every part has a card [UNCOVERED_NODE, UNCOVERED_EDGE] — that every card is
complete and every feature has a card for the events it must record (an
observability requirement), and that every special word is in the village
dictionary, once [check_glossary_gate]. The chief architect (architect) puts the
seal (checkpoint 2 approval) on the requirement cards; from then on, a card
changed after planning has started sends the work back to this step.

**Step 3 — materials and big pieces** · SWE.2, the planner · seal 3

First the materials (tech stack): the village crew (framework plugin
*derive_architecture_plugin*)
proposes steel, not wood, with a decision note (decision record, ADR) of the
options it weighed, and stops. The materials (tech stack) go kind by kind
(area) — stone, timber, mortar, crane — and every material kind (area) is
either chosen or struck off the list (not needed) with the reason, so none is
forgotten; the chief architect reads it as one table. Nothing is planned on materials without the
chief architect's (architect's) seal (checkpoint 3 approval). Then the crew
turns every pillar and joint of the big plan (diagram) into a described big
piece (component): what it carries (responsibility), its budget (memory,
response time, with units), its size, its modes (start-up, normal, degraded),
what it does in parallel (concurrency), and which requirement cards
(requirements) it fulfils. Every joint (interface) names what stands on its far
side and the mockup (test double) a unit test bench (unit test) can use instead
(framework skill *ensure_testability_skill*), and every big piece names its
assembly sheet (composition root), the one place where its real parts are
fitted. Every joint to an outside party (external interface), and every joint
from a big piece working where the product does not control it (*runs_in:
untrusted*, like a frontend in the visitor's browser), also names the
attacks the big piece of ours behind it must resist, from the framework's catalog of
five (security templates, *create_security_tests_skill*). The inspectors (gates) check one big piece per pillar and one joint per
line of the big plan, that every requirement card is fulfilled by some big
piece [UNMET_REQUIREMENT], and that every big piece has its
assembly sheet and every joint its mockup [check_testability_gate]. If the
materials change after the seal, the seal is withdrawn.

**Step 4 — the piece plans** · SWE.3, the craftsmen · no seal

Once the big pieces (components) pass, the foreman (ASPICE Agent) hands each
big piece to the craftsmen, along with their way of working (method
*derive_detailed_design_plugin*), the rulebook (framework skill
*write_detailed_design_skill*) and the drawing studio (plugin Archify). The
craftsmen split the big piece into beams (units) and write what each beam takes
and gives (inputs and outputs), with its limits (range and unit of measure,
*holds 0 to 5, counted*), the connections (calls) between beams, and the beam
settings (environment variables) the beams will read, each with what it means,
whether it is required and its valid values; then they
ask the drawing studio for two drawings: the piece drawing (structure diagram)
and, once a beam calls another, the load drawing (sequence diagram). The
inspectors (gates) check that every big piece has its piece plan (detailed
design), that every beam comes from its own piece drawing [UNKNOWN_ELEMENT], and
that beam labels are unique on the whole bridge [DUPLICATE_ID]. They also check
that no limits are written upside down [INVALID_RANGE], and that the connections
in the list, the lines in the piece drawing and the load drawing all agree
[UNDRAWN_CALL, UNSHOWN_CALL, UNDECLARED_CALL], and that every beam setting is
written in full, once [DUPLICATE_VARIABLE]. The piece plans are agreed at the
delivery desk (pull request, step 9). A correct piece plan moves the work to
step 5; a broken one goes back with a round of defect slips (findings, retry);
one that stays broken is handed to the chief architect (escalation) after 4
attempts.

**Step 5 — unit test benches and empty beams first** · SWE.4, the piece tester · no seal

The foreman (ASPICE Agent) works one big piece (component) at a time. The piece
tester's crew (plugin) gets the requirement cards (requirements), the piece plan
(detailed design) and the joints (interfaces), but never the beams themselves
(code). In one go (one commit) it saves the test plan (verification plan), a
unit test bench (unit test, *must hold 2 t*) for every acceptance criterion and
every limit, a bench for every attack its joints to an outside party name
(security test, *@security[input-validation]*), and one empty beam (stub) per
beam (unit) of the piece plan: the
right shape, nothing inside, each laid in the warehouse (*code_dir*) in a rack
(folder) named after its big piece. The inspectors (gates) load every bench
against the empty beams, and every new bench must say *does not hold*
[TEST_NOT_FAILING]; every beam of the piece plan must have its empty beam and
its bench [MISSING_STUB, MISSING_UNIT_TEST] — all in [verify_test_first_gate] —
and the test plan must be complete [check_verification_plan_gate]. When every
big piece has its benches, the work moves to step 6; broken work goes back to
the piece tester with a round of defect slips (findings, retry); work that stays
broken is handed to the chief architect (escalation) after 4 attempts.

**Step 6 — the beams themselves** · SWE.3 and SWE.4, the craftsmen · no seal

The craftsmen's crew (plugin) gets the piece plan (detailed design), the unit
test benches (unit tests) and the empty beams (stubs), and replaces each empty
beam with the beam itself (code) until every bench says *holds*, then tidies it
up (refactor). Each beam writes the events its observability requirement card
lists (log events, *emit_log_events_skill*); step 7 checks them. The craftsmen never touch a bench: one they think wrong goes
back to the piece tester as a defect slip (finding). The inspectors (gates)
check that no bench changed together with a beam [TEST_CHANGED_WITH_CODE] and
that no beam came before its bench [CODE_BEFORE_TEST] — both in
[verify_test_first_gate] — that every beam carries its beam label (*@unit*
marker) and every label belongs to a beam of the piece plans, in both
directions, and that every beam and bench lies, at any depth of the warehouse
(*code_dir*), in a rack (folder) named after its big piece
[UNIT_OUTSIDE_COMPONENT] — both in [verify_code_to_design_link_gate] — that
every beam carrying a card stamp (*@sdoc* marker) names a requirement card that
exists, that the workshop standards (lint, format and static-analysis tools)
pass with pinned versions [check_stack_commands_gate], that every beam setting
(environment variable) the beams read is declared, every declared one is read,
and every required one has a passing bench of its own [check_env_config_gate],
that every big piece facing an outside party has a passing bench for every
attack its joint names [verify_security_tests_gate], that the benches finish
within the time the test plan allows, each bench quick on its own
[check_time_budget_gate],
and that every bench
has a recorded result against the test plan (verification plan)
[verify_tests_to_requirements_link_gate, check_verification_plan_gate]. Broken
work goes back to the craftsmen with a round of defect slips (findings, retry);
work that stays broken is handed to the chief architect (escalation) after 4
attempts.

**Step 7 — big pieces alone, then joined** · SWE.5, the assembler · no seal

The assembler's crew (plugin *derive_integration_tests_plugin*, with the
rulebooks *verify_integration_skill* and *emit_log_events_skill*) first writes
the assembly schedule (integration section of the test plan): in which order
the big pieces (components) are joined, what must hold before each step, and
which tests run after it. Then, in one go with no beam (one test-only commit,
in the assembly yard, *integration_tests_dir*), it tests each big piece on its
own, through its joints (interfaces) only, with mockups (test doubles) on the
other side (*@component[web-app]*), and the big pieces joined along every route
(flow, an approved sequence diagram) of the big plan (*@flow[login]*), checking
on the way that the events every feature must record (log events) are
written. Then the craftsmen (coder) change the beams until every assembly test
says *holds*, and never touch an assembly test [TEST_CHANGED_WITH_CODE]. The
inspectors (gates) check that the schedule exists once assembly tests do and
joins every big piece [check_verification_plan_gate], that every big piece has
a passing test of its own and every step of the schedule a passing test
[verify_tests_to_components_link_gate], that every route has a passing
assembly test (integration test), every joint between two big pieces is
crossed by a tested route, and no assembly test fails
[verify_tests_to_flows_link_gate], and that every event of every observability
requirement card is named by a passing assembly test carrying the card stamp
(*@sdoc* marker) [verify_log_events_gate], and that the assembly tests finish
within the time the test plan allows [check_time_budget_gate]. Broken work goes back to the crew
whose work broke with a round of defect slips (findings, retry); work that
stays broken is handed to the chief architect (escalation) after 4 attempts.

**Step 8 — the whole bridge tested** · SWE.6, the bridge tester · seal 4

The bridge tester (crew *derive_software_tests_plugin*) writes the test plan's
(verification plan) page for the whole bridge and, in its own testing ground
(*software_tests_dir*), a bridge test (software-level test) for every
requirement card (requirement), stamped with its card stamp (*@sdoc[REQ-0049]*).
A card about the whole village (system level) is proved by a full-span test
(end-to-end test, the *e2e* suite), walked across the bridge from outside. A
measurable card (non-functional requirement, *opens within 200 ms*) is proved
by its instrument, which writes the value into the measurement log
(measurements file); a card about materials (constraint) is proved by the
materials seal. The bridge tester also hangs the alarms and gauges (alert,
dashboard and health-check definitions), each naming the card it watches. Then
the craftsmen (coder) change the beams until every bridge test holds, and never
touch a bridge test [TEST_CHANGED_WITH_CODE]. The inspectors (gates) check that
the page exists once bridge tests do [check_verification_plan_gate], that
every card has a passing bridge test in the right suite
[verify_software_tests_to_requirements_link_gate], that every measured value
meets its threshold [verify_nfr_thresholds_gate], that every observability
card has its alarm or gauge [check_observability_gate], and that one site
logbook (verification report) lists every beam, big piece, route and card with
its latest result and how long each test took, written from the current
results [check_verification_report_gate], and that the bridge tests finish
within the time the test plan allows [check_time_budget_gate]. Then the
quality auditor (person) gives seal 4 on the results: at the delivery desk the
auditor finds, card by card, every critical or security card this delivery
proves and every card whose test did not hold — the card, its bridge test told
as given, when, then by someone who never saw the card, the measured value
next to its threshold, and the result — and answers *achieved* or *not
achieved*; the other cards are only counted [verify_delivery_reviewed_gate].
The auditor judges what was wanted and whether it was achieved, never the
beams in between. Keeping the logbook for every official baseline comes with
the release steps [verify_release_evidence_gate].

**Step 9 — the delivery desk** · SUP.1, the quality auditor · no seal

The foreman (ASPICE Agent) brings the work to the delivery desk as one
delivery (pull request). The inspection round (CI run) runs every inspector
(gate) again, with the inspectors of the site's rulebook edition (framework
version, a pinned submodule) untouched and released
[verify_framework_integrity_gate]; no inspector can be sent home, because the
inspection round is required on the main branch, only a code owner may change
it, and it keeps every inspection step of the rulebook's model (the CI
template) as it is [verify_required_checks_gate]. A safety sweep (security scan) looks for
leaked secrets and weak materials (vulnerable dependencies)
[scan_security_gate], and the site's notes on the rulebook (framework feedback)
are complete [check_framework_feedback_gate]. A fellow craftsman (reviewer
agent), working from its own account and in a room of its own, never the
author, reviews every delivery from the first step on, with a checklist of what
the delivery holds; every beam plan (detailed design) is told as what happens
step by step by someone who never saw the cards, a gap in the plan marked ⚠.
The building in between is the crews' and the inspectors' (gates'): the
quality auditor (person) is called to the desk only where the auditor can
judge — the results (seal 4, step 8), every delivery that changes the big
plan (architecture) or the site's settings, and a question of what is wanted:
a gap in a beam plan that no card answers, a weakened test, a remark the
author disputed, or the fellow craftsman asks for the auditor. Never one
chosen by lot. At the desk the auditor finds the question in plain words —
what the delivery does, why the auditor is called — ticks one answer per
question and approves; a delivery that needs it waits until the approval is
on its latest version [verify_delivery_reviewed_gate].
At the desk's gate hangs the crossing sign (the *qf/merge* status): *wait*, with
what is still missing, or *cross* once every seal and inspector agree; the
foreman reads it there and lets a delivery through only on *cross*, never a
person. A
remark fixed before the delivery leaves the desk stays in the review; a fault
left unfixed becomes a fault note (non-conformance issue), followed up at the
release. This is where the *agreed* part of SWE.2 and SWE.3 is completed.

**Step 10 — the official baseline** · SUP.8, the librarian · no seal

The accepted delivery (pull request) joins the bridge (is merged). The rules
about deliveries live here: every delivery follows the village's naming of its
records (commit conventions) [check_commit_conventions_gate], nobody
rewrites the bridge's history without the librarian noticing at once (history
kept) [verify_history_kept_gate], every card, plan and beam the librarian keeps
(configuration item) is on the shelf [check_config_items_gate], no delivery
changes the big plan and a beam at once (track rule) [check_track_rule_gate],
and a delivery that changes the big plan contains no beams (code)
[verify_architecture_tests_gate]. For a release, the foreman brings one more
delivery: a baseline entry (release record) with its number, what changed and
the rulebook edition. The number is not chosen, it is worked out from the kind
of changes since the last baseline. Only after every inspector and the village
(step 11) have said yes does the librarian stamp the official baseline
(annotated release tag) [verify_baseline_gate], a stamp that never moves. Every
builder keeps a full copy of the bridge's records (a clone), so a lost library
can be rebuilt.

**Step 11 — the village crosses** · VAL.1, the village crosses · seal 5

A crew that knows only the village wishes (wishes), never the requirement
cards or the beams, writes the crossing scenarios (validation scenarios, *a
1-tonne cart crosses on market day*); every village wish has at least one, and
every scenario names a real wish [verify_acceptance_to_wishes_link_gate]. For a
release, the bridge (product) is set up on a site that looks like the real
river (staging): realistic data, the same connections to outside parties
(external systems). The crossings run there, and the crossing log (validation
record) says which bridge was set up and how every crossing went; every wish
the release touches has crossed, and none failed
[verify_release_evidence_gate]. The chief architect accepts or rejects the
release for the village, with a reason (checkpoint 5); the baseline is stamped
only after the acceptance, and its notice says who accepted on whose behalf. A
rejection comes back as a new or changed village wish.

**Step 12 — the repair book** · SUP.9, the repair book · no seal

Runs when a crack (defect) is found, not in the sequence. The crack goes into
the repair book as a crack entry (problem record) — what happens, where, how to
see it — and before anyone repairs it, why it happened, which cards and parts it
touches and how bad it is; a bad crack is announced to whoever else uses the
bridge [check_problem_record_gate]. A crack that cannot wait is repaired only
with the word of one of the few the village trusts with it
[check_urgent_fix_gate]. The tester first builds a crack bench (a failing test
naming the crack), the builder repairs until it passes, and the entry is
closed only with its bench on the bridge and the word of whoever found the
crack [verify_problem_closure_gate]. At every handover the repair book counts
the cracks by part and by how bad they were [report_problem_trends_gate].

**Step 13 — the change desk** · SUP.10, the change desk · no seal

Runs when the village (customer) changes its mind (*now wider*), not in the
sequence. The change is written up as a work order (change request): what, who
asks and why, then the village wishes, plans (diagram elements) and requirement
cards (requirements) it touches, the orders it waits for and its size
[check_change_record_gate]. The chief architect (architect) signs the work
order before anyone touches anything (*/approve-change*)
[verify_change_approval_gate]. Then it re-enters the normal steps where the
change begins — a new or changed village wish — and every delivery that builds
it names the order. Every card the order names exists, and an order that a
crack (problem) caused and that crack name each other [verify_change_trace_gate].
The order is closed only once its deliveries are on the bridge and whoever asked
for it says it is what they wanted; at every handover the open and finished
orders are listed [verify_change_closure_gate].


---

## 4. Base practices, final versions and gates

### 4.1 ASPICE base practices

Every ASPICE 4.1 base practice in scope, the final version of the practice that
fulfils it, and how the gates check it. A *Relies on* line means the check
belongs to another process group and is referenced, not repeated.

| ASPICE process | Base practice | Final version | How the gates check it |
|---|---|---|---|
| SWE.1 | BP1: Specify the software requirements | Requirements are **derived from the approved diagrams, at two levels**:<br>• **System level** — the picture of the system at a glance (an architecture, workflow, dataflow or lifecycle diagram): each node, edge and behavioural invariant produces a system-level requirement.<br>• **Software level** — the feature's sequence diagram, with each step in detail: each participant and behavioural invariant produces a software-level requirement, and each message produces an acceptance criterion.<br>A step is derived once, at the level that details it, so a flow drawn as a picture and as a sequence does not produce its requirements twice.<br><br>Every requirement follows the requirement schema and contains:<br>• **UID** — unique.<br>• **Level, kind and criticality** — as defined in BP2.<br>• **Statement** — one sentence.<br>• **Acceptance criteria** — at least one testable condition that proves the requirement is met, written as **Given** (the starting situation) / **When** (the action or event) / **Then** (the observable result). Example: *Given a user with 4 failed logins, When a 5th login fails, Then the account is locked.* Each criterion becomes at least one test.<br>• **Feasibility** — a short note on its technical feasibility.<br>• **Size** — its relative size on the T-shirt scale S, M, L or XL (see BP3).<br>• **Environment** — its impact on the operating environment, or "none".<br>• **Refines** — for software-level requirements, the UID of the parent system-level requirement.<br><br>A requirement of a non-functional kind also states its **metric**, **threshold** and **measurement method**.<br><br>In addition:<br>• Every requirement names, in its **Derived from** field, the diagram element it comes from.<br>• Every feature with runtime behaviour has a requirement of kind **observability**, stating which events it logs and which alerts or health checks watch it. | **Statement:** Requirement schema complete<br>**Evidence:** The requirement files<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every requirement has a unique UID and all schema fields; a requirement of a non-functional kind also has metric, threshold and measurement method<br>────────────────<br>**Statement:** Derived from an approved diagram<br>**Evidence:** Derived from fields + the approved diagrams<br>**Gate:** verify_requirements_to_diagram_link_gate<br>**What it verifies:** Every requirement names an existing diagram element, and every node, edge, participant and invariant of every diagram has at least one requirement of the diagram's level<br>────────────────<br>**Statement:** Observability specified<br>**Evidence:** Requirements of kind observability + the components of the architecture<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every component with runtime behaviour has at least one requirement of kind observability<br>────────────────<br>**Not checkable:** that each acceptance criterion faithfully reflects its diagram message — the architect confirms it at checkpoint 2 |
|  | BP2: Structure the software requirements | Every requirement states three attributes:<br>• **Level** — system or software.<br>• **Kind** — functional; a non-functional category (performance, security, usability, observability, …); a constraint; or an interface.<br>• **Criticality** — high, medium or low: the impact if the requirement is not met.<br><br>Every software-level requirement has a **Refines** field holding the UID of the system-level requirement it comes from (e.g. *Refines: REQ-0012*). System-level requirements have no **Refines** field: they are the roots of the tree.<br><br>System-level requirements come from the **system-level diagrams** (architecture, workflow, dataflow, lifecycle); software-level requirements come from the **feature's sequence diagram**. A requirement's level is the level of the diagram it is derived from.<br><br>Requirements are presented as a tree — system → software — ordered by criticality. | **Statement:** Level, kind and criticality<br>**Evidence:** The requirement files<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every requirement has a valid level, kind and criticality<br>────────────────<br>**Statement:** Tree system → software<br>**Evidence:** Refines fields<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every software-level requirement refines an existing system-level requirement; no self-reference, no cycle; system-level requirements have no Refines<br>────────────────<br>**Statement:** Level matches the diagram<br>**Evidence:** Level and Derived from fields + the diagram types<br>**Gate:** verify_requirements_to_diagram_link_gate<br>**What it verifies:** A system-level requirement derives from a system-level diagram, a software-level one from a sequence diagram<br>────────────────<br>**Statement:** Presented as a tree<br>**Evidence:** The report of the CI run<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report shows the requirements as a tree, ordered by criticality |
|  | BP3: Analyze the software requirements | Every requirement is analysed before it is agreed:<br>• **Diagram critique** — before requirements are derived, the diagram is checked for unlabelled edges, ambiguous flows and missing error paths.<br>• **Correctness** — its acceptance criteria are testable, and it only uses terms defined once in the glossary.<br>• **Technical feasibility** — its **Feasibility** field records whether it can be implemented, and under what conditions.<br>• **Interdependencies** — its relationship with other requirements is explicit through **Refines**.<br>• **Size** — an estimate of its relative size, on the T-shirt scale S, M, L or XL, as input for project planning. | **Statement:** Diagram critique (structural part)<br>**Evidence:** The diagram source, read through its adapter<br>**Gate:** check_diagram_contract_gate<br>**What it verifies:** No unlabelled edge or message, no dangling endpoint, no orphan node<br>────────────────<br>**Statement:** Correctness of terms<br>**Evidence:** The requirements + the glossary<br>**Gate:** check_glossary_gate<br>**What it verifies:** Every domain term used is defined exactly once in the glossary<br>────────────────<br>**Statement:** Feasibility, size, testable criteria<br>**Evidence:** The requirement files<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every requirement has a feasibility note, a size from S, M, L, XL, and acceptance criteria in Given/When/Then form<br>────────────────<br>**Not checkable:** ambiguous flows, missing error paths and the quality of the feasibility analysis — the architect reviews them at checkpoints 1 and 2 |
|  | BP4: Analyze the impact on the operating environment | Every requirement states, in its **Environment** field, its impact on the operating environment:<br>• **Elements affected** — the hardware, operating system, network or neighbouring systems it touches.<br>• **Impact** — what changes for each one (e.g. *opens port 443 towards the payment gateway*, *needs 200 MB of extra memory*).<br>• **None** — if it touches nothing outside the software, the field says "none" explicitly, so it is clear it was analysed and not forgotten. | **Statement:** Environment impact stated<br>**Evidence:** The Environment field of every requirement<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every requirement has an Environment field naming affected elements and their impact, or none<br>────────────────<br>**Not checkable:** that the impact analysis is right — the architect reviews it at checkpoint 2 |
|  | BP5: Ensure consistency and establish bidirectional traceability | Every software requirement is traceable in both directions:<br>• **To the system requirements** — through its **Refines** field. In the other direction, every system requirement is refined by at least one software requirement.<br>• **To the system architecture** — through its **Derived from** field, which names the diagram element it comes from. In the other direction, every diagram element is covered by at least one requirement.<br>• **Consistency** — no link points to a requirement or element that does not exist.<br><br>A report generated on every CI run shows these links for every requirement, together with the tests and code linked to it and their latest pass/fail. | **Statement:** Requirements ↔ architecture<br>**Evidence:** Derived from fields + the diagram elements<br>**Gate:** verify_requirements_to_diagram_link_gate<br>**What it verifies:** Every requirement names an existing element, and every element is covered by at least one requirement<br>────────────────<br>**Statement:** Software ↔ system requirements<br>**Evidence:** Refines fields<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every software requirement refines an existing system requirement, and every system requirement is refined by at least one software requirement<br>────────────────<br>**Statement:** Report generated<br>**Evidence:** The report of the CI run<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report exists for the run and shows every requirement's links, tests, code and latest pass/fail |
|  | BP6: Communicate the agreed software requirements and the impact on the operating environment | Requirements are agreed and communicated through the repository:<br>• **Diagram approval** — the diagram is approved by a human before the requirements are derived from it, and that approval is recorded in the repository.<br>• **Approval of the derived requirements** — the architect approves the requirements the agent derived from the diagram, confirming they say what was meant, before any design or code starts. The approval is recorded in the repository.<br>• **What the person reads** — the diagrams are approved on a review page showing their pictures, rules and wish links, the requirements on a review page rendered from the committed files, never written by hand: the requirements as a tree with every field, what changed since the previous approval marked. Each approval covers what the person saw; that of the requirements also the diagrams they are derived from.<br>• **Agreement** — a requirement reaches the main branch only through a pull request approved by a reviewer other than its author. Merged means agreed.<br>• **Communication** — the pull request notifies the reviewers, and the report generated on every CI run (BP5) shows anyone the agreed requirements and their **Environment** impact.<br>• **Baseline** — every release tag records which requirements were agreed at that moment. | **Statement:** Diagram approved before derivation<br>**Evidence:** The recorded diagram approval + the first commit of the derived requirements<br>**Gate:** verify_diagram_approval_gate<br>**What it verifies:** The first approval is dated before the requirements were derived, the latest covers the current diagrams and their pictures, each committed with its diagram<br>────────────────<br>**Statement:** Requirements approved before design<br>**Evidence:** The recorded requirements approval + the first design or code commit<br>**Gate:** verify_requirements_approval_gate<br>**What it verifies:** The architect's approval exists and is dated before any design or code commit, and it covers the review page as the requirements render it now and the diagrams they are derived from<br>────────────────<br>**Statement:** Agreed through a reviewed pull request<br>**Evidence:** Branch protection + review records<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** Requirements reach the main branch only through an approved pull request<br>────────────────<br>**Relies on:** SUP.8 BP5 for the release baseline (verify_baseline_gate) — no SWE gate of its own |
| SWE.2 | BP1: Specify the static aspects of the software architecture | The architecture is built **from the approved architecture diagram** (flowchart), and documented in one document that follows the architecture model:<br>• **Components** — each node of the diagram is a software component, with its responsibility.<br>• **Interfaces** — each labelled edge is an interface between components; the edges that cross the system boundary are the external interfaces.<br>• **Relationships** — the edges show how the components depend on and connect to each other.<br>• **Link to the wishes** — every element of the diagram names the wish it comes from (e.g. *wish: W-03*), so every wish can be followed into the architecture and every element can be justified by a wish.<br>• **Diagram as source of truth** — the document never copies or redraws the approved diagram: every component and interface names the diagram element it comes from (e.g. *derived_from: auth-flow#auth-service*), and every node and edge of the diagram is one of them. If prose and diagram disagree, the diagram wins.<br><br>Every component is justified by the software requirements, functional and non-functional, that it serves (see BP4). | **Statement:** Architecture built from the approved diagram<br>**Evidence:** The architecture document + the approved diagram source<br>**Gate:** check_design_contract_gate<br>**What it verifies:** Every diagram node is a documented component with a responsibility, every labelled edge an interface, and the boundary-crossing edges are marked as external<br>────────────────<br>**Statement:** Diagram as source of truth<br>**Evidence:** The derived_from link of every component and interface + the approved diagram source<br>**Gate:** check_design_contract_gate<br>**What it verifies:** Every component and interface comes from an element of the approved diagram, and every node and edge is one of them<br>────────────────<br>**Not checkable:** that the prose agrees with the diagram — the reviewer checks it at the pull request<br>────────────────<br>**Statement:** Linked to the wishes<br>**Evidence:** The wish link of every diagram element + the wishes document<br>**Gate:** verify_diagram_to_wishes_link_gate<br>**What it verifies:** Every diagram element names an existing wish<br>────────────────<br>**Statement:** Components justified by requirements<br>**Evidence:** Derived from fields<br>**Gate:** verify_requirements_to_diagram_link_gate<br>**What it verifies:** Every component serves at least one requirement |
|  | BP2: Specify the dynamic aspects of the software architecture | The run-time behaviour is described **from the approved behaviour diagrams**:<br>• **Behaviour and interaction** — every relevant flow is an approved sequence diagram. Its participants are the components of the architecture diagram, and its messages show how they interact.<br>• **Software modes** — each component lists its modes and the transitions between them (e.g. *start-up → normal → degraded*).<br>• **Concurrency** — each component states what runs in parallel, which resources are shared and how access to them is coordinated (e.g. *sign-ins run in parallel; the failure counter is updated atomically*).<br><br>The document never copies or redraws the sequence diagrams. Modes and concurrency may be declared "not applicable" with a reason (e.g. *a single-threaded script with one mode*). | **Statement:** Behaviour from approved diagrams<br>**Evidence:** Sequence and state diagrams of the architecture<br>**Gate:** check_diagram_contract_gate<br>**What it verifies:** Every participant of every sequence diagram is a node of the architecture diagram, and so a component — checked on the diagrams themselves, before the architect approves them at checkpoint 1<br>────────────────<br>**Statement:** Modes and concurrency stated<br>**Evidence:** The modes and concurrency of every component<br>**Gate:** check_design_contract_gate<br>**What it verifies:** Every component states both, or declares each not applicable with a reason, and every transition goes to one of its own modes<br>────────────────<br>**Not checkable:** that the described behaviour is correct — the architect approves it at checkpoint 1 |
|  | BP3: Analyze the software architecture | The architecture is analysed before it is agreed:<br>• **Diagram critique** — the architecture diagram is checked for missing trust boundaries, components with overlapping responsibilities, ambiguous or bidirectional flows, and missing cross-cutting concerns (observability, security).<br>• **Technical aspects** — each component states its **resource budget** (e.g. time, memory, throughput), with value and unit, inside the architecture document.<br>• **Design decisions** — every non-obvious decision is recorded in an ADR with its rationale and the alternatives rejected, and is referenced from the code it affects.<br>• **Tech stack** — the first design decision: every tool the product takes from outside, one row per tool in its area (e.g. *language: Java 21*, *llm: not needed — the product generates no text*), every area either chosen with an exact version or marked not needed with the reason, chosen against the alternatives in a decision record and approved by the architect (checkpoint 3) before any component is designed.<br>• **Size** — each component carries a relative size (S, M, L or XL) as input for project planning, as requirements do in SWE.1 BP3. | **Statement:** Diagram critique (structural part)<br>**Evidence:** The diagram source, read through its adapter<br>**Gate:** check_diagram_contract_gate<br>**What it verifies:** No unlabelled edge, no dangling endpoint, no orphan node<br>────────────────<br>**Statement:** Budget and size per component<br>**Evidence:** The architecture document<br>**Gate:** check_design_contract_gate<br>**What it verifies:** Every component has a resource budget with value and unit, and a size from S, M, L, XL<br>────────────────<br>**Statement:** Decisions recorded<br>**Evidence:** ADR files + ADR markers in the code<br>**Gate:** verify_decision_records_gate<br>**What it verifies:** Every ADR marker resolves to an existing ADR file<br>────────────────<br>**Not checkable:** missing trust boundaries, overlapping responsibilities and missing cross-cutting concerns — the architect reviews them at checkpoint 1<br>────────────────<br>**Statement:** Tech stack decided<br>**Evidence:** The stack file + its decision record<br>**Gate:** check_stack_decision_gate<br>**What it verifies:** The stack follows *stack.v2* with exact versions, its decision record exists, every area has a tool or is marked not needed with its reason, and the areas the framework gives name its tools<br>────────────────<br>**Statement:** Tech stack approved first<br>**Evidence:** The recorded approval of checkpoint 3 + the first component design<br>**Gate:** verify_stack_approval_gate<br>**What it verifies:** The architect approved the current stack before any component was designed |
|  | BP4: Ensure consistency and establish bidirectional traceability | The architecture and the software requirements are traceable in both directions through the **Derived from** links described in SWE.1 BP5 (every requirement names the diagram element it comes from, every diagram element is covered by at least one requirement, and no link points to something that does not exist). In addition:<br>• **Acceptance criteria** — the architecture states which component meets each software requirement (*meets: [REQ-0011]*), and with it every acceptance criterion of that requirement; since a requirement holds one behaviour (SWE.1), the requirement is the right grain. It is approved before implementation. | **Statement:** Requirements ↔ architecture<br>**Evidence:** Derived from fields + the diagram elements<br>**Gate:** verify_requirements_to_diagram_link_gate<br>**What it verifies:** As in SWE.1 BP5: both directions, no dangling link<br>────────────────<br>**Statement:** Acceptance criteria assigned<br>**Evidence:** The meets list of every component + the software requirements<br>**Gate:** check_design_contract_gate<br>**What it verifies:** Every software requirement, with its acceptance criteria, is met by a component, and no component meets a requirement that does not exist<br>────────────────<br>**Statement:** Approved before implementation<br>**Evidence:** The recorded diagram approval + the first code commit<br>**Gate:** verify_diagram_approval_gate<br>**What it verifies:** The architecture approval is dated before any implementation commit |
|  | BP5: Communicate the agreed software architecture | The architecture is agreed and communicated through the repository:<br>• **Own track** — a pull request changes either the architecture or a feature, never both; architecture changes go on their own branch and are reviewed on their own.<br>• **Diagram approval** — the architecture diagrams are approved by a human before anything is derived from them, and that approval is recorded in the repository (as in SWE.1 BP6).<br>• **Agreement** — the pull request is approved by the architecture's owners. Merged means agreed.<br>• **Communication** — the merged architecture document, with its diagrams, is the reference every feature builds on.<br>• **Baseline** — every release tag records which architecture was agreed at that moment. | **Statement:** Own track<br>**Evidence:** The paths changed by each pull request + its branch<br>**Gate:** check_track_rule_gate<br>**What it verifies:** No pull request changes both architecture and feature paths; architecture changes come from an architecture branch<br>────────────────<br>**Statement:** Diagrams approved<br>**Evidence:** The recorded diagram approvals<br>**Gate:** verify_diagram_approval_gate<br>**What it verifies:** Every architecture diagram has a recorded human approval before anything is derived from it<br>────────────────<br>**Statement:** Approved by the architecture owners<br>**Evidence:** Review records + code owners of the architecture<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** Every architecture pull request is approved by a person among the architecture's owners<br>────────────────<br>**Relies on:** SUP.8 BP5 for the release baseline (verify_baseline_gate) — no SWE gate of its own |
| SWE.3 | BP1: Specify the static aspects of the detailed design | Every component has its own detailed-design document, which every feature that changes the component keeps up to date:<br>• **Units** — the software units the component is made of, each with its responsibility.<br>• **Interfaces** — the interfaces of each unit. For every input and output, its type, its **valid range** and its **unit of measure** (e.g. *temperature: number, 0 to 150, °C*).<br>• **Relationships** — how the units depend on and call each other.<br>• **From the diagrams** — every unit appears in its component's design diagram, drawn at this stage and agreed at the pull request (SWE.3 BP5: the reviewer agent; a person only for a question of what is wanted). The document never copies or redraws the diagram: every unit names the node it comes from (e.g. *derived_from: auth-service#check-credentials*), and every node is a unit.<br><br>Inputs and outputs that are not numeric declare range and unit as "not applicable". | **Statement:** Every component has a detailed design<br>**Evidence:** The detailed-design documents + the architecture components<br>**Gate:** check_detailed_design_contract_gate<br>**What it verifies:** Every architecture component has its detailed-design document<br>────────────────<br>**Statement:** Interfaces with range and unit<br>**Evidence:** The unit interfaces<br>**Gate:** check_detailed_design_contract_gate<br>**What it verifies:** Every numeric input and output has type, valid range and unit; non-numeric ones declare not applicable<br>────────────────<br>**Statement:** Units from the design diagram<br>**Evidence:** The derived_from link of every unit + the component's design diagram<br>**Gate:** check_detailed_design_contract_gate<br>**What it verifies:** Every unit comes from a node of its component's design diagram, and every node is a unit |
|  | BP2: Specify the dynamic aspects of the detailed design | The detailed design describes how the units of a component interact:<br>• **Interactions** — every relevant interaction between units is a sequence diagram agreed at the pull request (SWE.3 BP5), consistent with the component's behaviour in the architecture (SWE.2 BP2: the architecture shows how components behave and interact in approved sequence diagrams, including their modes and concurrency).<br>• **Link to requirements** — each message in those diagrams corresponds to an acceptance criterion of a requirement (SWE.1 BP1: requirements are derived from approved diagrams, and each message in a sequence diagram produces an acceptance criterion), so every step of the behaviour traces back to a requirement.<br><br>The document never copies or redraws these diagrams; it names them. | **Statement:** Interactions as sequence diagrams<br>**Evidence:** The detailed-design sequence diagrams<br>**Gate:** check_detailed_design_contract_gate<br>**What it verifies:** Every relevant interaction is a sequence diagram that names only declared units, consistent with the architecture's flows<br>────────────────<br>**Not checkable:** that each message corresponds to the right acceptance criterion — the architect confirms requirements at checkpoint 2 |
|  | BP3: Develop the software units | Every software unit is developed consistently with its detailed design and according to the coding principles:<br>• **Link to the design** — every source file states, with a marker, the unit it implements (e.g. *@unit[parse-csv]*). Every unit in the detailed design is implemented by at least one source file.<br>• **Coding principles** — the lint, format and static-analysis tools the product declares, with pinned versions, pass with zero errors.<br>• **One folder per component** — every file with a unit marker lies, at any depth, in a folder named after the unit's component (e.g. *src/main/java/com/acme/auth_service/Login.java*), so the code's structure mirrors the architecture; the rest of the path follows the stack's own conventions. | **Statement:** Code ↔ design units<br>**Evidence:** Unit markers in the source files + the detailed designs<br>**Gate:** verify_code_to_design_link_gate<br>**What it verifies:** Every source file names an existing unit, and every unit is implemented by at least one source file<br>────────────────<br>**Statement:** Coding principles<br>**Evidence:** The lint, format and static-analysis commands declared with pinned versions<br>**Gate:** check_stack_commands_gate<br>**What it verifies:** Each declared command runs with its pinned version and passes with zero errors<br>────────────────<br>**Statement:** One folder per component<br>**Evidence:** The paths of the files with unit markers + the detailed designs<br>**Gate:** verify_code_to_design_link_gate<br>**What it verifies:** Every file with a unit marker has its unit's component id as a segment of its path |
|  | BP4: Ensure consistency and establish bidirectional traceability | The detailed design, the code and the requirements are traceable to each other:<br>• **Detailed design ↔ architecture** — every detailed design belongs to a component in the architecture, and every component in the architecture has its detailed design.<br>• **Code ↔ detailed design** — the unit markers in the code (SWE.3 BP3: every source file names its unit, and every unit is implemented) link each unit to its code in both directions.<br>• **Code ↔ requirements** — every source file that implements a requirement carries that requirement's marker (e.g. *@sdoc[REQ-0047]*), and no marker names a requirement that does not exist.<br>• **Detailed design ↔ requirements** — there is no separate link. It comes from combining the other links (unit → code → requirement), which avoids the redundancy ASPICE warns against. | **Statement:** Detailed design ↔ architecture<br>**Evidence:** The detailed-design documents + the architecture components<br>**Gate:** check_detailed_design_contract_gate<br>**What it verifies:** Every detailed design belongs to an existing component, and every component has one<br>────────────────<br>**Statement:** Code ↔ units and requirements<br>**Evidence:** Unit and requirement markers in the source files<br>**Gate:** verify_code_to_design_link_gate<br>**What it verifies:** Every unit is linked to its code in both directions, every requirement-implementing file carries an existing requirement marker, and no marker is orphan |
|  | BP5: Communicate the agreed software detailed design and the developed software units | The detailed design and the code are agreed and communicated through the repository:<br>• **Agreement** — every pull request that changes a detailed design or code is reviewed by a **reviewer agent** that is not its author, with the review checklist completed (correctness, style, traceability, and logging for a change with code). The person is not asked to review the build: they decide what is wanted and whether it was achieved. A **person** answers, on a review in plain words, one answer per question, a question of what is wanted — a gap a story of the design marks that no requirement answers, a weakened test, a finding closed without a change, the reviewer agent's request, a change of the product's settings — and approves every architecture pull request; the results of the build come to them at checkpoint 4 (SWE.6 BP5). Merged means agreed.<br>• **Communication** — the pull request notifies the reviewers, and the merged documents and code are the reference for everyone.<br>• **Baseline** — every release tag records which detailed design and which code were agreed at that moment. | **Statement:** Reviewed by an agent that is not the author<br>**Evidence:** The pull request's review record<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** Every merged pull request has an approving review from a reviewer agent different from its author, with the checklist completed<br>────────────────<br>**Statement:** A person's answer where they can judge<br>**Evidence:** The pull request's files + the review record, its stories and their gaps + the person's answers and approval<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** Every architecture pull request and every one asking a question of what is wanted has a person's approval of its head, with every question answered yes<br>────────────────<br>**Not checkable:** the quality of the review itself — the person's review checks it where it matters |
| SWE.4 | BP1: Specify software unit verification measures | Every software unit has its verification measures specified before its code is written:<br>• **Verification plan** — one plan, with a section per level (unit, integration, software, validation). For unit verification it states the techniques, the pass/fail criteria, the entry and exit criteria, and the infrastructure needed (e.g. *test runner, mocks*).<br>• **From the acceptance criteria** — every unit's tests are derived from the acceptance criteria of the requirements it implements (SWE.1 BP1: each criterion is a Given/When/Then condition, derived from a message in the diagram).<br>• **Test first, by an independent tester** — the tester, who never sees the code, commits the unit tests of a batch together with one **stub** per unit (generated from the detailed design: signature and a default return) in one test-only commit, and every new test fails on that commit. The coder then replaces the stubs with the real units until the tests pass, and never edits a test. CI checks the order, the failure and that no test changes together with code. | **Statement:** Defined in the plan<br>**Evidence:** The unit section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section exists with techniques, pass/fail criteria, entry and exit criteria and infrastructure<br>────────────────<br>**Statement:** Test first<br>**Evidence:** The commit history of each pull request + the test results per commit<br>**Gate:** verify_test_first_gate<br>**What it verifies:** Every unit has a stub and a test in a test-only commit; on that commit every new test fails or errors, never passes (red run), except a new test of a unit already built, which guards it; no test is committed after the first file of its unit; no test changes together with code; each test is judged at the last test-only commit that changed it<br>────────────────<br>**Not checkable:** that the tests are derived meaningfully from the acceptance criteria — left to the reviewer |
|  | BP2: Select software unit verification measures | The unit tests to run are chosen by documented rules:<br>• **Selection criteria** — the verification plan (SWE.4 BP1: one document in the product, with a section per level: unit, integration, software, validation) states which unit tests run and when (e.g. *every unit test on every pull request*).<br>• **Regression** — every unit test runs again on every change, so a change cannot silently break what already worked. While working, the coder first runs the unit tests traced to the change: those carrying the *@unit* or *@component* marker of each changed file, each with the reason it was selected (a changed file that traces to no unit, e.g. a configuration or build file, runs every unit test).<br>• **Fast by design** — the plan states the unit suite's time budget on CI (default: *2 minutes for the suite, 0.5 s per test*); the tests run in parallel and test each behaviour once, at the lowest level that can show it, so the full run stays affordable on every change. A budget looser than the default states why.<br>• **Coverage of the release** — every unit in the release has at least one selected test, and the tests reach the minimum code coverage the plan declares (e.g. *80 % of lines*). CI checks both. | **Statement:** Selection, regression and coverage defined<br>**Evidence:** The unit section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section states the selection, the regression rule and the minimum code coverage<br>────────────────<br>**Statement:** Every unit in the release has a test<br>**Evidence:** Unit markers in the tests + the units of the release<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** Every unit in the release has at least one selected test<br>────────────────<br>**Statement:** Coverage reached<br>**Evidence:** The coverage result of the declared command<br>**Gate:** check_stack_commands_gate<br>**What it verifies:** The measured code coverage meets the minimum declared in the plan<br>────────────────<br>**Statement:** Within the time budget<br>**Evidence:** Each suite's run time + each test's JUnit time<br>**Gate:** check_time_budget_gate<br>**What it verifies:** Every suite and every unit test ran within the plan's budget, or the default; a looser budget gives its reason |
|  | BP3: Verify the software units | Every unit test selected by the verification plan runs on every CI run, and its result is recorded:<br>• **Run** — CI runs the unit tests with the test command the product declares.<br>• **Pass** — every selected test passes, and a failing test blocks the merge. The unit's security tests run with them (e.g. *rejects malformed input*).<br>• **Recorded results** — every run stores a machine-readable result for each test (pass or fail, duration, and which test it belongs to; e.g. *a JUnit XML file*), kept for every release. | **Statement:** Unit tests pass and are recorded<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** The tests ran with the declared command, every selected unit test has a result, and it passed<br>────────────────<br>**Statement:** Results kept per release<br>**Evidence:** Artifacts of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every release has its unit-test results stored |
|  | BP4: Ensure consistency and establish bidirectional traceability | Unit tests, units and results are traceable to each other:<br>• **Tests ↔ units** — every unit test names, with a marker, the unit it verifies (e.g. *@unit[parse-csv]*), and every unit in the detailed design has at least one test.<br>• **Results ↔ tests** — every recorded result names the test that produced it (SWE.4 BP3: every run stores a pass/fail result per test), and every selected test has a result in every run.<br>• **Consistency** — no marker names a unit that does not exist. | **Statement:** Tests ↔ units<br>**Evidence:** Unit markers in the tests + the detailed designs<br>**Gate:** verify_code_to_design_link_gate<br>**What it verifies:** Every unit test names an existing unit, and every unit has at least one test<br>────────────────<br>**Statement:** Results ↔ tests<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** Every result belongs to an existing test, and every selected test has a result |
|  | BP5: Summarize and communicate the results | The results of unit verification are summarised and communicated on every CI run:<br>• **Summary** — the report generated on every CI run (SWE.1 BP5: one report showing, for every requirement, its links, tests and code, with the latest pass/fail) includes, per unit, how many tests passed and failed and the code coverage reached.<br>• **Communication** — the summary appears in the pull request's CI run, where the author and reviewers see it, and is kept as an artifact for every release. | **Statement:** Unit summary generated<br>**Evidence:** The report of the CI run<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report contains, per unit, the passed and failed tests and the coverage reached<br>────────────────<br>**Statement:** Kept for every release<br>**Evidence:** Artifacts of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every release tag has its report stored |
| SWE.5 | BP1: Specify software integration verification measures | Integration tests are specified before components are integrated:<br>• **Integration order** — the integration section of the verification plan (SWE.4 BP1: one document with a section per level) states the order in which components are integrated, and what must be true before each step (e.g. *storage before api; database migrated*).<br>• **From the architecture** — every interface between components, and every approved sequence diagram in the architecture (SWE.2 BP1–BP2: components, interfaces and behaviour diagrams), has at least one integration test.<br>• **Criteria and infrastructure** — each integration test states its technique, its pass/fail criteria, its entry and exit criteria, and the infrastructure it needs (e.g. *test database in a container*). | **Statement:** Defined in the plan<br>**Evidence:** The integration section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section states the integration order with preconditions, techniques, criteria, entry and exit criteria and infrastructure; the order names existing components<br>────────────────<br>**Statement:** Every interface and flow has an integration test<br>**Evidence:** Flow markers in the integration tests + the interfaces and sequence diagrams of the architecture<br>**Gate:** verify_tests_to_flows_link_gate<br>**What it verifies:** Every interface between components and every approved sequence diagram has at least one integration test |
|  | BP2: Specify verification measures for verifying the software component behavior | Every component is verified on its own, against what the architecture says it does:<br>• **Component tests** — each component has tests that exercise it through its own interfaces, as a black box (SWE.2 BP1–BP2: each component's responsibility, interfaces and behaviour diagrams). Every component test names its component with a marker (e.g. *@component[billing]*).<br>• **In the plan** — the integration section of the verification plan (SWE.4 BP1) states, for these tests, their technique, their pass/fail criteria, their entry and exit criteria, and the infrastructure they need (e.g. *a stub for the external payment service*). | **Statement:** Component tests exist<br>**Evidence:** Markers *@component[...]* in the tests + the component list in the architecture<br>**Gate:** verify_tests_to_components_link_gate<br>**What it verifies:** Every component in the architecture has ≥ 1 test with its marker, and no marker names a component that does not exist<br>────────────────<br>**Statement:** Defined in the plan<br>**Evidence:** The integration section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section exists, with technique, criteria, entry/exit and infrastructure filled in<br>────────────────<br>**Not checkable:** that the test is really black-box — left to the reviewer (SWE.3 BP5 checklist) |
|  | BP3: Select verification measures | The integration and component tests to run are chosen by documented rules:<br>• **Selection per step** — for each step of the integration order (SWE.5 BP1: the order in which components are integrated), the integration section of the verification plan states which integration tests run (e.g. *after integrating storage: every storage–api test*).<br>• **Regression** — every integration and component test runs again on every change, within the integration suite's time budget (default: *5 minutes*). While working, the coder first runs those involving the changed components: the tests marked with a changed component or one joined to it by an interface, and the integration tests of the flows those components take part in. Each tests an interaction, never a rule a unit test already shows.<br>• **Coverage of the release** — every integration step and every component in the release has at least one selected test. | **Statement:** Selection per step and regression<br>**Evidence:** The integration section of the plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** Every step of the integration order has its selection, and the regression rule exists<br>────────────────<br>**Statement:** Coverage of the release<br>**Evidence:** Markers *@component[...]* + integration order + the run's results<br>**Gate:** verify_tests_to_components_link_gate<br>**What it verifies:** Every step and every component has ≥ 1 test, and it ran<br>────────────────<br>**Not checkable:** whether the selection is good — left to the reviewer |
|  | BP4: Integrate the software elements and perform the integration verification | The software is integrated step by step and verified at each step:<br>• **Integration** — components are integrated in the order and with the preconditions the verification plan states (SWE.5 BP1: integration order and preconditions per step), through the interfaces the architecture defines.<br>• **Integration tests** — after each step, the selected integration tests run (SWE.5 BP3: selection per step) and must pass. A failing test blocks the merge.<br>• **Logging verified** — for every requirement of kind observability (SWE.1 BP1), an integration test checks that the expected log events are emitted with their required fields (e.g. *start, end and error events carrying the requirement UID*).<br>• **Recorded results** — every run stores a pass/fail result for each integration test, linked to its test (SWE.4 BP3: one machine-readable result per test). | **Statement:** Every integration step verified<br>**Evidence:** The plan's integration order and selections + the integration suite's result file<br>**Gate:** verify_tests_to_components_link_gate<br>**What it verifies:** Every step of the order has at least one passing test among its selection<br>────────────────<br>**Statement:** Integration tests pass and are recorded<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_flows_link_gate<br>**What it verifies:** The integration suite wrote its results, and every integration test in them passed<br>────────────────<br>**Statement:** Logging verified<br>**Evidence:** Observability requirements + their tests (event names and required fields)<br>**Gate:** verify_log_events_gate<br>**What it verifies:** Every observability requirement has a passing integration test carrying its *@sdoc* marker and naming each of its events<br>────────────────<br>**Not checkable:** that the test checks the content of the logs meaningfully, beyond their presence — left to the reviewer |
|  | BP5: Perform the software component verification | The component tests run, and their results are recorded:<br>• **Run** — on every CI run, the component tests selected for the release (SWE.5 BP3: selection per integration step) run and must pass. A failing test blocks the merge.<br>• **Recorded results** — each component test's pass/fail result is stored, linked to its test and to its component (SWE.5 BP2: every component test names its component with a marker). | **Statement:** Component tests pass<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_components_link_gate<br>**What it verifies:** Every component has a passing component test, and every integration result passed (verify_tests_to_flows_link_gate)<br>────────────────<br>**Statement:** Results linked to the component<br>**Evidence:** The result file + the *@component[...]* markers<br>**Gate:** verify_tests_to_components_link_gate<br>**What it verifies:** Every result belongs to a test marked with an existing component |
|  | BP6: Ensure consistency and establish bidirectional traceability | Integration and component tests are traceable to the architecture, the detailed design and their results:<br>• **Tests ↔ architecture** — every component test names its component (SWE.5 BP2: marker *@component[...]*), and every integration test names, with a marker, the flow it verifies (e.g. *@flow[checkout]*, where *checkout* is an approved sequence diagram). Every component and every approved sequence diagram has at least one test.<br>• **Tests ↔ detailed design** — tests that exercise interactions between units name those units (SWE.4 BP4: marker *@unit[...]*).<br>• **Results ↔ tests** — every recorded result names the test that produced it (SWE.4 BP3: one result per test).<br>• **Consistency** — no marker names a component, flow or unit that does not exist. | **Statement:** Every component and flow has a test<br>**Evidence:** *@component[...]* and *@flow[...]* markers + the components and sequence diagrams of the architecture<br>**Gate:** verify_tests_to_components_link_gate (components) · verify_tests_to_flows_link_gate (flows, new)<br>**What it verifies:** Every component and every approved sequence diagram has ≥ 1 test, and no marker names one that does not exist<br>────────────────<br>**Statement:** Tests linked to units<br>**Evidence:** *@unit[...]* markers in the tests<br>**Gate:** verify_code_to_design_link_gate<br>**What it verifies:** No marker names a unit that does not exist<br>────────────────<br>**Statement:** Results linked to tests<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** Every result belongs to an existing test, and every selected test has a result |
|  | BP7: Summarize and communicate the results | The results of component and integration verification are summarised and communicated **the same way as unit results** (SWE.4 BP5: a summary in the report generated on every CI run, shown in the pull request and kept for every release), extended to these levels:<br>• **Summary** — the generated report includes how many tests passed and failed **per component, per integration step and per flow**.<br>• **Communication** — as in SWE.4 BP5, the summary appears in the pull request's CI run and is kept as an artifact for every release. | **Statement:** Summary generated<br>**Evidence:** The report of the CI run<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report exists for the run, generated from the current results, with the component, integration-step and flow sections<br>────────────────<br>**Statement:** Kept for every release<br>**Evidence:** Artifacts of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every release tag has its report stored |
| SWE.6 | BP1: Specify verification measures for the software verification | The integrated software is verified against every requirement of both levels (SWE.1 BP2: **Level** — system or software), because the software is the whole product. Tests are specified in advance:<br>• **Functional requirements** — every requirement has at least one software-level test that checks its acceptance criteria (SWE.1 BP1: Given/When/Then conditions), and the test names it with its marker (e.g. *@sdoc[REQ-0047]*).<br>• **Non-functional requirements** — every requirement of a non-functional kind is checked by the instrument its **measurement method** names (e.g. *a performance benchmark*), against its **threshold**.<br>• **System-level requirements** — verified by tests of the whole product from the outside (e.g. *an end-to-end test that places an order and checks that the invoice arrives within one minute*). A product without system-level requirements needs no such tests.<br>• **In the plan** — the software section of the verification plan (SWE.4 BP1: one document with a section per level) states the techniques, the pass/fail criteria, the entry and exit criteria, the order in which tests run, and the environment needed (e.g. *the software deployed in a test environment with sample data*). | **Statement:** Every requirement has its software-level test<br>**Evidence:** *@sdoc[...]* markers in the software-level tests (the folder *software_tests_dir*)<br>**Gate:** verify_software_tests_to_requirements_link_gate<br>**What it verifies:** Every requirement, system or software level, has ≥ 1 passing software-level test with its marker — system-level ones in the *e2e* suite, software-level ones in the *software* suite; a constraint is proved by the materials seal, a measured requirement by its measured value (BP3) — and no marker names a requirement that does not exist<br>────────────────<br>**Statement:** Non-functional requirements have their instrument<br>**Evidence:** The measurement method in the requirement + the named test or benchmark<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** The instrument named in each measurement method exists<br>────────────────<br>**Statement:** Defined in the plan<br>**Evidence:** The software section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section exists, with techniques, criteria, entry/exit, order and environment filled in<br>────────────────<br>**Not checkable:** that the test really covers every acceptance criterion of the requirement — left to the reviewer |
|  | BP2: Select verification measures | The software-level tests to run are chosen **the same way as unit tests** (SWE.4 BP2: selection criteria, regression and release coverage, documented in the verification plan), applied to this level:<br>• **Selection and regression** — every software-level test runs again on every change, within the software suite's time budget (default: *10 minutes*). While working, the coder first runs those of the requirements the changed components meet, or the changed code names (*@sdoc* markers). Each acceptance case is tested once, from the outside.<br>• **Coverage of the release** — every requirement in the release, system or software level, has at least one selected software-level test. | **Statement:** Selection and regression defined<br>**Evidence:** The software section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section states the selection and the regression rule<br>────────────────<br>**Statement:** Coverage of the release<br>**Evidence:** *@sdoc[...]* markers in the software-level tests + the requirements of the release<br>**Gate:** verify_software_tests_to_requirements_link_gate<br>**What it verifies:** Every requirement in the release has ≥ 1 selected software-level test<br>────────────────<br>**Not checkable:** whether the selection is good — left to the reviewer |
|  | BP3: Verify the integrated software | The software-level tests run, and their results are recorded **the same way as unit tests** (SWE.4 BP3: they run in CI, must pass, and every run stores a pass/fail result per test), applied to the integrated software:<br>• **Functional requirements** — the selected software-level tests run and must pass. A failing test blocks the release.<br>• **Non-functional requirements** — the measured value is recorded next to its threshold (e.g. *p95 latency 180 ms, threshold ≤ 200 ms*). The suite that measures writes the value to a measurements file (e.g. *{requirement: REQ-0047, value: 180, unit: ms}*); a value that does not meet the threshold blocks the release. | **Statement:** Software-level tests pass and are recorded<br>**Evidence:** The run's result file<br>**Gate:** verify_software_tests_to_requirements_link_gate<br>**What it verifies:** Every selected software-level test has a result, and it passed<br>────────────────<br>**Statement:** Thresholds met<br>**Evidence:** The measurements file of the instrument's suite + the threshold in the requirement<br>**Gate:** verify_nfr_thresholds_gate<br>**What it verifies:** Every requirement with a measurement method has a measured value from its instrument's suite, in the threshold's unit, and it meets its threshold |
|  | BP4: Ensure consistency and establish bidirectional traceability | Software-level tests, requirements and results are traceable to each other **the same way as unit tests** (SWE.4 BP4: tests name what they verify with a marker, and results name their test), applied to requirements:<br>• **Tests ↔ requirements** — every software-level test names the requirement it verifies (e.g. *@sdoc[REQ-0047]*), and every requirement, system or software level, has at least one (SWE.6 BP1).<br>• **Results ↔ tests** — every recorded result names the test that produced it.<br>• **Consistency** — no marker names a requirement that does not exist. | **Statement:** Tests linked to requirements in both directions<br>**Evidence:** *@sdoc[...]* markers in the software-level tests + the requirements<br>**Gate:** verify_software_tests_to_requirements_link_gate<br>**What it verifies:** Every requirement has ≥ 1 software-level test, and no marker names a requirement that does not exist<br>────────────────<br>**Statement:** Results linked to tests<br>**Evidence:** The run's result file<br>**Gate:** verify_software_tests_to_requirements_link_gate<br>**What it verifies:** Every result belongs to an existing test, and every selected test has a result |
|  | BP5: Summarize and communicate the results | The results of software verification are summarised and communicated **the same way as unit results** (SWE.4 BP5: a summary in the report generated on every CI run, shown in the pull request and kept for every release), extended to this level:<br>• **Summary** — the generated report includes, **per requirement** (system and software level), its software-level tests and their latest pass/fail, and for non-functional ones, the measured value next to its threshold.<br>• **Communication** — as in SWE.4 BP5, the summary appears in the CI run and is kept as an artifact for every release.<br>• **Approval of the results** — checkpoint 4: on the pull request that brings the results, CI posts them in plain words and a person approves them requirement by requirement — every requirement of criticality high or of kind security it proves, and every one that did not pass, with its software-level tests described from the test alone, the measured value next to its threshold and the result, answered *achieved* or *not achieved*; the other requirements only counted. | **Statement:** Summary generated<br>**Evidence:** The report of the CI run<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report exists for the run, with the per-requirement section and the measured values<br>────────────────<br>**Statement:** Kept for every release<br>**Evidence:** Artifacts of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every release tag has its report stored<br>────────────────<br>**Statement:** The results approved by a person<br>**Evidence:** The verification report of the head + CI's checkpoint-4 review + the person's answers and approval<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** The pull request that brings the results has a person's approval of its head, with every requirement asked answered *achieved*<br>────────────────<br>**Not checkable:** that the person read each line — the page asks only where judgement matters |
| VAL.1 | BP1: Specify validation measures for the product validation | Validation is specified in advance, from the customer's wishes:<br>• **From the wishes** — every wish in the wishes document (the stakeholder requirements) has at least one validation scenario showing, in the customer's terms, that the product serves its intended use. For example, wish *W-03 "cross with loaded carts"* → scenario *"a 1-tonne cart crosses on market day"*. A scenario is a file under the scenarios folder that names its wish with a marker (e.g. *@wish[W-03]*): an automated test, or the written steps of a guided demo or a trial use.<br>• **Written from the wishes only** — the scenarios are written by a crew that reads the wishes, the diagrams and the outside interfaces, never the requirements or the code, so validation does not repeat verification.<br>• **In the plan** — the validation section of the verification plan (SWE.4 BP1: one document with a section per level) states, for each scenario in the order they run, the technique (e.g. *guided demo, acceptance test, trial use*), the pass/fail criteria, the entry criteria and the environment: the product running in conditions close to the customer's (e.g. *staging with realistic data*). | **Statement:** Every wish has its validation scenario<br>**Evidence:** *@wish[...]* markers in the scenarios + the identifiers in the wishes document<br>**Gate:** verify_acceptance_to_wishes_link_gate<br>**What it verifies:** On every pull request, every wish has ≥ 1 scenario, and no marker names a wish that does not exist<br>────────────────<br>**Statement:** Defined in the plan<br>**Evidence:** The validation section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** Once scenarios exist, the section exists, with technique, criteria, entry criteria and environment for every scenario, and names no scenario that does not exist<br>────────────────<br>**Not checkable:** whether the scenario truly reflects the customer's intended use — the customer decides that at acceptance (checkpoint 5) |
|  | BP2: Select validation measures | The validation scenarios to run are chosen **the same way as unit tests** (SWE.4 BP2: selection criteria, regression and release coverage, documented in the verification plan), applied to validation:<br>• **Selection and regression** — the validation section of the verification plan states which scenarios run before each release, and which ones run again after a change. Every automated scenario runs at every release; the plan chooses among the scenarios run by hand (e.g. *every scenario of a wish touched by the release*).<br>• **Coverage of the release** — every wish affected by the release has at least one scenario with a result. A release that changes what the customer gets (the wishes, the diagrams, the requirements, the design, the stack, the configuration, the observability or the code) affects every wish; one that changes only the framework, the tests or the records affects none. | **Statement:** Selection and regression defined<br>**Evidence:** The validation section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section states the selection and the regression rule<br>────────────────<br>**Statement:** Coverage of the release<br>**Evidence:** *@wish[...]* markers + the wishes affected by the release + the validation record<br>**Gate:** verify_acceptance_to_wishes_link_gate<br>**What it verifies:** At release, every wish affected by the release has ≥ 1 scenario with a result<br>────────────────<br>**Not checkable:** whether the selection among the scenarios run by hand is good — left to the reviewer |
|  | BP3: Perform the validation and evaluate the results | Before every release, the customer validates the product in conditions close to real use:<br>• **Deployment** — the release candidate, with its release record (SUP.8 BP5), is deployed to a staging environment that resembles the customer's (e.g. *realistic data, the same integrations*). The framework never deploys: the product's own pipeline does.<br>• **Run and record** — the selected validation scenarios (VAL.1 BP2) run against that deployment, and one validation record per release names the environment, the deployed commit and every result, pass or fail, with its scenario and technique. The automated results are filled in by a tool; the results of a guided demo or a trial use are entered by the person who ran it. After the deployed commit, nothing changes but the validation record, so what was validated is what is released.<br>• **Acceptance** — the architect evaluates the results on the customer's behalf and decides on the release pull request on the code host, **approve** or **request changes** with a reason (checkpoint 5); the agent merges it only after the approval, and the GitHub Release says who accepted it on whose behalf. The customer needs no host account. A rejection closes the release pull request and goes back as a new or amended wish. | **Statement:** Deployed and run<br>**Evidence:** The validation record of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** The record exists, its deployed commit is in the release's history with nothing but the record changed since, every automated scenario has a result and none failed<br>────────────────<br>**Statement:** Acceptance given<br>**Evidence:** The architect's approval of the release pull request's head on the code host, and its merge<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** The release pull request waits for the architect's approval of its head, and every checkpoint merge merged a head they approved<br>────────────────<br>**Not checkable:** that the deployment was really made, and the hand results really observed — the acceptance covers the record; the judgement itself — that is what the acceptance is for |
|  | BP4: Ensure consistency and establish bidirectional traceability | Validation scenarios, wishes and results are traceable to each other **the same way as unit tests** (SWE.4 BP4: what is verified is named with a marker, and results name their test), applied to the wishes:<br>• **Scenarios ↔ wishes** — every scenario names its wish (VAL.1 BP1: marker *@wish[W-03]*), and every wish has at least one scenario.<br>• **Results ↔ scenarios** — every recorded result names the scenario that produced it (VAL.1 BP3: results recorded next to their scenario).<br>• **Consistency** — no marker names a wish that does not exist, and no result names a scenario that does not exist. | **Statement:** Scenarios linked to wishes in both directions<br>**Evidence:** *@wish[...]* markers + the identifiers in the wishes document<br>**Gate:** verify_acceptance_to_wishes_link_gate<br>**What it verifies:** Every wish has ≥ 1 scenario, and no marker names a wish that does not exist<br>────────────────<br>**Statement:** Results linked to scenarios<br>**Evidence:** The validation record of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every result belongs to an existing scenario, and every automated scenario has a result |
|  | BP5: Summarize and communicate the results | The validation results are summarised and communicated **the same way as unit results** (SWE.4 BP5: a summary in the generated report, shown and kept for every release), extended to validation:<br>• **Summary** — while a release is proposed, the report includes, **per wish**, its scenarios and their pass/fail, and whether checkpoint 5 is approved.<br>• **Communication** — the summary is shown to the architect, who decides for the customer (checkpoint 5), and the validation record is kept in the release. | **Statement:** Summary generated<br>**Evidence:** The verification report of the release pull request<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report exists for the current tree, generated with the per-wish section and the state of checkpoint 5<br>────────────────<br>**Statement:** Kept for every release<br>**Evidence:** Release tags + validation records<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every release tag holds its validation record |
| SUP.1 | BP1: Ensure independence of quality assurance | Quality assurance is independent of whoever does the work:<br>• **Gates, not agents** — the rules are checked by deterministic scripts that no agent can influence.<br>• **Gates cannot be touched** — they live in the framework, a pinned, read-only submodule; a product can only change the framework version through its own pull request.<br>• **Gates cannot be switched off unnoticed** — every pull request and every push to the main branch runs the gates, the product's CI file keeps every step of the framework's template, the framework pin moves only to a released tag, a change of *quality_framework_config.yaml* or *.gitmodules* needs a person's approval, and every change that reached the main branch without a passing gates check or its reviews is caught there and blocks the release.<br>• **Independent review** — every pull request is reviewed by an agent that is not its author; a person answers the questions of what is wanted and approves the results (checkpoint 4); the person may let the approver_bot — an agent of its own — decide the routine questions in their place; on a product of criticality standard, from stage 4 on, also the red lines of the later stages; never checkpoints 1 to 3, the settings or the release. | **Statement:** Gates intact<br>**Evidence:** The framework submodule's SHA and its working tree<br>**Gate:** verify_framework_integrity_gate<br>**What it verifies:** The framework matches the pinned SHA, with no local changes<br>────────────────<br>**Statement:** Gates cannot be switched off unnoticed<br>**Evidence:** The CI file + every merged pull request's checks and reviews<br>**Gate:** verify_required_checks_gate · verify_delivery_reviewed_gate<br>**What it verifies:** The CI file runs the gates and keeps the template's steps, triggers and permissions; every commit new on the main branch came from a merged pull request whose head passed the gates check, with a person's approval when it changed *quality_framework_config.yaml* or *.gitmodules*<br>────────────────<br>**Statement:** The approver_bot decides only where the person let it<br>**Evidence:** *approver_bot_config.yaml*, *quality_framework_config.yaml review.approver_bot*, the approver_bot's reviews and their decision records<br>**Gate:** verify_approver_bot_decisions_gate<br>**What it verifies:** Its account is its own; beyond its mode, at a red line the product's criticality keeps for the person or without a valid decision record its approval does not count as a person's<br>────────────────<br>**Not checkable:** conflicts of interest between people — left to the organisation |
|  | BP2: Define the criteria for quality assurance | The quality criteria are written down, complete and published:<br>• **The rulebook** — every practice, its evidence and its gate are published in the framework's practice table, versioned with the framework.<br>• **Complete** — every practice has a gate, and every gate belongs to a practice. The framework checks this before every framework release.<br>• **Known to the product** — a product uses exactly the rulebook of the framework version it pins. | **Statement:** Rulebook complete<br>**Evidence:** The practice table + the gate scripts in the framework<br>**Gate:** Framework test (rulebook completeness) — runs in the framework's CI, not the product's<br>**What it verifies:** Every practice names an existing gate, and every gate script belongs to a practice<br>────────────────<br>**Statement:** Product uses a known rulebook<br>**Evidence:** The pinned framework SHA<br>**Gate:** verify_framework_integrity_gate<br>**What it verifies:** The product runs the rulebook of a released framework version |
|  | BP3: Assure quality of the work products | Every work product is checked against its criteria by the gates defined for it in the engineering and validation processes (SWE.1–SWE.6, VAL.1: requirements, architecture, detailed design, code, tests and validation results). SUP.1 adds no check of its own here; it relies on those gates being intact and required (BP1). | **No gate of its own:** relies on the SWE and VAL gates, kept intact and required by BP1 |
|  | BP4: Assure quality of the process activities | Every process step that matters is checked by the gates defined for it in the engineering and validation processes — for example, the diagram approved before requirements are derived (SWE.1 BP6), the test committed before the code (SWE.4 BP1), the acceptance before a release (VAL.1 BP3). SUP.1 adds no check of its own here. | **No gate of its own:** relies on the SWE and VAL gates, kept intact and required by BP1 |
|  | BP5: Summarize and communicate quality assurance activities and results | The results of quality assurance are summarised and communicated:<br>• **Per run** — every CI run shows which gates passed and which failed.<br>• **Trends per release** — the release report counts the faults opened and closed since the previous release, by gate and by type (e.g. *4 failures of the requirement gate, 1 escalated fault*), so repeated weaknesses become visible. | **Statement:** Trends in the release report<br>**Evidence:** The fault issues opened and closed since the previous release<br>**Gate:** report_quality_trends_gate<br>**What it verifies:** The release report contains the trend section, generated from the tracker<br>────────────────<br>**Not checkable:** whether anyone acts on the trends — left to the organisation |
|  | BP6: Ensure the resolution of non-conformances | Every fault found by quality assurance is fixed:<br>• **Found by a gate** — a failing gate keeps the pull request red until the fault is fixed; a merge with a red gate is caught on the main branch and blocks the release.<br>• **Found outside a gate** — a fault found by the reviewer or a person is recorded as an issue labelled *non-conformance* whose *nonconformance* block (*nonconformance.v1*) names the pull request it was found in (or, for a commit pushed straight to the main branch, the commit), and is closed only once the block names the merged pull request that fixed it (*fixed_by*) — or, for a delivery that reached the main branch without the desk and was right, once an urgent approver has accepted it (*/accept-delivery*). | **Statement:** Failing gates block<br>**Evidence:** The checks of every merged pull request's head<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** Every pull request merged into the main branch passed the gates check on its final head before the merge; until a person in urgent_approvers accepts one that did not (*/accept-delivery* on its non-conformance issue), the release is blocked<br>────────────────<br>**Statement:** Faults outside gates closed with their fix<br>**Evidence:** Non-conformance issues + their links<br>**Gate:** check_nonconformances_gate<br>**What it verifies:** At release, every closed non-conformance issue links the pull request that fixed it, or, for a delivery that was right, carries its acceptance |
|  | BP7: Escalate non-conformances | No fault is forgotten:<br>• **Limit** — the product declares how long a non-conformance may stay open (*quality_framework_config.yaml escalate_after_days*, e.g. *30*).<br>• **Escalation** — a non-conformance older than the limit must be escalated: labelled *escalated* and assigned to a person who can decide.<br>• **Checked at release** — a release cannot go out while an over-age non-conformance is not escalated. | **Statement:** Over-age faults escalated<br>**Evidence:** Non-conformance issues: age, label, owner<br>**Gate:** check_escalations_gate<br>**What it verifies:** At release, every non-conformance older than the limit is labelled escalated and has an owner<br>────────────────<br>**Not checkable:** that the escalation leads to a decision — left to the organisation |
| SUP.8 | BP1: Identify the configuration items | The work products under configuration management are declared:<br>• **The list** — the framework declares which work products are configuration items: the wishes, the diagrams, the requirements, the architecture and detailed designs, the verification plan, the code, the tests, the product configuration and the framework version.<br>• **Extensions** — a product may add its own items to the list, never remove the framework's. | **Statement:** Every declared item is under version control<br>**Evidence:** The list of configuration items + the repository<br>**Gate:** check_config_items_gate<br>**What it verifies:** Every declared item exists and is tracked by git — none is missing, untracked or ignored |
|  | BP2: Define the configuration item properties | Every configuration item has a status, given by where it is:<br>• **In work** — it exists only on a branch.<br>• **Agreed** — it has been merged into the main branch (after the approvals of SWE.1 BP6 and SWE.2 BP5, where they apply).<br>• **Released** — it is contained in a release tag.<br>• **Superseded** — a later version replaced it; git keeps the history. | **No gate of its own:** the status is derived from git, which records exactly where every item is |
|  | BP3: Establish the configuration management | Configuration management uses git:<br>• **Repository** — every configuration item lives in the product's git repository.<br>• **Parallel work** — every change is made on its own branch; conflicts between parallel changes are resolved when merging, and architecture changes travel on their own branch (SWE.2 BP5).<br>• **Main branch** — the main branch is the only source of what is agreed. | **Statement:** The main branch takes only reviewed changes<br>**Evidence:** Every commit new on the main branch + its merged pull request<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** Every commit a push adds to the main branch came from a reviewed pull request that passed the gates |
|  | BP4: Control the modifications | No configuration item changes without control:<br>• **Through a pull request** — every change reaches the main branch through a reviewed pull request; a commit that did not is caught on the push.<br>• **History is never rewritten** — every push to the main branch keeps the previous main branch in its history, so every past state stays recoverable; a rewrite is caught on the push, and the lost commits come back from any clone.<br>• **Conventional commits** — every commit message follows Conventional Commits and names the requirement or issue it serves (e.g. *feat(parser): reject empty files REQ-0047*). A branch carries meaning only on the architecture track (*arch/slug*) and for a checkpoint's work (*checkpoint/&lt;n&gt;*, the release's included); any other branch name is free, because every commit already names its reason. | **Statement:** History kept<br>**Evidence:** The main branch before and after every push<br>**Gate:** verify_history_kept_gate<br>**What it verifies:** Every push to the main branch keeps the previous main branch in its history<br>────────────────<br>**Statement:** Commit and branch conventions<br>**Evidence:** Commit messages of the pull request + its branch name<br>**Gate:** check_commit_conventions_gate<br>**What it verifies:** Every non-merge commit of a pull request and of a push to the main branch is a Conventional Commit naming a requirement or issue, and an architecture or checkpoint branch has its form |
|  | BP5: Establish baselines | Baselines are recorded as git tags:<br>• **Release baseline** — every release is an annotated tag on the main branch (e.g. *v1.4.0*), recording what was delivered.<br>• **Internal baseline** — every merge into the main branch is an agreed state that can be referenced. | **Statement:** Every release has its baseline<br>**Evidence:** Release tags<br>**Gate:** verify_baseline_gate<br>**What it verifies:** Every release is an annotated tag that points to a commit on the main branch |
|  | BP6: Summarize and communicate the configuration status | The configuration status is communicated with every release:<br>• **What changed** — the release record lists the configuration items changed since the previous release.<br>• **What is pinned** — it states the framework version the release was built with. | **Statement:** Status in the release record<br>**Evidence:** The release record<br>**Gate:** verify_baseline_gate<br>**What it verifies:** The release record lists exactly the items changed since the previous release, and the pinned framework version |
|  | BP7: Ensure completeness and consistency | Every baseline is complete and consistent:<br>• **Complete** — the release tag contains every declared configuration item (BP1).<br>• **Consistent** — the framework version is pinned in the tag (the framework commit), so the release can be rebuilt exactly. | **Statement:** The baseline is complete<br>**Evidence:** The release tag + the list of configuration items<br>**Gate:** verify_baseline_gate<br>**What it verifies:** Every declared item is present in the tag, and the framework commit is recorded |
|  | BP8: Verify the availability of backup and recovery mechanisms | The configuration is backed up and recoverable:<br>• **The clones are the copy** — every developer keeps a full clone of the product with the framework submodule fetched, and the host stores repositories redundantly and restores a deleted one for 90 days; losing the repository or the framework repository is an accepted risk (Appendix A.9).<br>• **Released baselines stay put** — a release tag never moves, so a released state can always be fetched again. | **Statement:** Released baselines unchanged<br>**Evidence:** The release tags + the main branch's history<br>**Gate:** verify_baseline_gate<br>**What it verifies:** Every release tag points to the commit where its release record first appeared on the main branch<br>────────────────<br>**Not checkable:** that every developer keeps an up-to-date clone — left to the team |
| SUP.9 | BP1: Identify and record the problems | Every problem in the product is recorded:<br>• **One issue per problem** — labelled *problem*, distinct from the *non-conformance* issues of SUP.1, which are about rules not followed.<br>• **Template** — the issue body holds one *problem* block (a fenced YAML block, *problem.v1*) stating what happens, where, and how to reproduce it (e.g. *steps, input, expected and actual result*).<br>• **Status** — every problem carries a status: open, under analysis, fixed or closed.<br>• **Reported by anyone** — whoever finds a defect, in operation too, opens the issue with the product's problem form (*.github/ISSUE_TEMPLATE/problem_report.yml*); no agent runs. The developer agent writes the block from the form's answers when it analyses the problem. | **Statement:** Problems recorded completely<br>**Evidence:** Issues labelled problem<br>**Gate:** check_problem_record_gate<br>**What it verifies:** At release, every problem — and on every pull request, every problem a test names — has its block, the template fields filled in and a status; an open report from the form, named by no test, has it once analysed |
|  | BP2: Determine the causes and the impacts of the problems | Every problem is analysed before it is fixed:<br>• **Cause** — why it happened (e.g. *a missing range check in the parser*).<br>• **Impact** — which requirements and components it affects, by their identifiers.<br>• **Severity** — low, medium, high or critical.<br>• **Origin** — the stage that brought the defect in (e.g. *unit_construction*).<br>• **Escape** — the stage that should have caught it, and why it did not (e.g. *unit_tests: the tests count one attempt, never three in a row*). An escape that is the framework's weakness — a gate that passed it, a rule its stage lacks — becomes a framework feedback entry that names the problem. | **Statement:** Problems analysed<br>**Evidence:** Issues labelled problem<br>**Gate:** check_problem_record_gate<br>**What it verifies:** Every problem past the open status, or named by a test (being fixed), states its cause, the requirements and components it affects, a severity, its origin and its escape — on every pull request, so before the fix merges<br>────────────────<br>**Not checkable:** that the origin and the escape are the real ones, and that a framework weakness has its feedback entry — Review |
|  | BP3: Authorize urgent resolution actions | Urgent fixes are authorized:<br>• **When** — a problem of severity critical may be fixed outside the normal pace.<br>• **Authorization** — a person the product declares as authorized (*quality_framework_config.yaml urgent_approvers*) comments */authorize-urgent-fix* on the problem issue before the fix is merged. | **Statement:** Urgent fixes authorized<br>**Evidence:** Critical problem issues + their fixing pull requests<br>**Gate:** check_urgent_fix_gate<br>**What it verifies:** Every fix of a critical problem — on its pull request, and after its merge — has the command from a declared authorized person, given before the fix reached the main branch |
|  | BP4: Raise alert notifications | Problems that affect others are announced:<br>• **Affected parties** — a problem of severity high or critical names who else is affected (e.g. *the customer, the teams using this component*).<br>• **Notification** — the issue records that they were notified. | **Statement:** Affected parties notified<br>**Evidence:** Issues labelled problem with severity high or critical<br>**Gate:** check_problem_record_gate<br>**What it verifies:** At release, every such problem names its affected parties and records their notification<br>────────────────<br>**Not checkable:** that the notification reached the right people — left to the organisation |
|  | BP5: Initiate problem resolution | Every problem is resolved for good:<br>• **Fix with proof** — the fixing pull request includes a test that reproduces the problem and now passes; the test names the problem with a marker (e.g. *@problem[123]*), so the same failure cannot come back unnoticed.<br>• **Or a change** — if fixing it needs a change of requirements or design, the problem links the change request that will carry it (SUP.10). | **Statement:** Fixed with a test, or handed to a change<br>**Evidence:** Problem issues + fixing pull requests + *@problem[...]* markers<br>**Gate:** verify_problem_closure_gate<br>**What it verifies:** Every fixed problem has a merged pull request with a test that names it, or a linked change request |
|  | BP6: Track the problems to closure | Every problem is tracked to closure:<br>• **Closed with evidence** — a problem is closed only when its fix and its test are linked (BP5).<br>• **Confirmed** — the person who reported it (the issue's author) comments */confirm-fixed* on the issue after the fix reached the main branch.<br>• **Checked at release** — a release cannot go out with a problem closed without that evidence. | **Statement:** Closed with evidence and confirmation<br>**Evidence:** Closed problem issues<br>**Gate:** verify_problem_closure_gate<br>**What it verifies:** At release, every closed problem links its fix and test and has the reporter's confirmation |
|  | BP7: Report the status of problem resolution activities | Problem resolution is reported with every release:<br>• **Status** — the release report lists the problems opened, fixed and still open since the previous release.<br>• **Trends** — counted by severity, by component and by the stage they got through (e.g. *3 problems in the parser, 2 of them high, all 3 past unit_tests*), so a recurring weak spot — in the product or in a stage — becomes visible. | **Statement:** Trends in the release report<br>**Evidence:** Problem issues since the previous release<br>**Gate:** report_problem_trends_gate<br>**What it verifies:** The release report contains the problem section, generated from the tracker<br>────────────────<br>**Not checkable:** whether anyone acts on the trends — left to the organisation |
| SUP.10 | BP1: Identify and record the change requests | Every change request is recorded:<br>• **Scope** — a change request asks for something different from what was agreed: a new or amended wish, diagram or requirement. A defect is not a change request; it is a problem (SUP.9).<br>• **One issue per change** — labelled *change-request*, its body one *change_request* block (*change_request.v1*) stating what is asked, who asks for it (the initiator) and why.<br>• **Status** — every change request carries a status: requested, analysed, approved, implemented or closed. | **Statement:** Change requests recorded completely<br>**Evidence:** Issues labelled change request<br>**Gate:** check_change_record_gate<br>**What it verifies:** At release every change request, and on every pull request every change request its commits name, has its block with what, initiator, reason and a status |
|  | BP2: Analyze and assess the change requests | Every change request is analysed before it is approved:<br>• **Affected items** — the wishes, diagram elements and requirements it changes, by their identifiers.<br>• **Dependencies** — the other change requests it depends on, if any.<br>• **Size** — its relative size on the T-shirt scale S, M, L or XL, as for requirements (SWE.1 BP3). | **Statement:** Change requests analysed<br>**Evidence:** Issues labelled change request<br>**Gate:** check_change_record_gate<br>**What it verifies:** At release, every change request past the requested status lists its affected items and its size, and every dependency names an existing change request |
|  | BP3: Approve the change requests before implementation | No change is built before it is approved:<br>• **Signed first** — a person the product declares as approving changes (*quality_framework_config.yaml change_approvers*) comments */approve-change* on the change request before the first commit that names it.<br>• **Then the normal route** — the change enters as a new or amended wish and follows the same path as everything else: the amended diagram (checkpoint 1) and the derived requirements (checkpoint 2) are approved as usual.<br>• **Named by its commits** — every pull request that implements a change request names it (*#n*) in its commits, as every commit names its requirement or issue (SUP.8 BP4). | **Statement:** Approved before implementation<br>**Evidence:** Change requests + their comments + the commits that name them<br>**Gate:** verify_change_approval_gate<br>**What it verifies:** Every change request a commit names has */approve-change* from a declared approver, given before the first commit that names it |
|  | BP4: Establish bidirectional traceability | Every change request is traceable in both directions:<br>• **To what it changes** — it lists the affected wishes, diagram elements and requirements (BP2), and every one of them exists.<br>• **To its implementation** — every pull request that implements it links it.<br>• **To its origin** — if it came from a problem (SUP.9 BP5: a problem whose fix needs a change), the change request and the problem link each other. | **Statement:** Change requests linked in both directions<br>**Evidence:** Change requests + the implementing pull requests + problem issues<br>**Gate:** verify_change_trace_gate<br>**What it verifies:** Every affected item named exists, every implementing pull request links the change request, and problem and change request link each other where one caused the other |
|  | BP5: Confirm the implementation of the change requests | Every change is confirmed where it can be judged — in the product:<br>• **Confirmation** — the person accepts the release that implements it (checkpoint 5), after trying it: its pull request lists each change request with its validation scenarios and their results, and mentions every other initiator, who may object before the merge. Before that, the change is built but not yet confirmed.<br>• **With evidence** — the implementing pull requests are merged and linked. | **Statement:** Built before closure<br>**Evidence:** Closed change requests + the commits on the main branch<br>**Gate:** verify_change_closure_gate<br>**What it verifies:** At release, every closed change request is named by a commit on the main branch<br>────────────────<br>**Statement:** Confirmed by the release<br>**Evidence:** The merged release pull request<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** The architect approved the release (checkpoint 5) |
|  | BP6: Track the change requests to closure | Every change request is tracked to closure:<br>• **Status kept** — its status is kept up to date on the issue, from requested to closed.<br>• **Reported** — the release report lists the change requests implemented in the release and those still open.<br>• **Checked at release** — a release cannot go out with a change request closed before it was built (BP5). | **Statement:** Tracked and reported<br>**Evidence:** Change requests + the release report<br>**Gate:** verify_change_closure_gate<br>**What it verifies:** The release report contains the change-request section, and no change request is closed without a commit on the main branch |

### 4.2 Practices required by principles beyond ASPICE


Practices that serve no ASPICE base practice in scope but are required by a
principle (Appendix B.3). They are mandatory like every other practice. Their
gates run at the stage that makes their work product, in that stage's gate
group, and the stage table marks them *principle*.

| Practice | Principle | Final version | How the gates check it |
|---|---|---|---|
| #4 Architecture-only verification | Architecture governance | An architecture pull request runs only the gates that apply to architecture work (requirements, diagrams, architecture design):<br>• **Chosen by the branch** — the reduced set is selected by the architecture branch, never by the author.<br>• **No code** — an architecture pull request changes no implementation or test files.<br>• **Labelled** — the run's report states that it was an architecture-only run, so it is never read as a full verification. | **Statement:** Architecture runs are reduced and labelled<br>**Evidence:** The branch + the paths changed + the run report<br>**Gate:** verify_architecture_tests_gate<br>**What it verifies:** An architecture branch changes no implementation or test files, and its report is labelled architecture-only |
| #15 Ports and composition root | Testability | Every component can be tested in isolation:<br>• **Ports** — components reach each other only through the interfaces declared in the architecture.<br>• **Composition root** — concrete implementations are chosen in one declared place per entry point.<br>• **Test doubles** — every interface has at least one real implementation and at least one test double (e.g. *a stub of the payment service*). | **Statement:** Testable design declared<br>**Evidence:** The architecture document<br>**Gate:** check_testability_gate<br>**What it verifies:** Every entry point declares one composition root, and every interface lists a real implementation and a test double<br>────────────────<br>**Not checkable:** that the code really respects the ports instead of importing concrete implementations — left to the reviewer |
| #16 Security test templates | Security · reusable test templates | Security is tested with shared templates:<br>• **Templates** — the framework keeps a catalog of five security test templates — *authentication*, *authorization*, *input-validation*, *stored-data*, *outbound-calls* — each saying what its tests must show.<br>• **Named** — every interface of the architecture crossing a trust boundary names the templates it needs (*security_templates*), and no other interface names any. It crosses one when an end of the product meets an external end, or a component that runs untrusted (*runs_in: untrusted*, e.g. a frontend in the visitor's browser).<br>• **Applied** — each component of the product crossing the boundary through such an interface has, for each, a unit test written first and passing, naming the template with a marker (e.g. *@security[input-validation]*). | **Statement:** Every trust boundary names its templates<br>**Evidence:** The architecture's component and interface blocks<br>**Gate:** check_design_contract_gate<br>**What it verifies:** An interface names at least one catalog template exactly when it crosses a trust boundary<br>────────────────<br>**Statement:** Trust-boundary components have security tests<br>**Evidence:** *security_templates* + *@security* and *@unit* markers in the tests + the unit suite's results<br>**Gate:** verify_security_tests_gate<br>**What it verifies:** Each such component has a passing test for each template named, and every marker names a catalog template |
| #29 Security scanning | Security · automated scanning | Every pull request is scanned for security issues:<br>• **What** — a secret scanner and a dependency scanner, declared by the product with pinned versions.<br>• **Threshold** — no critical or high finding may be merged. | **Statement:** Scans pass<br>**Evidence:** The scanners' result files<br>**Gate:** scan_security_gate<br>**What it verifies:** Both scanners finished on the pull request — an exit the product declares as a finished scan, and a SARIF log — and their results contain no critical or high finding |
| #23 Environment and configuration | Testability · across environments and configurations | Every configuration value is declared and validated:<br>• **Declared** — every environment variable the code reads is declared, with a description, whether it is required, an example and its valid values, in the product's list of environment variables; and every declared variable is read somewhere. The stack declares how the code reads one (its read patterns).<br>• **Validated** — for every required variable, a unit test checks that the software stops at start-up when it is missing or invalid; the tester writes it first, like every unit test, and it names the variable (e.g. *@env[DATABASE_URL]*). | **Statement:** Variables declared both ways<br>**Evidence:** The code, read with the stack's read patterns + the list of environment variables<br>**Gate:** check_env_config_gate<br>**What it verifies:** Every variable the code reads is declared, and every declared variable is read<br>────────────────<br>**Statement:** Required variables validated<br>**Evidence:** The tests' environment markers + the unit suite's results<br>**Gate:** check_env_config_gate<br>**What it verifies:** Every required variable is named by at least one passing unit test<br>────────────────<br>**Not checkable:** a read whose variable name is computed at run time — left to the reviewer |
| #37–#39 Alerts, dashboards, health checks | Observability | What the observability requirements specify is deployed with every release:<br>• **Definitions in the repository** — alerts, dashboards and health checks live as files, each naming the observability requirement it serves.<br>• **Deployed** — at release, they are deployed with the command the product declares. | **Statement:** Observability deployed<br>**Evidence:** The observability definition files + the deployment record of the release<br>**Gate:** check_observability_gate<br>**What it verifies:** Every observability requirement has at least one definition naming it, and the release deployed them successfully<br>────────────────<br>**Not checkable:** that the alerts fire correctly in production — left to the organisation |
| #41 Retrospective action items | Feedback loop | Lessons learned are followed up:<br>• **Recorded** — after every release, retrospective action items are issues labelled *retro-action*, each with an owner and a due date.<br>• **Followed up** — at the next release, every overdue item is closed or rescheduled. | **Statement:** Retro actions followed up<br>**Evidence:** Issues labelled retro-action<br>**Gate:** check_retro_actions_gate<br>**What it verifies:** At release, no retro action is past its due date without being closed or rescheduled |
| #47 Framework feedback | Framework improvement | Framework weaknesses are reported, never worked around:<br>• **Logged** — every weakness found in the framework is recorded in the product's framework feedback log.<br>• **Filed** — every entry still open or reported is an issue of the framework's repository, filed by the developer agent once the person approved its text and its publishing; the issue holds the full report and the framework's answer, the entry the product's part and the issue's link.<br>• **Version bumps accounted for** — every update of the framework version records its findings, or states that there were none. | **Statement:** Feedback log complete<br>**Evidence:** The framework feedback log + the framework version history<br>**Gate:** check_framework_feedback_gate<br>**What it verifies:** Every entry is complete, every open or reported entry links its issue of the framework's repository, and every framework version bump has its findings or a no-findings line |

---

## 5. How it is implemented

### Levels — what is what

The framework uses the ASPICE 4.1 names for the levels a
product is built and verified at. From the lowest to the highest:

| Level | What it is (ASPICE 4.1) | Built in | Verified in | Marker in tests |
|---|---|---|---|---|
| Software unit | The smallest piece of the design, decided not to be split further (e.g. *a function or class that parses a CSV file*) | SWE.3 | SWE.4 | *@unit[parse-csv]* |
| Software component | A part of the architecture; components can nest (e.g. *billing*) | SWE.2 | SWE.5 — component verification | *@component[billing]* |
| Integrated software | The components assembled and talking to each other along the diagram's flows | SWE.5 | SWE.5 — integration verification | *@flow[...]* |
| Software | The complete, integrated software, checked against the software requirements | SWE.1 | SWE.6 | *@sdoc[REQ-0047]* |
| System | The whole product as seen from outside; for a pure-software product, the software itself (hardware and other systems are out of scope) | SWE.1 (Level: system) | SWE.6 — the SYS processes are out of scope | *@sdoc[REQ-0012]* |

**Software is the highest level the framework builds.** System-level
requirements are verified in SWE.6, because the software is the whole product;
the SYS processes are out of scope (§ 2, *Scope*).

**The requirement classification keeps both levels.** A requirement's **Level**
(SWE.1 BP2: system or software) says what it describes, not which process
verifies it:

- **System** — what the whole product must do as seen from outside, close to the
  wishes (e.g. *an invoice is sent to the customer within one minute of an order*).
- **Software** — what the software must do to fulfil it, refining a system-level
  requirement (e.g. *the billing component creates the invoice from the order*;
  *Refines: REQ-0012*).

### The ASPICE Agent — the flow

The framework is not only a set of rules: it acts as an
agent, the **ASPICE Agent**, that moves the product through the V. At every stage it triggers the
right skill or tool, runs the gates on what that skill produced, and calls a
person in at the five human checkpoints. A failing gate sends the work back to
the skill that produced it. There is one stage per ASPICE process; SWE.2 appears
twice because the diagram is drawn before the requirements (diagram first), and
SWE.3 and SWE.4 are split around the test under TDD — the detailed design
(stage 4), the failing unit tests (stage 5), then the units (stage 6).

**Retry policy.** When a gate fails, the ASPICE Agent sends
the findings back to the skill that produced the work and runs it again, **up to
3 retries in a row**. Only consecutive failing attempts count: an attempt whose
gates pass starts a new round, so a change the architect asks for after a pass
has the full budget. If the gates still fail after the third retry, the agent
stops the stage and **escalates to the architect** with the findings of every
attempt of the round. The architect fixes the work, gives guidance for another
attempt, or stops.

Legend: rectangles — the agent triggers a plugin or tool, with the rules it
loads; circles — the agent calls a person (checkpoint); rounded boxes — a person
starts the work; diamonds — gates; dotted arrows — back to an earlier step.
Stages 12 and 13 start on an event, not in the flow.

Every diagram of the flow names each stage's plugins, rules and gates exactly
as *agent/stages.yaml* declares them; *tests/consistency/test_diagrams.py*
fails when one drifts.

```mermaid
flowchart TD
  start(["Customer writes the wishes<br/>W-01, W-02 …"]):::human
  always{"Always-on gates, on every change whatever the stage:<br/>verify_framework_integrity_gate · verify_required_checks_gate<br/>check_framework_feedback_gate · verify_delivery_reviewed_gate<br/>verify_approver_bot_decisions_gate · check_commit_conventions_gate<br/>verify_history_kept_gate"}:::gate
  start ~~~ always

  subgraph P1["1 · SWE.2 Software architecture — diagram, drawn first"]
    d1["Agent triggers create_diagram_plugin<br/>(e.g. archify)<br/>draft diagram from the wishes<br/>rules: draw_diagram_skill"]:::agent
    g1{"check_diagram_contract_gate<br/>verify_diagram_to_wishes_link_gate"}:::gate
    h1(("Checkpoint 1<br/>Architect reviews<br/>the diagram")):::human
    g1a{"verify_diagram_approval_gate"}:::gate
    d1 --> g1
    g1 -- pass --> h1
    g1 -. fail .-> d1
    h1 -. "changes requested" .-> d1
    h1 -- approved --> g1a
  end

  subgraph P2["2 · SWE.1 Software requirements"]
    r1["Agent triggers create_requirements_plugin<br/>derive system- and software-level<br/>requirements from the approved diagram<br/>rules: write_requirements_skill,<br/>define_glossary_terms_skill,<br/>specify_nfr_measurement_skill"]:::agent
    g2{"check_requirements_contract_gate<br/>verify_requirements_to_diagram_link_gate<br/>check_glossary_gate"}:::gate
    h2(("Checkpoint 2<br/>Architect approves<br/>the requirements")):::human
    g2a{"verify_requirements_approval_gate"}:::gate
    r1 --> g2
    g2 -- pass --> h2
    g2 -. fail .-> r1
    h2 -. "wording wrong" .-> r1
    h2 -- approved --> g2a
  end

  subgraph P3["3 · SWE.2 Software architecture"]
    t1["Agent triggers create_architecture_plugin<br/>propose the tech stack from the requirements,<br/>respecting the constraint requirements<br/>rules: choose_stack_skill, record_decisions_skill"]:::agent
    gt{"check_stack_decision_gate<br/>verify_decision_records_gate"}:::gate
    h3(("Checkpoint 3<br/>Architect approves<br/>the tech stack")):::human
    t1 --> gt
    gt -- pass --> h3
    gt -. fail .-> t1
    h3 -. "changes requested" .-> t1
    h3 -- approved --> a1
    a1["Agent triggers create_architecture_plugin<br/>software components and their interfaces,<br/>refining the diagram<br/>rules: write_design_skill, ensure_testability_skill,<br/>create_security_tests_skill"]:::agent
    g3{"verify_stack_approval_gate<br/>check_design_contract_gate · check_testability_gate"}:::gate
    a1 --> g3
    g3 -. fail .-> a1
  end

  subgraph P4["4 · SWE.3 Software detailed design (BP1–BP2)"]
    s1["Agent triggers create_detailed_design_plugin<br/>detailed design of the software units,<br/>per software component;<br/>create_diagram_plugin draws its diagrams<br/>rules: write_detailed_design_skill,<br/>validate_env_config_skill, record_decisions_skill"]:::agent
    g4a{"check_detailed_design_contract_gate"}:::gate
    s1 --> g4a
    g4a -. fail .-> s1
  end

  subgraph P5["5 · SWE.4 Software unit verification — unit tests first"]
    u1["Agent triggers create_unit_tests_plugin<br/>unit tests + one stub per unit,<br/>written first, without the code<br/>rules: enforce_test_first_skill,<br/>validate_env_config_skill, create_security_tests_skill"]:::agent
    g5r{"check_verification_plan_gate<br/>verify_test_first_gate — red run"}:::gate
    u1 --> g5r
    g5r -. fail .-> u1
  end

  subgraph P6["6 · SWE.3 unit construction (BP3) + SWE.4 Software unit verification"]
    c1["Agent triggers create_unit_code_plugin<br/>replace the stubs with the units,<br/>only to turn the unit tests green<br/>rules: enforce_test_first_skill, construct_units_skill,<br/>run_verification_suites_skill, validate_env_config_skill,<br/>create_security_tests_skill, emit_log_events_skill"]:::agent
    g5{"verify_test_first_gate · verify_code_to_design_link_gate<br/>check_stack_commands_gate · verify_tests_to_requirements_link_gate<br/>check_env_config_gate · verify_security_tests_gate<br/>check_time_budget_gate"}:::gate
    c1 --> g5
    g5 -. "fail: the code" .-> c1
    g5 -. "fail: a test is wrong" .-> u1
  end

  subgraph P7["7 · SWE.5 Software component verification and integration verification"]
    i1["Agent triggers create_integration_tests_plugin<br/>component tests, then integration tests<br/>along the flows, in a test-only commit;<br/>then create_unit_code_plugin until they pass<br/>rules: verify_integration_skill, emit_log_events_skill"]:::agent
    g6{"check_verification_plan_gate · verify_test_first_gate<br/>verify_tests_to_components_link_gate<br/>verify_tests_to_flows_link_gate · verify_log_events_gate<br/>check_time_budget_gate"}:::gate
    i1 --> g6
    g6 -. fail .-> i1
  end

  subgraph P8["8 · SWE.6 Software verification"]
    v1["Agent triggers create_software_tests_plugin<br/>tests of the integrated software, one or more<br/>per requirement, system-level ones end-to-end,<br/>in a test-only commit; then create_unit_code_plugin<br/>rules: verify_software_skill, configure_observability_skill,<br/>specify_nfr_measurement_skill"]:::agent
    g7{"check_verification_plan_gate · verify_test_first_gate<br/>verify_software_tests_to_requirements_link_gate<br/>verify_nfr_thresholds_gate · check_observability_gate<br/>check_verification_report_gate · check_time_budget_gate"}:::gate
    h4(("Checkpoint 4<br/>A person approves the results<br/>on the host")):::human
    v1 --> g7
    g7 -. fail .-> v1
    g7 -- pass --> h4
  end

  subgraph P9["9 · SUP.1 Quality assurance"]
    q1["Agent opens the pull request, CI re-runs every gate;<br/>review_pull_request_plugin reviews from its own account<br/>rules: review_code_skill, report_framework_feedback_skill,<br/>track_nonconformances_skill"]:::agent
    g8{"scan_security_gate<br/>(and the always-on gates)"}:::gate
    hq(("A person answers<br/>a question of what is wanted,<br/>if the PR asks one")):::human
    q1 --> g8
    g8 -. "fail: back to the crew of its stage" .-> q1
    g8 -- pass --> hq
  end

  subgraph P10["10 · SUP.8 Configuration management"]
    m1["Agent merges to the main branch;<br/>for a release, write_release_tool writes the<br/>release record and the agent opens its pull request<br/>rules: record_baseline_skill"]:::agent
    g9{"check_config_items_gate · check_track_rule_gate<br/>verify_architecture_tests_gate<br/>at release: verify_baseline_gate"}:::gate
    m1 --> g9
  end

  subgraph P11["11 · VAL.1 Validation"]
    x1["Agent triggers create_validation_scenarios_plugin<br/>scenarios from the wishes only;<br/>for a release: the person deploys the PR head to staging,<br/>write_validation_record_tool records the results<br/>rules: validate_release_skill"]:::agent
    g10{"verify_acceptance_to_wishes_link_gate · verify_release_evidence_gate<br/>at release: check_nonconformances_gate · check_escalations_gate<br/>report_quality_trends_gate · check_retro_actions_gate"}:::gate
    h5(("Checkpoint 5<br/>Architect accepts or rejects<br/>for the customer")):::human
    x1 --> g10
    g10 -. "fail: a scenario failed — back to the crew of its stage" .-> x1
    g10 -- pass --> h5
  end

  subgraph P12["12 · SUP.9 Problem resolution management — on a reported defect"]
    pr0(["Someone reports a defect"]):::human
    pr["Agent records and analyses the problem;<br/>a critical one waits for /authorize-urgent-fix;<br/>create_unit_tests_plugin reproduces it with a failing test,<br/>create_unit_code_plugin fixes it<br/>rules: resolve_problems_skill, enforce_test_first_skill"]:::agent
    g11{"check_problem_record_gate · check_urgent_fix_gate<br/>verify_problem_closure_gate<br/>at release: report_problem_trends_gate"}:::gate
    pr0 --> pr
    pr --> g11
  end

  subgraph P13["13 · SUP.10 Change request management — on a changed wish"]
    ch0(["Customer asks for something<br/>different from what was agreed"]):::human
    ch["Agent records and analyses the change request;<br/>a person in change_approvers gives /approve-change<br/>rules: manage_changes_skill"]:::agent
    g12{"check_change_record_gate · verify_change_approval_gate<br/>verify_change_trace_gate<br/>at release: verify_change_closure_gate"}:::gate
    ch0 --> ch
    ch --> g12
  end

  rel(["Release — merged, tagged by CI"]):::done
  wish(["New or amended wish —<br/>the flow starts again at 1"]):::human
  deliver(["Delivered as any<br/>pull request (9)"]):::done

  start --> d1
  g1a -- pass --> r1
  h2 -. "diagram is wrong" .-> d1
  g2a -- pass --> t1
  g3 -- pass --> s1
  g4a -- pass --> u1
  g5r -- "RED" --> c1
  g5 -- "GREEN" --> i1
  g6 -- pass --> v1
  h4 -- approved --> q1
  hq -- "answered / none asked" --> m1
  g9 -- pass --> x1
  h5 -- accepted --> rel
  h5 -. "rejected: release PR closed" .-> wish
  rel ~~~ pr0
  rel ~~~ ch0
  g11 --> deliver
  g12 -- "approved" --> wish

  classDef agent fill:#dbe7f3,stroke:#3b6e9e,stroke-width:2px,color:#1d2430
  classDef human fill:#f6e3c8,stroke:#b5761f,stroke-width:2px,color:#1d2430
  classDef gate fill:#e2efe0,stroke:#4f8a4a,stroke-width:2px,color:#1d2430
  classDef done fill:#1d2430,stroke:#1d2430,color:#ffffff
```

The always-on gates run on every change, whatever the stage (§ 5 *What CI fails on*): verify_framework_integrity_gate, verify_required_checks_gate, check_framework_feedback_gate, verify_delivery_reviewed_gate, verify_approver_bot_decisions_gate, check_commit_conventions_gate, verify_history_kept_gate.

| Stage (ASPICE process) | Agent triggers | Gates run on the output | Person called in |
|---|---|---|---|
| 1 Diagram (SWE.2 Software architecture, drawn first) | create_diagram_plugin drafts the diagram from the wishes | check_diagram_contract_gate, verify_diagram_to_wishes_link_gate, verify_diagram_approval_gate | Architect corrects and approves — iterate until approved |
| 2 Requirements (SWE.1 Software requirements) | create_requirements_plugin derives the system- and software-level requirements from the diagram | check_requirements_contract_gate, verify_requirements_to_diagram_link_gate, check_glossary_gate, verify_requirements_approval_gate | Architect approves the requirements |
| 3 Architecture (SWE.2 Software architecture) | create_architecture_plugin first proposes the tech stack, then refines the diagram into software components and their interfaces | check_stack_decision_gate, verify_decision_records_gate; after checkpoint 3: verify_stack_approval_gate, check_design_contract_gate; principle: check_testability_gate | Architect approves the tech stack |
| 4 Detailed design (SWE.3 Software detailed design and unit construction — BP1, BP2) | create_detailed_design_plugin writes the detailed design of the software units per component | check_detailed_design_contract_gate | — |
| 5 Unit tests first (SWE.4 Software unit verification — BP1) | create_unit_tests_plugin writes, without seeing the code, the unit section of the verification plan, the unit tests (security tests of trust-boundary components included) and one stub per unit, in one test-only commit per component | verify_test_first_gate (red run: every new test fails; every unit has a stub and a test), check_verification_plan_gate | — |
| 6 Unit construction (SWE.3 BP3 + SWE.4 BP2–BP5) | create_unit_code_plugin replaces the stubs with the units until the tests pass, never editing a test | verify_test_first_gate (again: tests unchanged, none after its unit's code), verify_tests_to_requirements_link_gate, verify_code_to_design_link_gate, check_stack_commands_gate, check_time_budget_gate; principle: verify_security_tests_gate, check_env_config_gate | — |
| 7 Component + integration verification (SWE.5 Software component verification and integration verification) | create_integration_tests_plugin writes the integration section of the verification plan, the component tests and the integration tests along the approved flows, in a test-only commit; then create_unit_code_plugin changes the code until they pass, never editing a test | check_verification_plan_gate, verify_test_first_gate (no integration test changed with code), verify_tests_to_components_link_gate, verify_tests_to_flows_link_gate, verify_log_events_gate, check_time_budget_gate | — |
| 8 Software verification (SWE.6 Software verification) | create_software_tests_plugin writes the software section of the verification plan, a software-level test per requirement (system-level ones end-to-end), the measurements of the measured ones and the observability definitions, in a test-only commit; then create_unit_code_plugin changes the code until they pass, never editing a test | check_verification_plan_gate, verify_test_first_gate, verify_software_tests_to_requirements_link_gate, verify_nfr_thresholds_gate, check_verification_report_gate, check_time_budget_gate; principle: check_observability_gate | — |
| 9 Quality assurance (SUP.1 Quality assurance) | Opens the PR; CI re-runs every gate; review_pull_request_plugin reviews from its own account with the checklist | principle: scan_security_gate (check_nonconformances_gate, check_escalations_gate, report_quality_trends_gate, check_retro_actions_gate run at release, step 11) | A person, on every architecture PR and 1 in N others |
| 10 Configuration management (SUP.8 Configuration management) | Merges to the main branch; for a release, opens the release pull request with the release record (write_release_tool), and CI tags the merge | check_config_items_gate, check_track_rule_gate; principle: verify_architecture_tests_gate; at release: verify_baseline_gate | — |
| 11 Validation (VAL.1 Validation) | create_validation_scenarios_plugin writes, from the wishes only, the validation scenarios and the validation section of the verification plan; for a release, after the deployment to staging, write_validation_record_tool records the deployed commit and the results, and the architect decides for the customer on the pull request from checkpoint/5 | verify_acceptance_to_wishes_link_gate, verify_release_evidence_gate; at release, for SUP.1: check_nonconformances_gate, check_escalations_gate, report_quality_trends_gate, check_retro_actions_gate | Architect accepts or rejects the release, on behalf of the customer |
| 12 Problem resolution (SUP.9 Problem resolution management) | On a defect: records and analyses the problem as an issue; create_unit_tests_plugin reproduces it with a failing test marked *@problem[n]*, then create_unit_code_plugin fixes it; its gates run on every pull request once the flow is done | check_problem_record_gate, check_urgent_fix_gate, verify_problem_closure_gate; at release: report_problem_trends_gate | — |
| 13 Change request (SUP.10 Change request management) | On a changed wish: records and analyses the change request as an issue; once the architect approves it, the change re-enters the flow at stage 1, and every pull request that builds it names it; its gates run on every pull request once the flow is done | check_change_record_gate, verify_change_approval_gate, verify_change_trace_gate; at release: verify_change_closure_gate | Architect approves the change (*/approve-change*) |

*Principle* gates come from practices the principles require beyond ASPICE (§ 4.2).

### What CI fails on

CI runs the stage resolver on every pull request and every push to the main
branch. The resolver works out from what is on disk where the product stands,
running each gate once per walk, also one that several stages list (its
result depends only on the product), and CI fails on three things:

1. **The always-on gates.** Framework integrity, the CI file's gates job, the
   feedback log, the reviewed delivery, the commit conventions and the kept
   history run on every change from the setup on, whatever stage the product
   is in. They guard the change itself, not a stage's work. Two of them read
   the code host (*host_gates*: framework integrity and the reviewed
   delivery); they run where a host is configured — always in CI, on a
   developer's machine once *QF_HOST_TOKEN* is set — so the agent's work on
   the machine is not blocked before a pull request exists.
2. **Every finished stage.** A stage that was finished once stays enforced:
   a change that breaks its work fails CI. A stage with a checkpoint is
   finished once its checkpoint has been approved, even if a later change
   made that approval outdated; changing a sealed stage's work therefore
   needs the seal again: the change travels on *checkpoint/&lt;n&gt;*, whose
   merge is the new approval. On that pull request the stage is the current
   one again, the walk stops there, and only its approval's own findings
   (MISSING_APPROVAL, APPROVAL_OUTDATED) wait for the merge; every other
   finding of its work fails. A stage without a
   checkpoint is finished once its *stage done* record exists: the agent
   writes it, as it records an approval, when the stage's gates first pass.
   The resolver counts such a stage as done only with its record, so the
   record cannot be skipped. The first record says the stage was finished
   once. A stage built from the requirements — stages 3 to 7 — is done only
   while no requirement was added or changed since its latest record: after a
   change request on a built product, it is the current stage again, its work
   still enforced, until it is brought up to the changed requirements and
   recorded again, naming them. Until then, a finding that names one of those
   requirements is the change's work to come, not broken work: it is reported,
   so the merge of the change's checkpoint 2 leaves the main branch green and
   no other pull request waits for the change; it is enforced again by the
   stage's record, which needs its gates to pass, and while a release is
   proposed. A changed requirement needs no decision record of its own: a
   record is written only for a real choice.
3. **A missing seal.** A pull request waiting for a person's approval
   — the results, a question of what is wanted, or a checkpoint's pull
   request waiting for the architect — fails, so it does not
   merge before it.

The **current stage**, the first one not done and never finished, is work in
progress. Its findings are reported but do not fail CI. They are enforced
where a stage ends: its checkpoint is not given while they remain, and while a
release is proposed every stage is enforced, so no release is made while any
finding remains. So a framework bump, a tooling or documentation change, a stage
split over several pull requests, and a checkpoint approval that moves the
product to the next stage all pass.

**Every gate not run is reported.** The resolver lists each gate it did not
run, with the reason: its stage is not reached yet (*stage_not_reached*), it is
planned and not built (*planned*), or it reads the code host and none is
configured (*no_host*). CI prints the list, so no pull request looks more checked than it was.

### The tech stack

Before any code is written, the product's tech stack — every tool the product
takes from outside: language, runtime, frameworks, libraries, data stores,
models and outside services, and the tools that test, check, scan, build and
deliver it — is known, so every plugin generates code for it.

**When.** The stack is the **first decision of SWE.2 architecture** (stage 3),
after the requirements are approved and before the components are designed:

- **Not before the requirements.** The choice depends on what they state —
  performance, security, platform, operating environment. On the bridge: wood or
  stone depends on the load (two carts), the lifespan (50 years) and what is at
  hand (no quarry nearby), and those are written on the wish cards.
- **Not after the architecture.** The components and their interfaces already
  depend on the stack; a web service in Python and an embedded module in C are
  different architectures.

**Given stacks are requirements.** When part of the stack is not a choice (*the
company only runs Java*, *it must use the existing PostgreSQL*), it enters at
SWE.1 as a requirement of kind **constraint**. The stack proposal may not
contradict a constraint; it decides only what is still open.

**Who.** The agent proposes the stack, through *create_architecture_plugin*, with
a decision record naming the alternatives considered and why this one fits the
requirements. The architect approves it at **checkpoint 3**, on its pull request
from *checkpoint/3*, like every other checkpoint. Checkpoints are numbered in the order they occur:
1 diagram, 2 requirements, 3 tech stack, 4 the results of software
verification, 5 acceptance.

**Where it lives.** In its own work product, contract *stack.v2* — not in
*quality_framework_config.yaml*, which is human-owned framework configuration (paths, slots) and must
be valid before the agent starts, when no stack exists yet. *stack.v2* holds the
tools only. How the product is tested — the command that runs each verification
suite — is a decision of the verification plan, written with each level's tests
(decision 10 of the architecture stage).

**Every area, chosen or not needed.** The stack is a list of rows, one per
tool, each in an **area** — on the bridge, a **material kind**: stone, timber,
mortar, the crane. Every stack holds the same areas, so none is silently
skipped: language, runtime, package manager, frameworks, libraries, data
stores, LLM, external services, test runner, lint, format, static analysis,
secrets scanner, dependencies scanner, build, deployment, version control,
CI/CD, task management, requirements engineering, documentation, diagram tool.
An area the product does without is **struck off the list**: one row marked
*not needed*, with the reason. Five areas the framework gives — version
control, CI/CD and task management (GitHub, GitHub Actions, GitHub Issues),
requirements engineering and the diagram tool (the plugins in *quality_framework_config.yaml*'s
slots) — are rows like the others, so the architect sees one complete picture.
The architect reads the stack as a table — *Area · Tool · Version · Status*,
chosen or not needed — that *write_stack_table_tool* prints from it.

| Area | Description | Can be not needed | Given by the framework |
|---|---|---|---|
| *language* | What the code is written in | no | — |
| *runtime* | What the code runs on | yes | — |
| *package_manager* | What the code installs its dependencies with; with *run*, the command that installs them into a fresh checkout (e.g. `npm ci`), when a suite runs a tool it installs | yes | — |
| *frameworks* | What the code is built on | yes | — |
| *libraries* | The libraries the code uses, one row each | yes | — |
| *data_stores* | Where the product keeps its data | yes | — |
| *llm* | The models the product calls | yes | — |
| *external_services* | The outside services the product calls (e.g. a REST API) | yes | — |
| *test_runner* | The tools that run the suites, each with *version_command* | no | — |
| *lint* | The coding-rule check, with *run* and *version_command* | no | — |
| *format* | The formatting check, with *run* and *version_command* | no | — |
| *static_analysis* | Deeper code checks (types, bugs), with *run* and *version_command* | yes | — |
| *secrets_scanner* | Finds leaked secrets on every pull request, with *run*, *version_command*, its SARIF *results* and its *completed_exit_codes* | no | — |
| *dependencies_scanner* | Finds vulnerable dependencies on every pull request, with *run*, *version_command*, its SARIF *results* and its *completed_exit_codes* | no | — |
| *build* | How the product is packaged | yes | — |
| *deployment* | How the product is delivered | yes | — |
| *version_control* | Where the code and its history live | yes | GitHub |
| *ci_cd* | What runs the gates on every push | yes | GitHub Actions |
| *task_management* | Where faults, problems and changes are tracked | yes | GitHub Issues |
| *requirements_engineering* | The plugin that writes the requirements | yes | the plugin in *quality_framework_config.yaml*'s *create_requirements_plugin* slot |
| *documentation* | How the product is documented | yes | — |
| *diagram_tool* | The plugin that draws the diagrams | yes | the plugin in *quality_framework_config.yaml*'s *create_diagram_plugin* slot |

**Requirements name suites, the plan names commands, the stack names tools.** A
requirement says how it is verified by naming a **verification suite** from a
fixed vocabulary (e.g. *unit*, *integration*, *software*, *bench*, *security*,
*e2e*), never a tool. On the bridge, the card says *load test*; only after the
architect chooses stone do the materials say which jack and which
sensors, and the test plan how the load test is run with them. The requirement
does not change whichever stack wins.

**Gates.**

| Gate | What it verifies |
|---|---|
| check_stack_decision_gate | The stack follows *stack.v2* with exact versions; a decision record with alternatives exists; every area has a row, a tool or not needed with its reason (MISSING_STACK_AREA, MISSING_REASON); the areas the framework gives name its tools (GIVEN_AREA_MISMATCH) |
| verify_stack_approval_gate | Checkpoint 3 is recorded, on the current stack content, before the first component design |

**Not checkable:** that the stack really respects every constraint requirement,
fits the non-functional requirements and can run every suite the requirements
name, and that a *not needed* reason holds — the architect confirms it at
checkpoint 3.

**What *stack.v2* holds.** One row per tool: its area, the tool, its exact
version (the areas the framework gives carry none) and optionally its purpose;
the *version_command* of every tool the framework runs (test runners, checks,
scanners); the command of every coding-principle check (*lint*, *format*,
*static_analysis*) and of the two scanners, with the scanners' SARIF results;
the file patterns of the code, the environment read patterns, and the path of
the decision record. Language, test runner, lint, format and the two scanners
cannot be struck off: the gates run them. A requirement's instrument is a suite
from the fixed vocabulary; a framework test keeps the vocabulary of
*requirement.v1* and of the plan's sections the same (the plan alone adds
*validation*, which no requirement names).

**Constraints derive from wishes.** A constraint given by
the customer (*must run on Java 21*) comes from a wish, not from a diagram
element. Its *derived_from* names that wish as *W-&lt;n&gt;* — the wish IDs the
diagram is already linked to. Only kind *constraint* may do so (enforced by
*requirement.v1*); every other kind derives from a diagram element, so the
coverage check stays intact. *verify_requirements_to_diagram_link_gate* also
checks that the wish exists (UNKNOWN_WISH). The bare *W-&lt;n&gt;* form, not
*wish#W-&lt;n&gt;*, cannot be mistaken for a reference into a diagram named *wish*.

#### Sequence — who calls whom

The same stages as messages in time: the ASPICE Agent calls a plugin, runs the
gates on its output, and calls a person at each checkpoint. A failing gate sends
the work back to the plugin that produced it (up to 3 retries, then the
architect).

```mermaid
sequenceDiagram
  autonumber
  actor C as Customer
  actor A as Architect
  participant AG as ASPICE Agent
  participant DP as create_diagram_plugin<br/>(e.g. archify)
  participant PL as create_* plugins<br/>(requirements, architecture, detailed design,<br/>unit tests, unit code, integration tests,<br/>software tests, validation scenarios)
  participant RV as review_pull_request_plugin<br/>(reviewer agent)
  participant G as Gates
  actor R as Person (reviewer, approver)
  participant CI as Repository + CI

  C->>AG: Wishes document (W-01, W-02 …)
  CI->>G: On every change, whatever the stage: verify_framework_integrity_gate, verify_required_checks_gate, check_framework_feedback_gate, verify_delivery_reviewed_gate, verify_approver_bot_decisions_gate, check_commit_conventions_gate, verify_history_kept_gate

  rect rgba(59,110,158,0.12)
  Note over C,CI: 1 · SWE.2 Software architecture — diagram, drawn first
  loop until the architect approves
    AG->>DP: Draft the diagram from the wishes (rules: draw_diagram_skill)
    DP-->>AG: Draft diagram and its picture, every element names its wish
    AG->>G: check_diagram_contract_gate, verify_diagram_to_wishes_link_gate
    G-->>AG: Pass (on fail, back to the plugin)
    AG->>A: Checkpoint 1 — review the diagrams on their review page
    A-->>AG: Corrections or approval
  end
  AG->>G: verify_diagram_approval_gate
  end

  rect rgba(59,110,158,0.06)
  Note over C,CI: 2 · SWE.1 Software requirements
  loop until the architect approves
    AG->>PL: Derive system- and software-level requirements from the diagram (rules: write_requirements_skill, define_glossary_terms_skill, specify_nfr_measurement_skill)
    PL-->>AG: Requirements
    AG->>AG: render_review_tool: the review page
    AG->>G: check_requirements_contract_gate, verify_requirements_to_diagram_link_gate, check_glossary_gate
    G-->>AG: Pass (on fail, back to the plugin)
    AG->>A: Checkpoint 2 — approve the requirements on the review page
    A-->>AG: Approval, corrections, or the diagram is wrong (back to 1)
  end
  AG->>G: verify_requirements_approval_gate
  end

  rect rgba(59,110,158,0.12)
  Note over C,CI: 3 · SWE.2 Software architecture
  AG->>PL: Propose the tech stack from the requirements and constraints (rules: choose_stack_skill, record_decisions_skill)
  PL-->>AG: Stack + decision record
  AG->>G: check_stack_decision_gate, verify_decision_records_gate
  AG->>A: Checkpoint 3 — approve the tech stack
  A-->>AG: Approval or changes
  AG->>PL: Software components and interfaces, refining the diagram (rules: write_design_skill, ensure_testability_skill, create_security_tests_skill)
  PL-->>AG: Architecture model
  AG->>G: verify_stack_approval_gate, check_design_contract_gate, check_testability_gate
  G-->>AG: Pass (on fail, back to the plugin)
  end

  rect rgba(59,110,158,0.06)
  Note over C,CI: 4 · SWE.3 Software detailed design (BP1–BP2)
  AG->>PL: Detailed design of the software units, per component (rules: write_detailed_design_skill, validate_env_config_skill, record_decisions_skill)
  AG->>DP: Draw the design diagrams
  PL-->>AG: Detailed design
  AG->>G: check_detailed_design_contract_gate
  end

  rect rgba(59,110,158,0.12)
  Note over C,CI: 5 · SWE.4 Software unit verification — unit tests first
  AG->>PL: Unit tests + one stub per unit, without the code, one test-only commit (rules: enforce_test_first_skill, validate_env_config_skill, create_security_tests_skill)
  PL-->>AG: Every new test fails (RED)
  AG->>G: check_verification_plan_gate, verify_test_first_gate
  end

  rect rgba(59,110,158,0.06)
  Note over C,CI: 6 · SWE.3 unit construction (BP3) + SWE.4 Software unit verification
  AG->>PL: Replace the stubs until the tests pass, never edit a test (rules: enforce_test_first_skill, construct_units_skill, run_verification_suites_skill, validate_env_config_skill, create_security_tests_skill, emit_log_events_skill)
  PL-->>AG: Tests pass — GREEN, then refactor
  AG->>G: verify_test_first_gate, verify_code_to_design_link_gate, check_stack_commands_gate, verify_tests_to_requirements_link_gate, check_env_config_gate, verify_security_tests_gate, check_time_budget_gate
  G-->>AG: Pass (on fail, back to the plugin whose work broke)
  end

  rect rgba(59,110,158,0.12)
  Note over C,CI: 7 · SWE.5 Software component verification and integration verification
  AG->>PL: Component tests, then integration tests along the flows, test-only commit — then the unit code plugin until they pass (rules: verify_integration_skill, emit_log_events_skill)
  PL-->>AG: Tests and results
  AG->>G: check_verification_plan_gate, verify_test_first_gate, verify_tests_to_components_link_gate, verify_tests_to_flows_link_gate, verify_log_events_gate, check_time_budget_gate
  G-->>AG: Pass (on fail, back to the plugin)
  end

  rect rgba(59,110,158,0.06)
  Note over C,CI: 8 · SWE.6 Software verification
  AG->>PL: Test the integrated software against every requirement, test-only commit — then the unit code plugin (rules: verify_software_skill, configure_observability_skill, specify_nfr_measurement_skill)
  PL-->>AG: Results, measured values
  AG->>G: check_verification_plan_gate, verify_test_first_gate, verify_software_tests_to_requirements_link_gate, verify_nfr_thresholds_gate, check_observability_gate, check_verification_report_gate, check_time_budget_gate
  G-->>AG: Pass (on fail, back to the plugin)
  R->>CI: Checkpoint 4 — approve the results on the host
  end

  rect rgba(181,118,31,0.10)
  Note over C,CI: 9 · SUP.1 Quality assurance
  AG->>CI: Open the pull request
  CI->>G: Re-run every gate: the always-on gates and scan_security_gate
  AG->>RV: Review the pull request's head, in the reviewer's own session (rules: review_code_skill, report_framework_feedback_skill, track_nonconformances_skill)
  RV->>CI: Review, posted from its own account
  opt the pull request asks a question of what is wanted
    R->>CI: Answer it, approve the head on the host
  end
  end

  rect rgba(181,118,31,0.05)
  Note over C,CI: 10 · SUP.8 Configuration management
  AG->>CI: Merge to the main branch (rules: record_baseline_skill)
  CI->>G: check_config_items_gate, check_track_rule_gate, verify_architecture_tests_gate
  opt the architect asks for a release
    AG->>CI: Release branch, release record (write_release_tool), its pull request
    CI->>G: verify_baseline_gate
  end
  end

  rect rgba(79,138,74,0.12)
  Note over C,CI: 11 · VAL.1 Validation
  AG->>PL: Validation scenarios from the wishes only (rules: validate_release_skill)
  AG->>G: verify_acceptance_to_wishes_link_gate
  opt release
    R->>CI: Deploy the release pull request's head to staging (the product's pipeline)
    AG->>CI: Validation record (write_validation_record_tool)
    CI->>G: verify_release_evidence_gate, check_nonconformances_gate, check_escalations_gate, report_quality_trends_gate, check_retro_actions_gate
    AG->>C: Checkpoint 5 — accept against the wishes
    alt accepted
      C-->>AG: Accepted
      AG->>CI: Merge — CI tags the release
    else rejected
      C-->>AG: Rejected, with a reason
      AG->>CI: Close the release pull request — the reason becomes a new or amended wish
    end
  end
  end

  rect rgba(181,118,31,0.10)
  Note over C,CI: 12 · SUP.9 Problem resolution management — on a reported defect
  R->>AG: A defect is reported
  AG->>CI: Record and analyse the problem issue (rules: resolve_problems_skill, enforce_test_first_skill)
  opt critical
    R->>CI: /authorize-urgent-fix
  end
  AG->>PL: Reproduce with a failing test (@problem), then fix the code — delivered as any pull request (9)
  CI->>G: check_problem_record_gate, check_urgent_fix_gate, verify_problem_closure_gate, report_problem_trends_gate
  end

  rect rgba(181,118,31,0.05)
  Note over C,CI: 13 · SUP.10 Change request management — on a changed wish
  C->>AG: I now need something different from what was agreed
  AG->>CI: Record and analyse the change request issue (rules: manage_changes_skill)
  R->>CI: /approve-change (a person in change_approvers)
  AG->>AG: Re-enter the flow at 1 as a new or amended wish
  CI->>G: check_change_record_gate, verify_change_approval_gate, verify_change_trace_gate, verify_change_closure_gate
  end
```

#### Sequence — every plugin and skill

The same sequence in detail: every plugin and framework skill the ASPICE Agent
calls at each stage. Plugins produce the work; framework skills are the rules
the agent loads alongside them. Archify and the methods shipped with the
framework fill the slots here; each stage names its plugin in the slot table, so
any of them can be swapped.

```mermaid
sequenceDiagram
  autonumber
  box rgb(246,227,200) People
    actor C as Customer
    actor A as Architect
    actor R as Person (reviewer, approver)
  end
  participant AG as ASPICE Agent
  box rgb(219,231,243) Plugins
    participant ARC as create_diagram_plugin<br/>(archify)
    participant SPEC as create_requirements_plugin<br/>(derive_requirements_plugin)
    participant ARCH as create_architecture_plugin<br/>(derive_architecture_plugin)
    participant DDS as create_detailed_design_plugin<br/>(derive_detailed_design_plugin)
    participant TST as create_unit_tests_plugin<br/>(derive_unit_tests_plugin)
    participant APP as create_unit_code_plugin<br/>(derive_unit_code_plugin)
    participant INT as create_integration_tests_plugin<br/>(derive_integration_tests_plugin)
    participant SWT as create_software_tests_plugin<br/>(derive_software_tests_plugin)
    participant REV as review_pull_request_plugin<br/>(derive_review_plugin)
    participant VAL as create_validation_scenarios_plugin<br/>(derive_validation_scenarios_plugin)
  end
  box rgb(232,236,242) Framework skills — the rules loaded alongside
    participant DRW as draw_diagram_skill
    participant RQA as write_requirements_skill
    participant GLO as define_glossary_terms_skill
    participant NFR as specify_nfr_measurement_skill
    participant STK as choose_stack_skill
    participant DA as write_design_skill
    participant ADR as record_decisions_skill
    participant TD as ensure_testability_skill
    participant STT as create_security_tests_skill
    participant DDA as write_detailed_design_skill
    participant ENV as validate_env_config_skill
    participant TDD as enforce_test_first_skill
    participant CON as construct_units_skill
    participant VSE as run_verification_suites_skill
    participant LOG as emit_log_events_skill
    participant VIN as verify_integration_skill
    participant VSW as verify_software_skill
    participant OBS as configure_observability_skill
    participant CRV as review_code_skill
    participant FF as report_framework_feedback_skill
    participant NC as track_nonconformances_skill
    participant BSL as record_baseline_skill
    participant SAG as validate_release_skill
    participant PRB as resolve_problems_skill
    participant CHG as manage_changes_skill
  end
  box rgb(226,239,224) Checks
    participant G as Gates
    participant CI as Repository + CI
  end

  C->>AG: Wishes document (W-01, W-02 …)
  CI->>G: On every change, whatever the stage: verify_framework_integrity_gate, verify_required_checks_gate, check_framework_feedback_gate, verify_delivery_reviewed_gate, verify_approver_bot_decisions_gate, check_commit_conventions_gate, verify_history_kept_gate

  rect rgba(59,110,158,0.12)
  Note over C,CI: 1 · SWE.2 Software architecture — diagram, drawn first
  AG->>DRW: Load the diagram rules
  loop until the architect approves
    AG->>ARC: Draft the diagram from the wishes
    ARC-->>AG: Draft diagram and its picture, every element names its wish
    AG->>G: check_diagram_contract_gate, verify_diagram_to_wishes_link_gate
    G-->>AG: Pass (on fail, back to create_diagram_plugin)
    AG->>A: Checkpoint 1 — review the diagrams on their review page
    A-->>AG: Corrections or approval
  end
  AG->>G: verify_diagram_approval_gate
  end

  rect rgba(59,110,158,0.06)
  Note over C,CI: 2 · SWE.1 Software requirements
  AG->>RQA: Load the requirement rules (fields, level, kind, criticality)
  AG->>GLO: Load the glossary rules
  AG->>NFR: Load the rules for non-functional requirements
  loop until the architect approves
    AG->>SPEC: Derive system- and software-level requirements from the diagram
    SPEC-->>AG: Requirements + glossary entries
    AG->>AG: render_review_tool: the review page
    AG->>G: check_requirements_contract_gate, verify_requirements_to_diagram_link_gate, check_glossary_gate
    G-->>AG: Pass (on fail, back to create_requirements_plugin)
    AG->>A: Checkpoint 2 — approve the requirements on the review page
    A-->>AG: Approval, corrections, or the diagram is wrong (back to 1)
  end
  AG->>G: verify_requirements_approval_gate
  end

  rect rgba(59,110,158,0.12)
  Note over C,CI: 3 · SWE.2 Software architecture
  AG->>STK: Load the stack rules
  AG->>ADR: Load the decision record rules
  AG->>ARCH: Propose the tech stack from the requirements and constraints
  ARCH-->>AG: Stack + decision record
  AG->>G: check_stack_decision_gate, verify_decision_records_gate
  AG->>A: Checkpoint 3 — approve the tech stack
  A-->>AG: Approval or changes
  AG->>DA: Load the design document rules
  AG->>TD: Load the testability rules (ports, composition root)
  AG->>STT: Load the security test templates (trust boundaries)
  AG->>ARCH: Software components and interfaces, refining the diagram
  ARCH-->>AG: Architecture model + decision records
  AG->>G: verify_stack_approval_gate, check_design_contract_gate, check_testability_gate
  G-->>AG: Pass (on fail, back to create_architecture_plugin)
  end

  rect rgba(59,110,158,0.06)
  Note over C,CI: 4 · SWE.3 Software detailed design (BP1–BP2)
  AG->>DDA: Load the detailed design rules
  AG->>ENV: Load the configuration rules
  AG->>ADR: Load the decision record rules (the person decides only on a critical requirement)
  AG->>DDS: Detailed design of the software units, per component
  DDS->>ARC: Draw the design diagrams
  DDS-->>AG: Detailed design
  AG->>G: check_detailed_design_contract_gate
  G-->>AG: Pass (on fail, back to create_detailed_design_plugin)
  end

  rect rgba(59,110,158,0.12)
  Note over C,CI: 5 · SWE.4 Software unit verification — unit tests first
  AG->>TDD: Load the TDD rules (RED, GREEN, REFACTOR)
  AG->>ENV: Load the configuration rules
  AG->>STT: Load the security test templates
  AG->>TST: Without the code: unit section of the plan, unit tests + one stub per unit, one test-only commit per component
  TST-->>AG: Test-only commit
  AG->>G: check_verification_plan_gate, verify_test_first_gate (red run — every new test fails)
  G-->>AG: Pass (on fail, back to create_unit_tests_plugin)
  end

  rect rgba(59,110,158,0.06)
  Note over C,CI: 6 · SWE.3 unit construction (BP3) + SWE.4 Software unit verification
  AG->>TDD: Load the TDD rules
  AG->>CON: Load the unit construction rules
  AG->>VSE: Load the verification rules (suites per level)
  AG->>ENV: Load the configuration rules
  AG->>STT: Load the security test templates
  AG->>LOG: Load the logging rules
  AG->>APP: Replace the stubs until the tests pass, never edit a test
  APP-->>AG: Tests pass — GREEN, then refactor
  AG->>G: verify_test_first_gate, verify_code_to_design_link_gate, check_stack_commands_gate, verify_tests_to_requirements_link_gate, check_env_config_gate, verify_security_tests_gate, check_time_budget_gate
  G-->>AG: Pass (on fail, back to the plugin whose work broke)
  end

  rect rgba(59,110,158,0.12)
  Note over C,CI: 7 · SWE.5 Software component verification and integration verification
  AG->>VIN: Load the integration verification rules
  AG->>LOG: Load the logging rules
  AG->>INT: Integration section of the plan, component tests, integration tests along the flows — test-only commit
  INT-->>AG: Tests
  AG->>APP: Change the code until they pass, never edit a test
  APP-->>AG: Tests pass
  AG->>G: check_verification_plan_gate, verify_test_first_gate, verify_tests_to_components_link_gate, verify_tests_to_flows_link_gate, verify_log_events_gate, check_time_budget_gate
  G-->>AG: Pass (on fail, back to the plugin whose work broke)
  end

  rect rgba(59,110,158,0.06)
  Note over C,CI: 8 · SWE.6 Software verification
  AG->>VSW: Load the software verification rules
  AG->>OBS: Load the observability rules (alerts, dashboards, health checks)
  AG->>NFR: Load the measurement rules
  AG->>SWT: Software section of the plan, a test per requirement (system-level ones end-to-end), measurements, observability — test-only commit
  SWT-->>AG: Tests
  AG->>APP: Change the code until they pass, never edit a test
  APP-->>AG: Results, measured values
  AG->>G: check_verification_plan_gate, verify_test_first_gate, verify_software_tests_to_requirements_link_gate, verify_nfr_thresholds_gate, check_observability_gate, check_verification_report_gate, check_time_budget_gate
  G-->>AG: Pass (on fail, back to the plugin whose work broke)
  R->>CI: Checkpoint 4 — approve the results on the host
  end

  rect rgba(181,118,31,0.10)
  Note over C,CI: 9 · SUP.1 Quality assurance
  AG->>CI: Push the branch, open the pull request
  CI->>G: Re-run every gate: the always-on gates and scan_security_gate
  AG->>CRV: Load the review checklist
  AG->>NC: Load the non-conformance rules
  AG->>REV: Review the pull request's head, in the reviewer's own session
  REV->>CI: Review, posted from its own account
  opt the pull request asks a question of what is wanted
    R->>CI: Answer it, approve the head on the host
  end
  AG->>FF: Record any framework weakness found
  end

  rect rgba(181,118,31,0.05)
  Note over C,CI: 10 · SUP.8 Configuration management
  AG->>BSL: Load the baseline rules (commits, branches, releases)
  AG->>CI: Merge the accepted pull request to the main branch
  CI->>G: check_config_items_gate, check_track_rule_gate, verify_architecture_tests_gate
  opt the architect asks for a release
    AG->>CI: Release branch, release record (write_release_tool), its pull request
    CI->>G: verify_baseline_gate
  end
  end

  rect rgba(79,138,74,0.12)
  Note over C,CI: 11 · VAL.1 Validation
  AG->>SAG: Load the validation rules
  AG->>VAL: Validation scenarios and the plan's validation section, from the wishes only
  VAL-->>AG: Scenarios
  AG->>G: verify_acceptance_to_wishes_link_gate
  opt release
    R->>CI: Deploy the release pull request's head to staging (the product's pipeline)
    AG->>CI: Validation record of the deployed commit (write_validation_record_tool)
    CI->>G: verify_release_evidence_gate, check_nonconformances_gate, check_escalations_gate, report_quality_trends_gate, check_retro_actions_gate
    AG->>C: Checkpoint 5 — accept against the wishes
    alt accepted
      C-->>AG: Accepted
      AG->>CI: Merge — CI tags the release
    else rejected
      C-->>AG: Rejected, with a reason
      AG->>CI: Close the release pull request — the reason becomes a new or amended wish
    end
  end
  end

  rect rgba(181,118,31,0.10)
  Note over C,CI: 12 · SUP.9 Problem resolution management — on a reported defect
  R->>AG: A defect is reported
  AG->>PRB: Load the problem rules
  AG->>TDD: Load the TDD rules
  AG->>CI: Record and analyse the problem issue (cause, impact, severity, origin, escape)
  opt critical
    R->>CI: /authorize-urgent-fix (a person in urgent_approvers)
  end
  AG->>TST: Reproduce the defect with a failing test marked @problem — test-only commit
  AG->>APP: Fix the code until it passes, never edit the test
  AG->>CI: Deliver as any pull request (9) — once on main, the reporter gives /confirm-fixed
  CI->>G: check_problem_record_gate, check_urgent_fix_gate, verify_problem_closure_gate, report_problem_trends_gate
  end

  rect rgba(181,118,31,0.05)
  Note over C,CI: 13 · SUP.10 Change request management — on a changed wish
  C->>AG: I now need something different from what was agreed
  AG->>CHG: Load the change rules
  AG->>CI: Record and analyse the change request issue
  R->>CI: /approve-change (a person in change_approvers)
  AG->>AG: Re-enter the flow at 1 as a new or amended wish — every commit names the issue
  R->>CI: the release accepted (checkpoint 5) confirms the change
  CI->>G: check_change_record_gate, verify_change_approval_gate, verify_change_trace_gate, verify_change_closure_gate
  end
```

#### Inside the ASPICE Agent

How the agent itself works: it reads the configuration, works out the current
stage from what is on disk, loads the plugin and rules for that stage, runs the
plugin, runs the gates, retries or escalates on failure, records the human
decision (seals 1, 2, 3 and 5; seal 4 is a review on the code host), and moves
on. Each participant is the tool of that name in *agent/*. Working out the stage from the repository means the
agent can resume at any time without a state file of its own.

Every decision put to a person is a *choice* (*choice.v1*), always the same
card: the question; *Why you* — why this person is asked — and *Before* —
what they already answered on the same matter — when either applies; the
options, explained in sentences with no requirement ID; the options to select,
short labels numbered from 1; and, when something decides one, a proposal with
its reason, accepted with Y.

```
Question: What happens when the user enters a wrong password?
Why you: A security requirement: who may sign in.
Before: On 2026-10-21 you answered: lock the account after three attempts.
Options: We could block the account immediately, or give the user two more chances.
Select your option: 1. block immediately, 2. give two more chances
Proposed: 2. give two more chances — the sign-in diagram shows three attempts.
```

*agent/ask_person_tool.py* checks a choice and prints it — in the terminal,
or in Markdown on an issue, where the person answers with their own comment
(a tick edits someone else's comment and proves no person) — and reads the answer:
only a listed number, or Y where a proposal is offered. It holds everywhere a
person decides: the questions of a round (the assumption the work would take
as the proposal), the questions of checkpoint 2, the decision at checkpoints
1, 2, 3 and 5, an escalation, the items of checkpoint 4 on the code host, the
approvals asked for on an issue (each option naming its command), and a
review the watcher stopped. What the person needs to decide — a review page,
a summary, a report — is shown before the choice, never inside it. Appendix
A.1, *One pattern for every decision*. With the approver_bot running, a
terminal choice goes to it first: its lines on the card start with
*┃ APPROVER_BOT*; it decides a choice marked *routine* only in its deciding
modes, and proposes otherwise.

**One layout for the person.** Every page a person reads, and every card,
comes from one renderer, *tools/render_page_tool.py*: a title, one line of
lead, one summary line, then sections; each decision the card above, its lines
always in the same order — Question, Why you, Before, Options, Select,
Proposed, Answer — in the browser, in the terminal and on the code host alike.
Nothing is folded: every line of every card and every row of every table is on
the page. The diagrams and requirements review pages keep their tables inside
the same frame. A framework test fails on a page a tool writes any other way.
Appendix A.1, *One layout for the person*.

**Only a critical requirement asks the person.** A choice of the design or the
build that a critical requirement depends on — criticality high, or kind
security, as checkpoint 2 approved it — is the person's: a decision record
(*decision.v1*) *decided_by: person*, with its question, why they are asked
and a proposal. Every other choice is the agent's, written down as a decision
record *decided_by: agent*, with the requirements it serves, why it is not
critical and where it is in the work (path:line); the agent never decides a
critical one (*AGENT_DECIDED_CRITICAL*). Nothing is asked twice: a record that
changes an earlier one supersedes it, and the earlier choice is its *Before*.
The **decisions page**, *<decisions_dir>/index.html*, written by
*agent/render_decisions_tool.py*, lists them in four sections, nothing folded:
*Waiting for you*, *Answered by you*, *Decided by the agent* — each with a
*Change this* link that opens a change request filled in with the decision —
and *Recorded with the architecture* (the records checkpoint 3 approves).
*render_decisions_tool.py --ask ADR-NNNN* prints the person's decision as the
card, and *--answer* records their Y or number. Appendix A.4, *Who decides a
design choice*.

A page written for the person opens itself: *render_diagram_review_tool* and
*render_review_tool* and *render_decisions_tool*, run from the command line,
open the page they write in
the browser of the computer the agent runs on and print its full path —
never in CI or a test run — so the person never copies a path; the agent
opens any other page it makes for them the same way, and the checkpoint-4
comment on the code host. When a pull request waits for a person's review,
the review watcher opens where they act — the checkpoint-4 comment, else the
pull request's changes, where *Review changes → Approve* is — once per head.

```mermaid
sequenceDiagram
  autonumber
  actor H as Person<br/>(architect, reviewer, customer)
  actor A as Architect
  box rgb(219,231,243) ASPICE Agent — inside
    participant OR as run_aspice_agent<br/>(orchestrator)
    participant CFG as read_config_tool
    participant SR as resolve_stage_tool
    participant SL as load_skills_tool
    participant GR as run_gates_tool
    participant RP as count_retries_tool
    participant CP as record_checkpoint_tool
    participant RS as record_stage_done_tool
    participant RR as render_review_tool
    participant RD as render_diagram_review_tool
    participant QA as record_answer_tool
    participant AP as ask_person_tool
    participant DP as render_decisions_tool
  end
  participant ST as read_stages_tool<br/>(stages.yaml)
  participant SK as Plugin + framework skills
  participant G as Gate scripts
  participant REPO as Repository<br/>(artifacts, approvals, results)

  H->>OR: Start, or resume work on the product
  OR->>OR: Authorize — a question is answered, nothing changes
  OR->>CFG: Load the configuration
  CFG->>REPO: Read quality_framework_config.yaml (paths, slot table) and find each slot's skill on the machine (environment.yaml)
  REPO-->>CFG: Configuration
  CFG-->>OR: ok, or stop with every problem (e.g. PLUGIN_NOT_INSTALLED)

  loop until complete or blocked
    OR->>SR: Which stage is the product in?
    SR->>ST: The stages, in order
    SR->>GR: Run each stage's gates on what exists
    GR-->>SR: Pass or findings
    SR->>CP: Is its approval current (every hash still matches)?
    CP-->>SR: Current approval, or none
    SR-->>OR: First stage not done — complete, not_implemented, awaiting_checkpoint, in_progress, gates_failing or invalid_config

    alt in_progress or gates_failing
      OR->>SL: Skills for this stage
      SL->>ST: The stage's slot, extra slots and framework skills
      SL->>CFG: Each slot's plugin (pinned)
      SL-->>OR: Plugin skill file + also_plugins + framework_skills
      loop first run + up to 3 retries, until the gates pass
        OR->>SK: Do the work by the method, in the framework's form (+ previous findings, if any)
        SK->>REPO: Write the work product
        opt stage 1
          OR->>RD: Render the diagrams' review page
          RD->>REPO: Review page, each diagram's pictures with its rules and wish links, changes marked
        end
        opt stage 2
          OR->>QA: The criteria and terms not checked yet
          OR->>SK: A fresh session flags the unclear ones, from the requirements, glossary and diagrams alone
          OR->>QA: Record its questions, every criterion checked
          OR->>RR: Render the requirements' review page
          RR->>REPO: Review page, what changed since the previous approval marked, the questions in their rows
        end
        opt stage 4, a requirement changed or a choice to make
          OR->>DP: Each choice a critical requirement depends on, as the card
          DP->>H: Question, why you, before, options, select, proposal
          H-->>DP: Y or a listed number
          OR->>DP: Every other choice: recorded as decided by the agent
          DP->>REPO: Decision records, the decisions page rendered again
        end
        OR->>GR: Run the gates of this stage
        GR->>G: Run each gate script
        G->>REPO: Read the work product and its links
        G-->>GR: Pass or findings
        GR-->>OR: Result
        OR->>RP: Record the attempt
        RP-->>OR: pass, retry (with retries_left) or escalate
      end
      opt pass, and the stage has no closing checkpoint
        OR->>RS: Record the stage done
        RS->>REPO: Stage done record (stage, date, commit)
      end
      opt escalate
        OR->>A: The stage is blocked — the findings of every attempt
        A-->>OR: Fix, guidance for a new round (count_retries_tool reset), or stop
      end
    else awaiting_checkpoint — seal 4
      OR->>H: The pull request waits for your review on the host (the link opens)
    else awaiting_checkpoint — seals 1, 2, 3, 5
      OR->>H: Review this work product (its page opens in the browser)
      opt seal 2, a question open
        loop each question, one at a time
          OR->>AP: The question as a choice
          AP->>H: Question, options, select your option, proposal
          H-->>AP: Y or a listed number
          AP-->>OR: The option selected
          OR->>QA: Record the answer
        end
        OR->>REPO: Each criterion rewritten to the reading chosen, checked again, the page rendered again
      end
      OR->>CP: Wait for the architect on the pull request from checkpoint/n
      H-->>CP: Approve, or request changes with the reason, on the code host (the watcher opens it)
      CP->>REPO: The approved head merged: the merge commit is the record
      opt seal 5
        CP->>H: The GitHub Release opens: accepted on behalf of the customer
      end
    else not_implemented or invalid_config
      OR->>H: Report the reason, and stop
    end
  end

  OR->>H: Close — verified outcome, pending checks, open assumptions, next step
```

### Slots and plugins — one configuration for every plugin

Every stage of the ASPICE Agent that a plugin works is a **slot**, and every
skill set that does the work — the diagram tool (*Archify*), a method shipped
with the framework, or a team's own — is a **plugin** that fills it. Two
questions, two places, the same for every plugin:

| Question | Where | Example |
|---|---|---|
| Which skill fills which stage? | The **slot table** in *quality_framework_config.yaml* | *create_requirements_plugin: quality-framework/derive_requirements_plugin* |
| Where is it installed? | On the machine: the conventional skill folders, or an *environment.yaml* that is never committed | *~/.agents/skills/archify/SKILL.md* |

The slot table, one entry per slot:

```yaml
slots:
  create_diagram_plugin:               archify                                              # 1 · SWE.2, drawn first
  create_requirements_plugin:          quality-framework/derive_requirements_plugin          # 2 · SWE.1
  create_architecture_plugin:          quality-framework/derive_architecture_plugin          # 3 · SWE.2
  create_detailed_design_plugin:       quality-framework/derive_detailed_design_plugin       # 4 · SWE.3
  create_unit_tests_plugin:            quality-framework/derive_unit_tests_plugin            # 5 · SWE.4, tests and stubs first
  create_unit_code_plugin:             quality-framework/derive_unit_code_plugin             # 6 · SWE.3 BP3, then the units
  create_integration_tests_plugin:     quality-framework/derive_integration_tests_plugin     # 7 · SWE.5
  create_software_tests_plugin:        quality-framework/derive_software_tests_plugin        # 8 · SWE.6
  review_pull_request_plugin:          quality-framework/derive_review_plugin                # 9 · SUP.1
  create_validation_scenarios_plugin:  quality-framework/derive_validation_scenarios_plugin  # 11 · VAL.1
```

Stages 10 and 13 have no slot: the agent works them itself with their
rulebook. Stage 12 uses the slots of stages 5 and 6.

- **Plugin versions are not tracked.** Only the work product counts: the gates
  prove it correct, whatever tool or version produced it.
- **Plugins are tools on the person's machine.** They may be installed for one
  project, one user or system-wide, and never belong to the product. The person
  installs them; the framework never does. An *environment.yaml* (contract
  *environment.v1*, never committed) declares skill folders and individual
  plugin paths — *&lt;product&gt;/.qf/environment.yaml* for a project, else
  *~/.config/quality-framework/environment.yaml* for a user; without it, the
  conventional folders (*.agents/skills*, *.claude/skills*, under the product
  and under *~*) are searched. A skill found nowhere is PLUGIN_NOT_INSTALLED,
  naming where it was looked for; an invalid file is INVALID_ENVIRONMENT. The
  gates use no plugin, so CI needs none.
- **Methods shipped with the framework need no installing.** A slot names one
  as *quality-framework/&lt;method&gt;* (§ *Method skills — the schema*).
- **The framework's own rules are not slots.** The framework skills (e.g.
  *write_requirements_skill*, *enforce_test_first_skill*) are loaded next to the
  plugin at their stage; they belong to the framework and are not swapped.
- **The table is checked before anything runs.** A precondition (not a gate)
  verifies that every slot names a skill and that each skill is found.

### How plugins and framework skills work together

A plugin and the framework skills of a stage are **loaded together** into the
ASPICE Agent's context; both are instructions to the same agent, which then does
the work. They do not hand work to each other.

| | Plugin (e.g. *quality-framework/derive_requirements_plugin*) | Framework skill (e.g. *write_requirements_skill*) |
|---|---|---|
| Brings | The **method** — how to work the stage out (what to explore, what to ask, in which order) | The **contract** — what the work product must look like and which rules it follows |
| Example | *Explore the scope, list the scenarios, clarify open questions* | *Every requirement has a UID, Level, Kind, Criticality, Size, Derived from, and acceptance criteria in Given / When / Then* |
| Swappable | Yes — through the slot table | No — it belongs to the framework |

**One stage, step by step** (SWE.1 as the example):

1. The skill loader reads the slot table — *create_requirements_plugin:
   quality-framework/derive_requirements_plugin* — and the framework skills of
   the stage: *write_requirements_skill*, *define_glossary_terms_skill*,
   *specify_nfr_measurement_skill*.
2. The agent loads all of them, with the approved diagram as input.
3. It follows the plugin's method and writes the result **in the framework's
   format**, directly to disk (the requirement files).
4. The gates check the files: *check_requirements_contract_gate*,
   *verify_requirements_to_diagram_link_gate*, *check_glossary_gate*.
5. On findings: up to 3 retries, then the architect. On pass: checkpoint 2.

**When they disagree, the framework wins.** If a plugin has its own format (e.g.
its own specification layout), the gates accept only the framework's contract,
so the plugin's format never reaches the main branch.

**Only the work product on disk counts.** The gates check the result, so they
never need to prove that a plugin was invoked. That is why the framework skills
are contracts and rules ("a requirement looks like this"), not procedures, so
they can be loaded next to any plugin.

### Operating model — humans, agents and gates

People write the wishes, approve the diagrams and accept the result; agents
with skills do the engineering in between; gates — deterministic scripts, never
agents — check that the rules were followed. The architect cannot read every
detail, so the gates are the architect's eyes: they do not prove the product is
right, they close the doors through which hidden defects get in.

| Role | ASPICE | Who | Produces |
|---|---|---|---|
| Customer — writes the wishes | before SWE.1 | Person | Wishes; they say nothing about the solution |
| Diagram drafter — proposes a draft diagram from the wishes | input to SWE.2 | Agent + create_diagram_plugin (Archify) | A draft diagram for the architect to correct |
| Architect — corrects and approves the diagrams | SWE.2, input to SWE.1 | Person | The approved diagrams |
| Scribe — derives the requirements | SWE.1 | Agent + plugin | Requirements derived from the diagrams |
| Craftsmen — architecture, detailed design and code | SWE.2, SWE.3 | Agent + plugins | Architecture, detailed design and code |
| Piece tester | SWE.4 | Agent + plugin | Unit tests and stubs, written first |
| Assembler | SWE.5 | Agent + plugin | Component and integration tests |
| Bridge tester | SWE.6 | Agent + plugin | Software-level tests and measurements |
| Quality inspector | SUP.1 | Gates | Pass or fail on every rule |
| Reviewer | SWE.3 BP5, SUP.1 | Reviewer agent on every pull request; a person on a question of what is wanted | Review on the host |
| Village crew — writes the validation scenarios | VAL.1 | Agent + plugin | Scenarios from the wishes |
| Customer — accepts the release | VAL.1 | Person | Accept or reject |

**Review (four-eyes).** A reviewer agent, different from the author, reviews
every pull request with its own skill and checklist. The person decides what
is wanted and whether it was achieved, never the build in between, which is a
black box to anyone who does not read code: they approve every architecture
pull request, answer the questions of what is wanted the build raises — a gap
in a design no requirement answers, a weakened test, a disputed finding, the
reviewer agent's request, a change of the product's settings — and approve
the results (checkpoint 4). An agent reviewing another agent is not
independent; the person's judgement keeps the independence SUP.1 BP1 asks
for, where they can judge, in plain words.

**From wishes to diagram.** An agent reads the customer's wishes and proposes a
draft diagram with the diagram plugin; the architect corrects it, iterates, and
approves it (checkpoint 1). The wishes stay in the repository (*quality_framework_config.yaml
paths.wishes_file*) as the source of the diagram, so the chain starts at the
customer.

**The wishes are the stakeholder requirements.** ASPICE validates the product
against the *stakeholder requirements* (VAL.1); the wishes play that role. Every
wish carries an identifier, so diagrams, constraint requirements and
validation scenarios trace back to it.

**Every diagram element names its wishes** (*&lt;diagram&gt;.wishes.yaml*). That
closes the chain end to end — wish → diagram → requirement → test → code — and
every wish is either served by the diagram or visibly not.

**The full flow.**

```
Customer: wishes ──► Agent: draft diagram ──► Architect: corrects + approves (1)
   ──► Agent: derives requirements ──► Architect: approves requirements (2)
   ──► Agent: proposes the tech stack ──► Architect: approves the stack (3)
   ──► Agents: architecture, design, tests, code (SWE.2–SWE.6) ──► Gates check every rule
   ──► Reviewer agent on every PR; a person on a question of what is wanted
   ──► Person: approves the results of software verification (4)
   ──► Merge (baseline) ──► Release pull request deployed to staging by the person
   ──► Architect, for the customer: acceptance (5) ──► merged, tagged and published by CI
```

**Human checkpoints.** Five points where a person decides, each on the code
host, so a gate can verify it happened. Checkpoints 1, 2, 3 and 5 are one
person, quality_framework_config.yaml *review.architect*; each travels in a pull request from
*checkpoint/&lt;n&gt;*, which the agent merges only after their approval:

| # | Checkpoint | Who | What they decide | Recorded as |
|---|---|---|---|---|
| 1 | Diagram approval | Architect | "This is the shape I want" — before any requirement is derived | The architect's approval of the *checkpoint/&lt;n&gt;* pull request, and its merge |
| 2 | Approval of the derived requirements | Architect | "These requirements say what I meant" — the last point before the build where the architect can still read everything, because requirements are plain text | The architect's approval of the *checkpoint/&lt;n&gt;* pull request, and its merge |
| 3 | Approval of the tech stack | Architect | "This stack fits the requirements and the constraints" — before any component is designed | The architect's approval of the *checkpoint/&lt;n&gt;* pull request, and its merge |
| 4 | Approval of the results | A person | "What I wanted was achieved" — after software verification, requirement by requirement, on the pull request that brings the results: each high-criticality and security requirement it proves and every one that did not pass, with its test told in plain words and its result | A review on the host, with the answers in CI's review comment |
| 5 | Acceptance of the release | Architect, on behalf of the customer | "This is what the customer needed" (VAL.1) | The architect's approval of the *checkpoint/5* pull request, its merge, and the GitHub Release naming both |

### Independent sessions — one launcher, any LLM

Seven sessions run apart from the orchestrator, each seeing only what its
role may read, so its judgement is not the author's. They start through one
launcher, *tools/start_session_tool.py*, with the command the person names;
no LLM is the default.

| Side | Session | Stage | Sees only | Its own command | Else |
|---|---|---|---|---|---|
| Author — the product's *.env* | Clarify | 2, before checkpoint 2 | the requirements, the glossary, the approved diagrams | *QF_COMMAND_TO_START_CLARIFY_SESSION* | *QF_COMMAND_TO_START_AUTHOR_SESSIONS* |
| | Tester | 5 | a copy of the committed head without its code | *QF_COMMAND_TO_START_TESTER_SESSION* | *QF_COMMAND_TO_START_AUTHOR_SESSIONS* |
| | Coder | 6 | the product | *QF_COMMAND_TO_START_CODER_SESSION* | *QF_COMMAND_TO_START_AUTHOR_SESSIONS* |
| Person — *~/.aspice_agent_secrets/.env* | Reviewer | every pull request | a copy of the head, with the reviewer token | *QF_COMMAND_TO_START_REVIEWER_SESSION* | *QF_COMMAND_TO_START_REVIEW_SESSIONS* |
| | Describe tests | before each review | the tests | *QF_COMMAND_TO_START_DESCRIBE_TESTS_SESSION* | *QF_COMMAND_TO_START_REVIEW_SESSIONS* |
| | Describe design | before each review | the changed designs | *QF_COMMAND_TO_START_DESCRIBE_DESIGN_SESSION* | *QF_COMMAND_TO_START_REVIEW_SESSIONS* |
| | Expect cases | before each review | the criteria and the glossary | *QF_COMMAND_TO_START_EXPECT_CASES_SESSION* | *QF_COMMAND_TO_START_REVIEW_SESSIONS* |

1. **A command, and the model in one place.** Each setting is the agent's
   command line with *{model}* where the model goes and *{prompt}* where the
   prompt goes (e.g. *codex exec --model {model} {prompt}*); the LLM's key
   sits in the same *.env* under the name its command-line tool reads, and
   reaches the session's environment only. A session's own command wins,
   else its side's; the side's is required, and a session that has neither
   does not start. The model of every task — the orchestrator, these seven
   and the approver_bot — is named in the product's committed
   *llm_models_config.yaml* (*llm_models_config.v1*), the one place a team
   chooses its models: a change to it is a change of the product's settings,
   which a person reviews, and the person's side reads it from the default
   branch, so a branch never chooses the reviewer's model. A *{model}*
   without the file, or the file without the *{model}*, stops the session
   with what to change.
2. **Two files, because two sides.** The author's sessions produce or prepare
   the work, and the gates check what they produce, whatever model wrote it:
   their commands are the product's, in its *.env*, ignored by git. The
   person's sessions are the checks on the work: their commands are the
   person's, in *~/.aspice_agent_secrets/.env*, which the author's session
   cannot read or change — the side that is checked never chooses who checks
   it. The reviewer token stays a file of its own in that folder, read by no
   framework tool (stage 9, rule 1).
3. **Isolation by construction.** A session's folder holds only what its role
   may read: clarify and the three describe sessions run in temporary folders
   of their files, each file named in the prompt — a session may read files
   but not list a folder — the reviewer in its copy of the head, the tester in a copy
   of the committed head with every code file removed — a file under
   *code_dir* matching the stack's *code_files* and not the unit suite's
   *test_files*. The rule *the tester never reads the code* holds also when a
   changed requirement brings stage 5 back after the code exists. Its method
   and rules travel into its copy; the framework does not. On a retry the
   findings travel too — the reviewer's under *.qf/reviews/*, the coder's
   report of a test it holds wrong, or the gates' findings in a test file as
   the resolver printed them — none of which a commit holds, so the launcher
   copies the file into the tester's folder and names it to the coder
   (*--findings*); the orchestrator passes what was written, never retells
   it, and never fixes a test file itself.
4. **What comes back.** From the tester's copy only what the tester may write
   reaches the product: the verification plan, and in the component's folder
   test files and the stub of a unit that has no code yet; a stub for a unit
   with code is skipped and the code kept, and any other file is refused and
   listed. The reviewer's copy is compared before and after (stage 9, rule
   1). The coder works in the product: it must see the tests, and the gates
   keep them as the tester wrote them.
5. **One component at a time, one after another.** At stages 5 and 6 the
   orchestrator starts a tester session per component, commits what comes
   back as its test-only commit and runs the gates; once every component's
   tests are committed, a coder session per component. Each component counts
   its own attempts (*count_retries_tool --component*), judged by the findings
   in its own folder alone (FB-8). Sessions never run in
   parallel: the product's commands would compete, and one branch takes one
   commit at a time.
6. **Two models are enough for independence.** One model per side keeps the
   review independent of the work; a session's own command is for when a
   different model makes sense — a cheaper one to describe, another for the
   tester than for the coder.
7. **Each command gives its session's rights, no more.** The folder decides
   what a session sees; its command decides what it may do there. Clarify and
   the three describe sessions read their folder and write nothing; the tester
   reads and writes its copy only; the coder reads and writes the product and
   runs the stack's commands and git's reading commands; the reviewer reads its copy and the framework,
   writes only its record under *.qf/reviews/* and runs git's reading
   commands, the host's and the four framework tools of its runbook.
   *QUICKSTART.md* step 8 gives these rights as Claude Code command lines and
   as a table for any other command-line tool. Each side's fallback is the
   read-only line, so a session whose line is missing stops for lack of
   rights and is never given more. A runbook's commands are written as its
   line allows them: the reviewer's *gh* acts with the token the watcher
   gives the session as *GH_TOKEN*, with no variable in front, and the
   reviewer checks that it acts as one of *review.agents*. A line allows a
   command by its start, one command at a time, and refuses the rest without
   a word; so the coder's prompt and the reviewer's runbook tell each session
   to run every command as the plan, the stack or the runbook write it — no
   pipe, no `&&`, no path to an interpreter, no `git -C` — to read files with
   its own file tools, and that these rules come before any other instruction
   about tools the session was given. What a session must read lies inside
   its folder: the watcher copies the described tests, stories and expected
   cases into the reviewer's copy (FB-84).

### Keeping concerns separate

The implementation keeps three separations visible:

1. **SWE, VAL and SUP never mix.** Every gate belongs to exactly one process
   group, and its location says which: *gates/swe/*, *gates/val/*,
   *gates/sup/*. A SUP gate may read the results other gates produced, but
   never repeats their checks. Shared code lives in *tools/*, which belongs to
   no group.
2. **Framework tests and product gates never mix.** Framework tests check that
   the framework is correct (the rulebook is complete, every gate does what it
   claims); they run in the framework's CI. Product gates check that the product
   follows the rules; they run in the product's CI.
3. **No extra machinery.** Everything runs on a pull request or a release, which
   already exist — no scheduled jobs and no daily exports.

**SUP.1 defines only what makes quality assurance trustworthy**, and references
the rest: gate integrity (the framework pinned and unmodified; the gates run
on every pull request and push, and a merge that bypassed them is caught on
the main branch; a person's approval on changes to the CI file, the framework
pin and *quality_framework_config.yaml*), the rulebook's
completeness (a framework test), trends in the release report, and escalation
checked at release. BP3 and BP4 are references to the SWE and VAL gates.

**The SUP gates:** verify_framework_integrity_gate, verify_required_checks_gate,
verify_delivery_reviewed_gate, verify_approver_bot_decisions_gate, scan_security_gate,
check_framework_feedback_gate, check_nonconformances_gate, check_escalations_gate, report_quality_trends_gate,
check_retro_actions_gate — plus one framework test (rulebook completeness) — for
SUP.1; check_commit_conventions_gate, verify_history_kept_gate,
check_config_items_gate, check_track_rule_gate, verify_architecture_tests_gate,
verify_baseline_gate for SUP.8; check_problem_record_gate,
check_urgent_fix_gate, verify_problem_closure_gate, report_problem_trends_gate
for SUP.9; check_change_record_gate, verify_change_approval_gate,
verify_change_trace_gate, verify_change_closure_gate for SUP.10.

**Two gates serve more than one process.** *check_verification_report_gate*
(SWE.4–SWE.6 BP5, VAL.1 BP5) and *verify_release_evidence_gate* (VAL.1
BP3–BP5) read evidence the other processes produce.

### The rule that holds it together

> **Every row must have its "who checks it" column filled.**

This turns "the principles are the source of truth" into something a script can
verify:

- The practice tables of § 4 are the rulebook: every practice names the gate
  that checks it (**Gate:** …).
- A framework test (*tests/consistency/test_rulebook.py*) fails if a gate script
  belongs to no practice, or a practice names a gate that is neither built nor
  planned for a stage.

A gap between principle and enforcement is closed by **adding the check**, never
by weakening the practice.

**No advisory level.** Every practice is mandatory: its gate blocks. A desired
property that cannot be a hard gate may still be encouraged by **defaults** —
what *create_product_tool* and the shipped methods produce — but it is not a practice and
the framework claims nothing about it.

### What a practice is

> **A practice is a checkable rule that produces or governs a work product, and
> that leaves evidence a gate can verify.**

Practices come in two kinds:

| Kind | What it does | Example | Evidence it leaves |
|---|---|---|---|
| **Produces an artifact** | Creates or changes a work product | Requirement schema, verification plan, generated report | The artifact itself |
| **Governs an activity** | Constrains *how* or *when* something is done | Reviewed merge, escalation of non-conformances, test before code | A record: the pull-request approval, the escalation label, the commit order |

The defining property is the **evidence**, not the artifact. A rule that leaves
no evidence cannot have a gate, and so breaks the rule that every practice has
its gate. That is why a diagram approval typed only in chat (practice 43) cannot
be checked until the approval is recorded on disk.

This matches ASPICE's vocabulary: ASPICE 4.1 speaks of **work products** and
**information items**, and an assessor judges each base practice from that
evidence.

The full chain therefore reads:

```
PRINCIPLE → PRACTICE (rule) → EVIDENCE (work product or record) → GATE (checks the evidence)
```

A practice may serve several base practices at once, and a base practice may
need several practices. The relation is many-to-many because ASPICE splits its
base practices by **activity** (specify, select, perform, trace, communicate)
while a practice is organised by **work product**. Reuse keeps the framework
small, but a practice that serves many base practices needs a gate that checks
every aspect those base practices require — otherwise one gap in the work
product leaves all of them uncovered.


### Naming convention — skills, plugins, gates

Every agent, plugin, skill, gate, adapter and tool is named **action_what_kind**,
words separated by underscores. The name is read by position: the **first word is
the action** — always one verb —, the **last word is the kind**, and everything in
between is the **what** (e.g. *verify · requirements to diagram link · gate*).
Contracts are nouns, named **what_contract**.

| Part | Meaning | Examples |
|---|---|---|
| **action** | What it does | create, write, define, review, check, verify, report, scan |
| **what** | The work product it acts on | diagram, requirements, requirements_to_diagram_link |
| **kind** | agent (the orchestrator), plugin (fills a slot and produces the work), skill (framework rules), gate (deterministic check), adapter (translates a tool's format into a contract), tool (deterministic helper) | agent, plugin, skill, gate, adapter, tool |

**The name is the file name — and the directory.** Each kind has its top-level
directory, and each entity's file carries its name: *agent/run_aspice_agent.md*,
*agent/resolve_stage_tool.py*, *gates/swe/check_requirements_contract_gate.py*,
*adapters/read_archify_diagram_adapter.py*, *tools/emit_findings_tool.py*,
*contracts/requirement_contract.v1.schema.json*. A skill is the exception: it is
a directory with the standard *SKILL.md* inside (*skills/swe/write_requirements_skill/SKILL.md*),
so any Agent Skills host can load it.

Examples: *create_diagram_plugin*, *write_requirements_skill*,
*verify_requirements_to_diagram_link_gate*.

**Gate actions:**

- **check** — the content of one work product against its contract (e.g.
  *check_requirements_contract_gate*).
- **verify** — a link between two work products, an approval or a recorded result
  (e.g. *verify_tests_to_requirements_link_gate*, *verify_diagram_approval_gate*).
- **report** and **scan** — produce evidence (e.g. *report_quality_trends_gate*,
  *scan_security_gate*).

**Only underscores.** A name is also a valid Python module name, spelled the
same in the document, the file name, the findings and the code.

### How the other pieces fit

| Piece | Role in the table |
|---|---|
| Gates | The "who checks it" column. As many as the rows need; small, sharing *tools/* |
| Slots and plugins | The "who writes it" column. One plugin may fill several rows |
| Contracts | The "artifact" column — the schema the gate checks against |
| Manifest | Orders the gates by each row's V stage |


### Base practices and gates

Many-to-many: the 66 base practices in scope are checked by 53 gates — 27 in
*gates/swe/*, 24 in *gates/sup/*, 2 in *gates/val/* — plus one framework test
(rulebook completeness). A few gates serve many base practices (e.g.
*check_verification_plan_gate*, *verify_test_first_gate*); three base practices
have no gate of their own because they only reference others (SUP.1 BP3,
SUP.1 BP4, SUP.8 BP2).

**One file per gate.** Every gate is visible by name in the tree,
*gates/&lt;group&gt;/&lt;gate&gt;.py*, and the code gates share lives in *tools/*.

**Pipeline preconditions are not gates.** They check that the framework can run
(plugins and configuration), not that the product follows a practice; they run
first, and if they fail nothing else runs.

### What is deterministic

**The agent is not one big prompt.** Everything that must give the same answer
every time — which stage the product is in, which skill fills it, whether a gate
passed, how many retries are left, whether an approval is recorded — is a
script. Only the orchestration (running the plugin, reacting to findings) is
done by the LLM. Otherwise the part deciding where the product stands could
guess, which is exactly what the gates exist to prevent.

**The gates are useful without the agent.** They run in CI on every pull request
and protect the main branch no matter who wrote the change — a person, the
ASPICE Agent or any other AI.

### Repository layout

| Folder | Holds |
|---|---|
| *agent/* | The orchestrator (*run_aspice_agent.md*), the start rulebook (*start_product.md*), the stage manifest (*stages.yaml*) and the agent's tools: config reader, stage resolver, skill loader, gate runner, retry counter, checkpoint recorder |
| *gates/swe/*, *gates/sup/*, *gates/val/* | One file per gate |
| *tools/* | The code gates and agent share: readers, the run tool, the report and record writers |
| *adapters/* | One adapter per diagram tool |
| *contracts/* | One JSON Schema per contract, with valid and invalid examples |
| *skills/* | The rulebooks, by process group |
| *plugins/* | The methods shipped with the framework |
| *templates/* | What a product copies: the CI workflows, the framework feedback log |
| *examples/* | The example product and a stand-in method |
| *monitoring/* | The optional cost monitoring: its guides — the common stack (*COST_MONITORING_COMMON_STACK.md*), and the setup for product developers and for framework maintainers (*COST_MONITORING_FOR_PRODUCT_DEVELOPERS.md*, *COST_MONITORING_FOR_FRAMEWORK_MAINTAINERS.md*) — the Grafana dashboard *claude-costs.json*, generated by *make_dashboard.py*, the files that load it and the cost ledger (*provider.yaml*, *costs_datasource.yaml*), and the status line *plan_usage_statusline.py*; no gate or rule reads it |
| *tools/write_cost_ledger_tool.py* | The cost ledger's one table: a session's row — pull request or branch, stage, kind, LLM, how long, tokens, cost — written by the sessions the framework starts and by the orchestrator's status line; standard library only |
| *tests/* | The framework's own tests: schema, consistency, unit, scenarios |
| *docs/* | This document and the changelog |

Every path is relative to the repository root. *.github/workflows/framework-ci.yml*
runs the framework's tests and ruff on every push and pull request.

### Cost monitoring, an optional companion

What the LLM sessions cost is shown outside the framework: the sessions send
their numbers (OpenTelemetry), and a local Grafana stores and shows them. The
framework ships the way to set that up, for macOS, Linux and Windows — one
guide for the stack every setup shares, one per role: a product developer,
one user of their computer; a framework maintainer, who runs a product on the
same computer as a second user — and the dashboard, a file Grafana reads from the
product's *.framework*, so every release brings the dashboard that matches it.
The settings that switch the numbers on sit in files read when a terminal
or a session starts, never in lines typed into a terminal: the two *.env*
files that name the sessions' commands, so every session the framework
starts sends them, and the person's shell profile for their own session —
Claude Code ignores these settings in a repository's own Claude settings. Each session
the framework starts adds three labels of its own: its kind, the stage it works for and, on the
reviewer's side, its pull request. Because the stack keeps 15 days and a stage
can last longer, every such session also adds its row to a cost ledger when it
ends — *&lt;QF_COSTS_DIR&gt;/costs.sqlite*, outside the clone, one per
computer (*tools/write_cost_ledger_tool.py*) — with its pull request or branch,
stage, kind, the program that ran it, how long, and its tokens and cost, which
the session's own answer reports (Claude's *--output-format json*; the
framework reads the answer as text). The person's own session, the
orchestrator, keeps one row of its own, no stage, its cost the running total
its status line sees; the status line finds the ledger in the same *.env*
files, and where it cannot write the row it says why under the prompt. Grafana reads the ledger through a SQLite data source:
the dashboard's *Cost of a stage* shows each stage from its first session to
its last, the effort per LLM, each kind split by LLM and each pull request
split by stage, with a *Pull request* filter. No gate or rule reads any of
it, and a product works the same without it. The agent sets nothing up:
QUICKSTART step 10 points the person to the guide, and closes only once the
agent has found its own session's row in the ledger. The live sections read
Claude Code's numbers; another LLM's need panels of their own, and its ledger
rows count sessions and hours without cost.

### Implementation language

The gates, the diagram adapters and the ASPICE Agent's scripts are written in
**Python 3**. The contracts are YAML and JSON Schema, which Python reads and
validates natively (*PyYAML*, *jsonschema*). Python runs where the gates run —
the product's CI and the machine running the agent — not in the product:
nothing Python ships with it. The framework's own bar is pytest and ruff (lint
and format).

### Where everything lives

| File | Does |
|---|---|
| *tools/render_page_tool.py* | The one layout of every page and every decision a person reads: the page frame, the sections and the card (Question, Why you, Before, Options, Select, Proposed, Answer), in HTML, in the terminal and in Markdown for the code host; nothing folded |
| *tools/read_yaml_blocks_tool.py* | Reads the fenced YAML blocks of requirement and glossary files, with their line numbers |
| *tools/validate_contract_tool.py* | Loads a contract and validates a record against it |
| *tools/create_product_tool.py* | The construction site setup, run from the framework cloned into the product: the git repository, the clone adopted as the submodule, *quality_framework_config.yaml*, the CI workflows, *CODEOWNERS*, the feedback log, and the submodule's release pin staged (starting a product) |
| *tools/emit_findings_tool.py* | Builds and prints a gate result in *findings.v1* |
| *adapters/read_archify_diagram_adapter.py* | Archify JSON + invariants file → element list in *diagram.v1* |
| *gates/swe/check_requirements_contract_gate.py* | The requirement contract across all requirement files |
| *gates/swe/check_glossary_gate.py* | Terms defined once, marked, used, no alias |
| *gates/swe/verify_requirements_to_diagram_link_gate.py* | Requirements ↔ diagram elements and wishes |
| *agent/stages.yaml* | The stage manifest: per stage the process, slot, skills, gates (built, after the checkpoint, and planned), checkpoint and what it approves |
| *agent/read_stages_tool.py* | Reads the manifest for the other agent tools |
| *agent/read_config_tool.py* | Reads *quality_framework_config.yaml* and the machine's *environment.yaml*; runs the pipeline preconditions — every slot's skill found |
| *agent/resolve_stage_tool.py* | The first stage not done — implemented gates passing and checkpoint approval matching the files; the always-on gates and every finished stage enforced, the current stage reported; every gate not run listed with its reason |
| *agent/load_skills_tool.py* | The slot's plugin plus the stage's framework skills |
| *agent/run_gates_tool.py* | Runs the stage's gates and collects their findings, in the order asked for: the gates that run the product's commands one at a time first, the others in parallel; a gate whose result the caller keeps is not run again |
| *agent/count_retries_tool.py* | Counts attempts: 3 retries in a row, then the architect; a pass starts a new round |
| *agent/record_checkpoint_tool.py* | Waits for the architect's decision at checkpoint 1, 2, 3 or 5 on the pull request from *checkpoint/&lt;n&gt;*, and merges its approved head with a merge commit once the crossing sign is ready and no check on the head is still running — the record of the checkpoint; prints the reason of a request for changes; at checkpoint 5 opens the published GitHub Release |
| *agent/record_stage_done_tool.py* | Writes the stage done record as *stage_done.v1*, for a stage without a closing checkpoint once its gates pass; for a stage built from the requirements (stages 3 to 7), again after requirements changed, naming them |
| *agent/render_diagram_review_tool.py* | Renders the diagrams' review page for checkpoint 1 from the committed files: each diagram's pictures with its rules and wish links, what changed since the previous approval marked; the diagram contract gate renders it again to compare, and record_checkpoint_tool merges no approval of a page the files no longer render |
| *agent/render_decisions_tool.py* | Renders the decisions page from the decision records, in the one layout, nothing folded: waiting for the person, answered by them, decided by the agent (each with a *Change this* link), recorded with the architecture; prints the person's decision as the card and records their answer; the decision records gate renders it again to compare |
| *agent/render_review_tool.py* | Renders the requirements' review page for checkpoint 2 from the committed files, what changed since the previous approval marked; the approval gate renders it again to compare, and record_checkpoint_tool merges no approval of a page the files no longer render |
| *agent/run_aspice_agent.md* | The orchestrator: the only LLM part; holds ODD's common steps — Authorize, Classify, Track before write, Close |
| *agent/describe_tests_prompt.md* | The prompt of the session that describes each test from the test alone, never the requirement, for the person's review (§ 5 stage 9, rule 14) |
| *agent/expect_cases_prompt.md* | The prompt of the session that lists the cases each acceptance criterion needs tested, from the criteria alone, never the tests or the code, for the reviewer agent's comparison (§ 5 stage 9, rule 14) |
| *agent/clarify_criteria_prompt.md* | The prompt of the session that flags each criterion or glossary term whose readings would need different tests, before checkpoint 2 (§ 5 stages 1 and 2, rule 27) |
| *agent/record_answer_tool.py* | Records the check for unclear criteria as *question.v1* and the person's answer to each question; lists the criteria and terms not checked yet |
| *agent/describe_design_prompt.md* | The prompt of the session that tells each changed detailed design as stories from the design alone, never the requirements, a gap marked ⚠, for the person's review (§ 5 stage 9, rule 14) |
| *agent/run_reviewer_agent.md* | The reviewer's own session: the only one holding the reviewer agent's token; loads the reviewer's method and rules, reviews one pull request's head, posts, changes nothing |
| *agent/start_product.md* | The start rulebook: asks the person the setup's values, runs the construction site setup, relays the host steps, then hands over to the orchestrator (starting a product) |
| *examples/login-product/* | The example product: approved diagrams with their pictures, wishes, glossary, configuration |
| *tests/unit/test_&lt;name&gt;.py*, *tests/journey/test_swe1_slice.py* | One test file per gate, adapter and tool; the journey of stages 1 and 2 — a pass, and a stuck requirement retried then escalated |
| *templates/github/quality_gates.yml* | The product's CI: the always-on gates and every finished stage enforced, the current stage reported, the gates not run listed in the summary, the framework from the product's pinned submodule, run again on every review, the host read with the run's own token (*QF_HOST_TOKEN* is *github.token*, read permissions only); no plugin needed |
| *contracts/diagram_wishes_contract.v1.schema.json* | Diagram stage: which wishes each diagram element realises |
| *skills/swe/draw_diagram_skill/SKILL.md* | Diagram stage: the rules a diagram follows, each naming its gate rule or checkpoint 1 |
| *tools/read_approvals_tool.py* | Which files an approval covers and whether the latest decision still counts — shared by gates and agent |
| *gates/swe/check_diagram_contract_gate.py* | Diagram stage: every diagram read faithfully, connected, no orphan node, invariants on existing elements, every sequence participant a node of the architecture diagram; its picture committed with or after it |
| *gates/swe/verify_diagram_to_wishes_link_gate.py* | Diagram stage: every behaviour wish realised; links name existing elements and wishes |
| *gates/swe/verify_diagram_approval_gate.py* | Diagram stage: once requirements exist, a current checkpoint-1 approval of the diagrams and their pictures, dated before them |
| *gates/swe/verify_requirements_approval_gate.py* | Requirements stage: the checkpoint-2 review page as the files render it now; once the stack or architecture exists, a current checkpoint-2 approval, covering the diagrams the requirements are derived from, dated before them |
| *contracts/component_…*, *interface_…*, *decision_contract.v1.schema.json* | Architecture stage: components, interfaces, decision records |
| *skills/swe/choose_stack_skill*, *write_design_skill*, *record_decisions_skill* | Architecture stage: the rules of the stack, the design and the decision records |
| *plugins/swe/derive_architecture_plugin/SKILL.md* | Architecture stage: the method — stack first, checkpoint 3, then the design |
| *tools/check_approval_order_tool.py* | Approved before derived, from git history — shared by the approval gates |
| *gates/swe/check_stack_decision_gate.py* | Architecture stage: the stack follows stack.v2, has its decision record, every area chosen or not needed with its reason, and the areas the framework gives as it gives them |
| *tools/write_stack_table_tool.py* | Architecture stage: the stack as the *Area · Tool · Version · Status* table the architect reads at checkpoint 3 |
| *gates/swe/verify_decision_records_gate.py* | Architecture stage: decision records well-formed, named after their ID, the choice among the options |
| *gates/swe/verify_stack_approval_gate.py* | Architecture stage, after checkpoint 3: the stack approved before the first architecture file |
| *gates/swe/check_design_contract_gate.py* | Architecture stage, after checkpoint 3: one component per node, one interface per edge, every software requirement met |
| *tests/seam/test_gate_scripts.py* | Every gate script run once as a real process on the example product: it imports, takes *--root* and prints one findings.v1 result |
| *tests/consistency/test_every_rule_is_tested.py* | Every rule ID a gate, a tool or the agent reports has a unit test that names it |
| *tests/unit/test_resolve_stage_routing.py* | The resolver's routing for every stage, with the gates, approvals and records stood in |
| *tests/journey/test_swe2_architecture.py* | The architecture stage on the example product, through checkpoint 3 |
| *contracts/unit_contract.v1.schema.json* | Detailed design stage: one unit, its inputs and outputs with range and unit of measure |
| *gates/swe/check_testability_gate.py* | Architecture stage, after checkpoint 3: a composition root per component, a real implementation and a test double per interface |
| *skills/swe/ensure_testability_skill* | Architecture stage: a composition root per component, a real implementation and a test double per interface |
| *skills/swe/write_detailed_design_skill* | Detailed design stage: units from the component's design diagram, calls inside the component, calls and interactions that agree |
| *plugins/swe/derive_detailed_design_plugin/SKILL.md* | Detailed design stage: the method — units, inputs and outputs, calls, then the diagrams from the diagram plugin |
| *skills/swe/enforce_test_first_skill* | Unit tests stage, again at unit construction: the verification plan, a stub and tests per unit in one test-only commit, the red run, no test changed later |
| *skills/swe/construct_units_skill* | Unit construction stage: unit markers both ways, the component folder, requirement markers |
| *skills/swe/run_verification_suites_skill* | Unit construction stage: the declared checks and suites with pinned tools, JUnit XML results, Cobertura XML coverage |
| *plugins/swe/derive_unit_tests_plugin/SKILL.md* | Unit tests stage: the method — without the code, the test list per unit, stubs, tests, the red run, one commit per component |
| *plugins/swe/derive_unit_code_plugin/SKILL.md* | Unit construction stage: the method — replace each stub in place until its tests pass, refactor, run the checks; never edit a test |
| *tools/read_commit_range_tool.py* | The pull request's commits (base..HEAD, decision 9) and the files each changes |
| *tools/read_unit_markers_tool.py* | Code and test files under *code_dir* (decision 14), their *@unit* and *@sdoc* markers, the detailed design's units |
| *tools/read_test_results_tool.py* | JUnit XML results, each tied to its test file (decision 11), with its time |
| *tools/read_coverage_tool.py* | Cobertura XML coverage, the report's root rates (decision 16) |
| *tools/run_stack_commands_tool.py* | The stack's checks and the plan's suites, each after its *version_command*, once per tree under *.qf/runs/* (decision 13); every test, with how long it ran; the coder's selection with *QF_RUN=selected* (decisions 30–32) |
| *tools/select_tests_tool.py* | The coder's loop: the tests traced to a change through the markers, each with its reason, or every test and why (decisions 30–32) |
| *gates/swe/check_verification_plan_gate.py* | Unit tests stage: one verification plan block, complete; every suite run by a test runner of the stack, and a command for every suite a requirement names |
| *gates/swe/verify_test_first_gate.py* | Unit tests stage, again at unit construction: a stub and a test per unit, test-only commits, the red run, no code before its test, no test changed with code |
| *gates/swe/verify_code_to_design_link_gate.py* | Unit construction stage: unit markers both ways, the component folder, requirement markers |
| *gates/swe/check_stack_commands_gate.py* | Unit construction stage: pinned tool versions, clean checks, unit results and coverage against the plan |
| *gates/swe/check_time_budget_gate.py* | Unit construction, integration and software verification stages: every suite and every unit test within its level's time budget, the plan's or the default (decision 33) |
| *gates/swe/verify_tests_to_requirements_link_gate.py* | Unit construction stage: every result tied to a test file, every test passing, every unit tested |
| *contracts/env_variable_contract.v1.schema.json* | One environment variable the code reads: description, required, example, valid values (principle #23) |
| *skills/swe/validate_env_config_skill* | Detailed design, unit tests and unit construction stages: variables declared with the design, read only as declared, each required one tested first |
| *gates/swe/check_env_config_gate.py* | Unit construction stage: every variable read is declared and every declared one read, every required one named by a passing test |
| *skills/swe/create_security_tests_skill* | Architecture, unit tests and unit construction stages: the catalog of five security test templates, named on the interfaces crossing a trust boundary, tested first on the boundary component (principle #16) |
| *gates/swe/verify_security_tests_gate.py* | Unit construction stage: every template an interface crossing a trust boundary names has a passing test of the component of the product behind it; every marker names a catalog template |
| *skills/swe/verify_integration_skill* | Integration verification stage: the plan's integration section, *@component* and *@flow* tests, interfaces crossed by tested flows, every step tested, tests never changed with code |
| *skills/swe/emit_log_events_skill* | Unit construction and integration verification stages: the observability requirement's events emitted with event, requirement and correlation_id, and named by a passing integration test |
| *plugins/swe/derive_integration_tests_plugin/SKILL.md* | Integration verification stage: the method — the plan's integration section, component tests, integration tests per flow, one test-only commit; the coder follows |
| *tools/read_integration_tool.py* | The architecture's components and interfaces, the approved flows, and one run of the integration suite |
| *gates/swe/verify_tests_to_components_link_gate.py* | Integration verification stage: a passing component test per component, every step of the order tested |
| *gates/swe/verify_tests_to_flows_link_gate.py* | Integration verification stage: a passing integration test per approved flow, every interface crossed, no failing result |
| *gates/swe/verify_log_events_gate.py* | Integration verification stage: every event of every observability requirement named by a passing integration test with its *@sdoc* |
| *contracts/measurements_contract.v1.schema.json* | The values a suite measured for non-functional requirements: requirement, value, unit (SWE.6 BP3) |
| *skills/swe/verify_software_skill* | Software verification stage: the plan's software section, a passing *@sdoc* test per requirement in the right suite, measured values against thresholds, tests never changed with code, the report |
| *skills/swe/configure_observability_skill* | Software verification stage: every observability requirement watched by an alert, dashboard or health-check definition naming it |
| *plugins/swe/derive_software_tests_plugin/SKILL.md* | Software verification stage: the method — the plan's software section, software-level and end-to-end tests, measurements, observability definitions, one test-only commit; the coder follows |
| *tools/read_software_tool.py* | What proves each requirement (seal, measurement, *e2e* or *software* test), thresholds, the measurements of a run |
| *tools/write_verification_report_tool.py* | The verification report of the current tree: unit, component, flow, integration-step and requirement results, with a digest of every suite run |
| *gates/swe/verify_software_tests_to_requirements_link_gate.py* | Software verification stage: a passing *@sdoc* test per requirement in its suite, no unknown marker, no failing software-level test |
| *gates/swe/verify_nfr_thresholds_gate.py* | Software verification stage: a measured value per non-functional requirement, in its unit, meeting its threshold |
| *gates/swe/check_observability_gate.py* | Software verification stage: every observability requirement named by an alert, dashboard or health-check definition |
| *gates/swe/check_verification_report_gate.py* | Software verification stage: the report exists for the current tree, written from its suite runs |
| *tests/journey/test_swe6_software_verification.py* | Stage 8 on the Python product: tests, measurements, definitions and the report to stage 9 |
| *skills/sup/review_code_skill* | Quality assurance stage: every delivery a pull request, a reviewer agent's approval of the head with the checklist, a person on the results (checkpoint 4) and on a question of what is wanted, faults left unfixed as non-conformance issues |
| *skills/sup/report_framework_feedback_skill* | Quality assurance stage: every framework weakness a complete entry, filed as an issue of the framework's repository once the person approved it, every framework bump accounted for (principle #47) |
| *plugins/sup/derive_review_plugin/SKILL.md* | Quality assurance stage: the reviewer agent's method — read, judge the checklist, post from its own account |
| *templates/FRAMEWORK_FEEDBACK.md* | The framework feedback log a product copies: the entry template, severities and classes, and how an entry is filed |
| *tools/read_host_tool.py* | The code host: pull requests and their reviews, the checks that passed on a commit, release tags; the delivery of the current branch; a recorded host for tests |
| *tools/classify_pull_request_tool.py* | Whether a person reviews a pull request, why and on what: the results it brings (checkpoint 4), the questions of what is wanted — the stories' gaps the reviewer agent approved, the weakened tests, the disputes, the reviewer agent's request, the product's settings — and the architecture; the designs to tell and the tests to describe (§ 5 stage 9, rule 14) |
| *tools/post_merge_status_tool.py* | The crossing sign: the commit status *qf/merge* on a pull request's head — wait, with what is missing, or ready to merge — posted by CI from the gates' result |
| *tools/post_review_tool.py* | The reviewer agent's review of the head it read (*--head*; an approval refused once the pull request has moved on), with the checklist in its fixed form: the items the pull request asks for, logging only with code, and the review record (*--record*, *review.v1*), its longest lists continued in *review_part.v1* comments when it is too long for one body |
| *tools/post_checkpoint_review_tool.py* | The checkpoint-4 review in plain words, posted by CI on a pull request a person must review, after the verification report: the results requirement by requirement, or the questions of what is wanted, each with a pair of boxes; rewritten only when the head or the items change (§ 5 stage 9, rule 14) |
| *tools/watch_reviews_tool.py* | The watcher the person starts once a working day with the reviewer agent's token: a fresh reviewer session for every new head that waits for it, each once, started with the commands of *~/.aspice_agent_secrets/.env*; a stopped review shown as a banner; a stop signal starts no new session and gives a running one five minutes more (§ 5 stage 9, rule 1) |
| *tools/run_orchestrator_session_tool.py* | The orchestrator's launcher: the person's own session from the product's *.env* line, labelled with the product, ended and started fresh after each merged pull request once the feature document is current (STATE_DOCUMENT_NOT_UPDATED); a stop signal ends the session as on a restart and starts none |
| *tools/start_session_tool.py* | The one launcher of the independent sessions: the command from its side's *.env* (its own, else the side's), the session's folder holding only what its role may read, and from the tester's copy only what the tester may write brought back (*Independent sessions*) |
| *agent/write_unit_tests_prompt.md*, *agent/write_unit_code_prompt.md* | The prompts of the tester's and the coder's sessions, one component at a time (stages 5 and 6) |
| *gates/sup/verify_framework_integrity_gate.py* | Always-on, from the quality assurance stage: the framework a pinned submodule, unchanged, at a released commit |
| *gates/sup/verify_required_checks_gate.py* | Always-on, from the quality assurance stage: the CI file runs the gates |
| *gates/sup/scan_security_gate.py* | Quality assurance stage: both scanners ran, no critical or high finding (principle #29) |
| *gates/sup/check_framework_feedback_gate.py* | Always-on, from the quality assurance stage: complete feedback entries, every open one filed, every framework bump named (principle #47) |
| *tools/file_framework_feedback_tool.py* | Files a feedback entry as an issue of the framework's repository with the person's GitHub login, after their approval of what *--show* prints, and keeps the product's part of the entry with the issue's link |
| *gates/sup/verify_delivery_reviewed_gate.py* | Always-on, from the quality assurance stage: a pull request, the reviewer agent's approval of its head with the checklist and review record, a person's where the classification asks, the person's answers |
| *gates/sup/verify_approver_bot_decisions_gate.py* | Always-on, from the quality assurance stage: where the approver_bot may stand in for a person — its own account, a valid decision record for the head, a mode the configuration allows that reaches the question, no red line the product's criticality keeps for the person; its misuse reported until a person approves the head |
| *tools/run_approver_bot_session_tool.py* | The approver_bot's launcher: the mode asked before the chat starts, among those *approver_bot_config.yaml* allows; its chat from *~/.aspice_agent_secrets/.env* with its own token, fresh after ten decisions, named in *.qf/approver_bot/session.yaml* while it runs; and what the chat calls — what waits (--next: the orchestrator's choices first), a decision posted with its record (--decide, a comment wherever it may not stand in), an answer to a choice (--decide --choice), one retry of a stopped review (--request-retry) |
| *tools/recall_approver_bot_memory_tool.py*, *tools/index_approver_bot_memory_tool.py*, *adapters/embed_approver_bot_memory_adapter.py* | The approver_bot's memory: the records a change traces to, whole, then the most similar passages of a local index (Ollama embeddings, plain SQLite) up to a budget; too many linked records hand the decision to the person |
| *agent/run_approver_bot_agent.md*, *skills/sup/decide_as_approver_bot_skill* | The approver_bot's runbook and rulebook: decide from the person's intent and records, never the author's words; the red lines stay the person's |
| *contracts/approver_bot_config_contract.v2.schema.json*, *contracts/approver_bot_decision_contract.v1.schema.json*, *contracts/approver_bot_answer_contract.v1.schema.json*, *contracts/approver_bot_intent_brief_contract.v1.schema.json*, *templates/approver_bot_config.yaml* | How far the approver_bot may decide, each decision's and each answer's record, and the person's intent brief |
| *tests/consistency/test_rulebook.py* | The rulebook is complete (SUP.1 BP2): every gate script belongs to a practice, every gate a practice names is built or planned |
| *tests/journey/test_sup1_quality_assurance.py* | Stage 9 on the Python product with a recorded host: the reviewer agent's approval moves the product to the end of the flow |
| *contracts/release_contract.v1.schema.json* | Configuration management stage: one release record — version, configuration items changed since the previous release, framework version (SUP.8 BP5–BP7) |
| *skills/sup/record_baseline_skill* | Configuration management stage: commit and branch conventions, the main branch's history kept, every configuration item under git, the two tracks apart, a release proposed as a pull request with a computed version, tagged |
| *tools/write_release_tool.py* | The next release's record: the version computed from the commits since the last release tag, the configuration items changed, the pinned framework release; the records not yet tagged |
| *templates/github/release.yml* | The product's release workflow: after the release pull request's merge, tag the merge commit and check the baseline |
| *templates/github/problem_report.yml* | The product's problem form, copied to *.github/ISSUE_TEMPLATE/problem_report.yml*: what, where, how to reproduce, expected and actual, labelled *problem* — anyone who finds a defect reports it without an agent |
| *gates/sup/check_commit_conventions_gate.py* | Always-on, from the configuration management stage: every commit a Conventional Commit naming a requirement or issue, the branch named by convention |
| *gates/sup/verify_history_kept_gate.py* | Always-on, from the configuration management stage: every push to the main branch keeps its previous history |
| *gates/sup/check_config_items_gate.py* | Configuration management stage: every configuration item exists and is tracked by git |
| *gates/sup/check_track_rule_gate.py* | Configuration management stage: an architecture pull request changes no feature-track work product and comes from an *arch/* branch |
| *gates/sup/verify_architecture_tests_gate.py* | Configuration management stage: an architecture pull request contains no code (principle #4) |
| *gates/sup/verify_baseline_gate.py* | Configuration management stage: every release record complete with its computed version; every release tag annotated, on main, holding its record and every item, never moved |
| *tests/journey/test_sup8_configuration_management.py* | Stage 10 on the Python product with a recorded host: a delivery by convention, a release proposed and tagged after its merge |
| *contracts/validation_contract.v1.schema.json* | Validation stage: one validation record — the environment, the deployed commit, every scenario's technique and result (VAL.1 BP3, BP4) |
| *skills/val/validate_release_skill* | Validation stage: every wish a scenario listed in the plan; a release validated on a staging deployment of exactly what is released, every automated scenario and affected wish with a result, none failed, accepted by the customer before its merge |
| *plugins/val/derive_validation_scenarios_plugin/SKILL.md* | Validation stage: the village crew's method — scenarios from the wishes, the diagrams and the outside interfaces only, and the plan's validation section |
| *tools/write_validation_record_tool.py* | The proposed release's validation record: the deployed commit and the automated results of the validation suite, keeping the results entered by hand; the scenarios and the wishes a release affects |
| *gates/val/verify_acceptance_to_wishes_link_gate.py* | Validation stage: every wish a scenario, every marker a real wish; at release, every affected wish a scenario with a result |
| *gates/val/verify_release_evidence_gate.py* | Validation stage: every release tag its validation record; the proposed release validated on exactly what is released, every automated scenario run, none failed, accepted by the customer |
| *tests/journey/test_val1_validation.py* | Stage 11 on the Python product with a recorded host: a release validated on staging waiting for the customer with CI red, accepted and tagged with its record |
| *contracts/problem_contract.v1.schema.json* | Problem resolution stage: one problem — the template, its analysis with its origin and its escape, its alert and its change request (SUP.9 BP1, BP2, BP4, BP5) |
| *contracts/nonconformance_contract.v1.schema.json* | Quality assurance at release: one fault left open — where it was found, what fixed it (SUP.1 BP6) |
| *contracts/retro_action_contract.v1.schema.json* | Quality assurance at release: one retrospective action — owner and due date (principle #41) |
| *skills/sup/resolve_problems_skill* | Problem resolution stage: a problem recorded, analysed before its fix, announced, authorized when critical, reproduced first, closed with its test and its reporter's word |
| *skills/sup/track_nonconformances_skill* | Quality assurance: every fault left open an issue closed only with its fix, escalated in time, counted per release; every lesson card followed up |
| *gates/sup/check_problem_record_gate.py* | Problem resolution stage: every problem a test names recorded and analysed before its fix; at release every problem, and the alert of a bad one |
| *gates/sup/check_urgent_fix_gate.py* | Problem resolution stage: a critical fix authorized by an urgent approver before it reaches the main branch |
| *gates/sup/verify_problem_closure_gate.py* | Problem resolution stage: every marker a problem; at release, fixed with a test on the main branch or a change request, and confirmed by the reporter |
| *gates/sup/report_problem_trends_gate.py* | Problem resolution stage: the release report counts the problems by severity and component |
| *gates/sup/check_nonconformances_gate.py* | Quality assurance at release: every closed fault note names the merged fix |
| *gates/sup/check_escalations_gate.py* | Quality assurance at release: every old open fault note escalated and assigned |
| *gates/sup/report_quality_trends_gate.py* | Quality assurance at release: the release report counts the fault notes |
| *gates/sup/check_retro_actions_gate.py* | Quality assurance at release: no lesson card past its due date |
| *tests/journey/test_sup9_problem_resolution.py* | Stage 12 on the Python product with a recorded host: an analysed crack reproduced first and fixed |
| *contracts/change_request_contract.v1.schema.json* | Change request stage: one change request — what, initiator, reason, status, then its analysis and its problem (SUP.10 BP1, BP2, BP4) |
| *skills/sup/manage_changes_skill* | Change request stage: a change recorded, analysed, signed before it is built, traced, and closed with its initiator's word |
| *gates/sup/check_change_record_gate.py* | Change request stage: every change its commits name recorded and analysed; at release every change, and its dependencies |
| *gates/sup/verify_change_approval_gate.py* | Change request stage: every change a commit builds signed by an approver before that commit |
| *gates/sup/verify_change_trace_gate.py* | Change request stage: every affected item exists; a change and its problem name each other |
| *gates/sup/verify_change_closure_gate.py* | Change request stage: at release, every closed change built on the main branch and confirmed by its initiator; the report lists the changes |
| *tests/journey/test_sup10_change_request.py* | Stage 13 on the Python product with a recorded host: a change signed before it was built |
| *gates/swe/check_detailed_design_contract_gate.py* | Detailed design stage: per component its units, design diagrams, calls and interactions, all consistent |
| *tests/journey/test_swe3_detailed_design.py* | The detailed design stage on the example product, from a passing architecture to stage 5 |
| *tests/journey/test_swe4_unit_verification.py* | Stages 5 and 6 on a small Python product (decision 3): tests first, then the units, to stage 7 |

### Contracts

Every work product a gate reads has a contract: one JSON Schema under
*contracts/*, *&lt;what&gt;_contract.v1.schema.json*, with valid and invalid
examples under *contracts/examples/&lt;what&gt;/*. *tests/schema/test_contracts.py*
checks that every valid example passes and every invalid one fails for the
reason its *expect.yaml* names. *contracts/README.md* lists every contract,
where it is stored and who reads it. The core ones:

| Contract | What it describes | Stored as | Key points |
|---|---|---|---|
| **requirement.v1** | One requirement (SWE.1 BP1–BP4) | A fenced *yaml requirement* block in a Markdown file, one file per feature | • **UID** untyped — *REQ-0047*; level and kind are fields.<br>• **Kind** — functional, constraint, interface, or a non-functional category: performance, security, usability, reliability, maintainability, portability, compatibility, observability.<br>• **Non-functional kinds** add *metric*, *threshold* (with an operator) and *measurement_method* (*instrument*, *window*, *sample*).<br>• **Observability** also adds *events* and *watched_by*.<br>• **Refines** — one parent UID, required for software level, forbidden for system level.<br>• **Derived from** — a diagram element, or for kind constraint only a wish *W-&lt;n&gt;*.<br>• **Environment** — "none" or a list of element + impact. |
| **diagram.v1** | The elements of one diagram | JSON produced by the framework's diagram adapter | Gates read the element list, never a diagram tool's format. **Element kinds:** node, edge, message, invariant. **Reference:** *&lt;diagram&gt;#&lt;id&gt;* (e.g. *login#INV-1*). **Types:** Archify's — architecture, sequence, workflow, dataflow, lifecycle. **IDs** come from the diagram source; invariants from the invariants file |
| **invariants.v1** | The behavioural invariants of one diagram | *&lt;diagram&gt;.invariants.yaml* next to the diagram, reviewed with it at checkpoint 1 | A rule across the flow (e.g. *no session opens before the credentials are verified*). Each entry: *id* (*INV-&lt;n&gt;*), *statement*, *constrains* (the element IDs it spans). The adapter merges them into the element list, so a forgotten invariant shows up as uncovered |
| **glossary_term.v1** | One glossary entry | A fenced *yaml glossary_term* block in the glossary | *term*, *definition* (one line), optional *examples* and *aliases* |
| **qf.v1** | The framework configuration | *quality_framework_config.yaml* | The paths of every work product, the slots, the reviewers and the people called in, the approvers |
| **review.v1** | What the reviewer agent hands to the person's review | A *```yaml review* block in the reviewer agent's approval | *person* (*none*, or a condition 1–5 with its reason), *findings* (each with its outcome: fixed, withdrawn, disputed), *summary*, *stories* (each changed design told: steps with their sources, gaps marked), *tests* (each software-level test described: prepares, does, checks, not) |
| **stack.v2** | The product's tech stack: one row per tool, in its area | A YAML work product of stage 3, approved at checkpoint 3 | See *The tech stack* |
| **findings.v1** | A gate's result | JSON on the gate's stdout | *gate*, *result* (pass / fail) and *findings*: each with *gate*, *rule* (UPPER_SNAKE_CASE), *file*, *line* (or null for the whole file) and *message*. Pass has no findings; fail has at least one |

**One record per schema.** A schema checks one record; rules across records (a
unique UID, a Refines target that exists, every element covered) are gate rules.

**YAML is read as JSON.** Timestamps are not converted to dates, so every value
is checked as the JSON value it would be.

**The framework owns the diagram adapters.** One adapter per diagram tool,
written and tested in the framework like a gate, so the element list the gates
read is guaranteed; a plugin never ships its own. The adapter reads **Archify's
JSON IR** (*tt-a1i/archify*): Archify writes a JSON spec per diagram
(architecture, sequence, workflow, dataflow, lifecycle) and renders HTML from
it, so the adapter is a field mapping, not a text parser. Components and
participants always carry an ID; connections and messages only optionally, so
*check_diagram_contract_gate* requires it. Archify has no invariant element,
hence the invariants file.

**What the adapter reports.** The adapter only translates: an element it
cannot translate faithfully is left out and reported, never invented, in the
findings shape, so *check_diagram_contract_gate* passes the problems on
unchanged. Rule IDs: MISSING_ID, MISSING_LABEL, MISSING_ENDPOINT, DUPLICATE_ID,
EMPTY_DIAGRAM, UNREADABLE_DIAGRAM, UNSUPPORTED_DIAGRAM_TYPE, INVALID_DIAGRAM_ID,
INVALID_INVARIANTS, INVARIANTS_FOR_OTHER_DIAGRAM.

**Measurements are numbers and suites.** A *threshold* contains a number
(operator, number, unit or counted noun, e.g. *&lt;= 200 ms*, *== 0 findings*),
and *measurement_method.instrument* names a verification suite (e.g. *bench*),
never prose or a tool.

### Method skills — the schema

**The framework writes its own methods.** No provider supplies a method for the
ASPICE stages, so the framework writes one method skill per stage, following
ODD and drawing on Gentle-AI 2.3.0's SDD skills and on OpenSpec.

**Terms.** At every stage the agent reads two kinds of instructions, and the gates
check the result:

| Term | Says | Example (SWE.1) |
|---|---|---|
| Work product | What was produced | *docs/requirements/login.md* |
| Contract | Which fields and values | *requirement_contract.v1* |
| Rules skill | What a correct work product looks like | *write_requirements_skill* |
| Method skill | How to work the content out | the requirements method |
| Gate | Whether it is correct | *check_requirements_contract_gate* |

The rules are fixed — owned by the framework, versioned, and tied to the gates by
a test. The method is swappable through the slot, so a team can bring its own.

**Best of three sources.**

| Source | Brings |
|---|---|
| Gentle-AI 2.3.0 (*sdd-explore*, *sdd-propose*, *sdd-spec*) | The question round, edge cases, deltas, size budgets |
| OpenSpec | Behaviour, not implementation; depth by risk (lite or full); deltas against a source of truth |
| The framework | Gates as evidence, the ASPICE stages, files on disk, the ODD frame |

Left out on purpose — except the independent sessions (*Independent
sessions*), which keep a judgement apart from the author's —: Gentle-AI's
sub-agent roles and its persistence (Engram,
OpenSpec folders), and OpenSpec's tool and its "no phase gates" principle — the
framework's gates are hard because ASPICE needs evidence that a stage is done
before the next depends on it.

**The standard.** Every method skill in the framework follows
this schema; *tests/consistency/test_plugins.py* enforces it, and
*plugins/README.md* is the skeleton to copy.

*Where and how it is named.* *plugins/&lt;group&gt;/&lt;name&gt;/SKILL.md*, the group being
the ASPICE process group (*swe*, *sup*, *val*); *&lt;name&gt;* is *action_what_plugin*
(e.g. *derive_requirements_plugin*), the same in the directory, the front matter
and the title.

*Front matter* — what any Agent Skills host reads: *name* (the plugin's name) and
*description* (one line: what it produces from what).

*Title and header.*

```
# plugin: derive_requirements_plugin

**Stage:** 2 · SWE.1 Software requirements
**Fills slot:** create_requirements_plugin
**Loaded with:** write_requirements_skill, define_glossary_terms_skill, specify_nfr_measurement_skill
```

- **Stage** — the stage number and process, as in *agent/stages.yaml*.
- **Fills slot** — the *quality_framework_config.yaml* slot of that stage.
- **Loaded with** — the stage's rules skills, exactly as *agent/stages.yaml* lists
  them.

*Seven sections, in this order, with these names:*

| Section | Must contain |
|---|---|
| Goal | From which inputs to which work product; behaviour, not implementation; one line on what is not this method's job (the form, the checks, the approval) |
| Explore | What to read before writing: the inputs, the existing work product, earlier findings |
| Ask | The question areas of this stage; never invent an answer. Up to stage 3: one round to the person in one message — 3–5 questions, each with the assumption used if it is skipped. From stage 4 on: no person is asked — the agent settles each question as a stated assumption in the work, which the reviewer agent judges; a question of what is wanted (no requirement answers it, and it changes what the user sees or gets) reaches the person only through the reviewer agent — a design's gap (⚠), or a change request |
| Depth | When the work is lite and when it is full, by risk |
| Steps | The work task by task, edge and error cases included; which gates are the evidence that a task is done |
| Changes | How an existing work product grows — add, modify, remove, rename — instead of being rewritten |
| Done | The stage's gates pass; the size budgets; the rule that completeness wins over a budget; the report and the next step |

*What the test checks.* The location and the name; the front matter; the title;
the header fields; Stage, Fills slot and Loaded with agree with
*agent/stages.yaml*; the seven sections exist in this order; Done states that
completeness wins over a budget. The test also checks itself on a valid and an
invalid sample, so the standard is enforced even before the first method exists.

**ODD across method and orchestrator.** Steps 2, 3, 6 and 7 of ODD are in every
method (Explore, Ask, Steps, Done). Steps 1, 4 and 5 — Authorize, Classify, Track
before write — are the same at every stage, so the orchestrator does them once:
read-only requests change nothing and work starts only on the stage that is due;
small work is done directly; substantial work gets a feature document on disk
before the first write, which is what a resumed session reads first.

**No provider-specific tools.** No Engram, OpenSpec, skill registry or provider
CLI: everything the framework needs lives in files in the product.

**Methods shipped with the framework are built in.** A slot
names one as *quality-framework/&lt;method&gt;* (e.g.
*quality-framework/derive_requirements_plugin*). The preconditions resolve it from
the framework's *plugins/* directory; nothing needs installing. An unknown name is UNKNOWN_FRAMEWORK_PLUGIN. External plugins are found on the
machine (*Slots and plugins*).

**The feature document is temporary.** For substantial work
the orchestrator writes *.qf/tasks/&lt;feature&gt;.md* in the product, ignored by git
like the attempts log: a working document for resuming, not a deliverable. The
evidence that counts — requirements, approvals, gate results — is committed
elsewhere.

### Rulebooks — the framework skills

A framework skill is a rulebook: a contract and its rules, not a procedure —
the plugin brings the method. It lives at *skills/&lt;group&gt;/&lt;name&gt;/SKILL.md*,
next to *gates/&lt;group&gt;/*.

**Template.** Front matter (*name*, *description* — what any Agent Skills host
reads), a header (*Stage*, *Loaded with*, *Contract*, *Gates*) and six sections:
*What it governs*, *Inputs*, *Contract*, *Rules*, *Not checkable*, *Example*.

**Every rule says what checks it.** Each row of the *Rules* table names either a
gate from the header with its rule ID, or a human checkpoint. The rule IDs are
what each gate emits in its findings. For example, the requirements stage:

| Gate | Rule IDs |
|---|---|
| check_requirements_contract_gate | NO_REQUIREMENTS, UNREADABLE_REQUIREMENT, SCHEMA_VIOLATION, DUPLICATE_UID, UNKNOWN_PARENT, PARENT_NOT_SYSTEM, UNREFINED_SYSTEM_REQUIREMENT, MISSING_HAPPY_CASE, MISSING_ERROR_CASE, MISSING_OBSERVABILITY |
| check_verification_plan_gate | UNKNOWN_INSTRUMENT |
| verify_requirements_to_diagram_link_gate | UNKNOWN_DIAGRAM, UNKNOWN_ELEMENT, UNKNOWN_WISH, UNCOVERED_ELEMENT, DIAGRAM_UNREADABLE |
| check_glossary_gate | MISSING_GLOSSARY, SCHEMA_VIOLATION, DUPLICATE_TERM, UNDEFINED_TERM, UNMARKED_TERM, ALIAS_USED, UNUSED_TERM |

**Framework test.** *tests/consistency/test_skills.py* checks the name, header
and sections, that the contract exists, that every rule names a declared gate
with a valid rule ID or a checkpoint, and that every example in a skill
validates against its contract — so a skill cannot drift from its schema.

### Starting a product

A product starts with the construction site setup, *tools/create_product_tool.py*.
Its rules, numbered as the code cites them (*decision N of starting a product*):

1. **The product is the root, the framework its submodule.** The person clones
   the framework at a release tag into the product folder, at *.framework*, and
   runs the setup from that clone —
   *python .framework/tools/create_product_tool.py --root .* — once, before
   stage 1; or opens the agent in the product folder and tells it to follow
   *.framework/agent/start_product.md*, which asks the values, runs the same
   command, relays the host steps, commits with the person's approval and
   hands over to the orchestrator. The setup makes the folder a git repository if it is none and
   adopts the clone in place as the submodule at *.framework*, with the
   clone's *origin* as its URL; a product that already declares that submodule
   keeps it. The framework exists once, inside the product: the setup refuses
   to run from a copy outside it, or from a clone without an *origin*.
2. **A person's values are required, never invented.** The reviewer agent's
   account, the urgent and change approvers and the code owners are
   required arguments; the agent asks the person and passes the answers. The
   tool writes no placeholder, so *quality_framework_config.yaml* is true from its first commit.
3. **The framework is pinned at a release.** The submodule's checkout must be
   at a release tag (*v&lt;major&gt;.&lt;minor&gt;.&lt;patch&gt;*); the setup stages
   that pin and *.gitmodules* — the pin *verify_framework_integrity_gate*
   requires.
4. **What it writes.** *quality_framework_config.yaml* (the layout of *examples/login-product*;
   Archify fills the diagram slot, the framework plugins the others; the people
   CI calls in, escalation after 30 days), the two CI workflows and the
   framework feedback log copied from *templates/*, a *CODEOWNERS* naming the
   code owners for the CI file, the framework pin (*.framework* and
   *.gitmodules*), *quality_framework_config.yaml* and the architecture folder — what
   *verify_delivery_reviewed_gate* guards — and
   the *.gitignore* lines for *.qf/*, *.agents/*, *.claude/* and *.archify/*
   (the diagram plugin's working folders), and *.env* (the commands that
   start the author's sessions and their LLMs' keys). No work
   product — wishes, diagrams and requirements are the stages' work — and no
   empty folder.
5. **Nothing is overwritten.** It refuses when *quality_framework_config.yaml* or any file it would
   write already exists, when the framework is not at a release tag, when a
   value would make *quality_framework_config.yaml* invalid, or when git would refuse the folder
   because another account owns it and git's *safe.directory* does not name it
   — and it checks all of these before it changes anything, the git repository
   included. For a folder of another account it names both accounts and the two
   ways on: run the setup as the owner, or let git trust the folder, a global
   git setting the person changes. A git step that still fails removes the
   repository the run created, so a refusal never leaves a change behind. A
   framework feedback log the product already has is kept with its entries, so
   a weakness met during the setup can be recorded before it is run again.
6. **The person finishes the setup.** The tool commits nothing and never
   changes the code host. It prints what the agent's preconditions still miss
   (e.g. Archify not installed) and the stage the product is at. Nothing needs
   configuring on the code host: CI reads it with its own token.

### How each stage works

The rules of every stage, numbered as the code cites them (*decision N of the
validation stage*). A rule states what is; where it was a real choice between
options, Appendix A records the options and why the others were not taken.

#### Diagram and requirements stages — stages 1 and 2

Stage 1 (SWE.2, the diagram drawn first) and stage 2 (SWE.1 Software
requirements).

1. **Observability per feature.** There are no components yet, so
   *check_requirements_contract_gate* requires at least one requirement of
   kind observability derived from an element of every sequence diagram (one
   feature). Components are checked once they exist, at stage 3.
2. **The refines tree has one level.** A software requirement refines only a
   system requirement, which has no parent; cycles and self-references cannot
   occur (PARENT_NOT_SYSTEM).
3. **Wishes have a contract.** *wish.v1*: one ```yaml wish block per wish (*id*
   W-&lt;n&gt;, *statement*, *source* — who asked, and *kind*: behaviour or
   constraint) in *quality_framework_config.yaml paths.wishes_file*.
4. **One gate command.** *python gates/&lt;group&gt;/&lt;gate&gt;.py --root
   &lt;product&gt;* prints *findings.v1* on stdout. Exit 0 pass, 1 fail — a
   missing or invalid *quality_framework_config.yaml* is a finding too, so the gate fails closed —,
   2 wrong usage.
5. **An unreadable diagram fails the link gate once.** One DIAGRAM_UNREADABLE
   finding per diagram the adapter cannot read, and its coverage is skipped;
   the adapter's detailed problems belong to *check_diagram_contract_gate*.
6. **One stage manifest.** *agent/stages.yaml* lists, per stage, the ASPICE
   process, the slot, the framework skills, the gates and the checkpoint; the
   agent's tools read it.
7. **Retries are logged.** Every attempt is written to *.qf/attempts/&lt;stage&gt;/*
   in the product (ignored by git), so the agent can resume and the escalation
   carries the findings of every attempt.
8. **A checkpoint's record is its merge.** The pull request from
   *checkpoint/&lt;n&gt;*, merged with GitHub's merge commit (*Merge pull
   request #&lt;number&gt; from &lt;owner&gt;/checkpoint/&lt;n&gt;*, its second
   parent the approved head); the latest merge of a checkpoint in the history
   counts.
9. **Acceptance criteria state their case.** Every acceptance criterion is
   *happy* (the intended behaviour), *edge* (a boundary or unusual input) or
   *error* (a failure and how it is handled). Every requirement has a happy
   case (MISSING_HAPPY_CASE); every requirement of criticality high has an
   edge or error case (MISSING_ERROR_CASE) — edge and error cases are a known
   blind spot of LLMs, so they are checked, and criticality stands in for the
   method's "full" depth because it is recorded and deterministic. That a
   label is honest, the architect confirms at checkpoint 2.
10. **Diagrams link to wishes in their own file.** *&lt;diagram&gt;.wishes.yaml*
    (*diagram_wishes.v1*) next to each diagram maps each element ID to the
    wishes it realises. It sits on the diagram side because whoever changes
    the diagram keeps the link correct, and checkpoint 1 approves it with the
    diagram and its invariants. Every behaviour wish is realised by some
    element (UNCOVERED_WISH); a constraint wish need not be.
11. **Domain terms are marked.** In a requirement's statement and acceptance
    criteria every domain term is written between underscores (*_lockout_*),
    so *check_glossary_gate* finds an undefined term deterministically
    (UNDEFINED_TERM), and a glossary term written without its marks
    (UNMARKED_TERM). Underscores, not asterisks: a YAML value starting with an
    asterisk is read as an alias.
12. **Constraints derive from wishes.** A constraint given by the customer
    (*must run on Java 21*) names its wish in *derived_from* as *W-&lt;n&gt;*; only
    kind *constraint* may, every other kind derives from a diagram element, so
    coverage stays intact (UNKNOWN_WISH when the wish does not exist).
13. **Behaviour enters through the diagram.** A behaviour wish becomes a
    requirement only through a diagram element or invariant; only constraints
    derive from a wish directly.
14. **One behaviour per requirement.** A rule of *write_requirements_skill*,
    confirmed at checkpoint 2.
15. **One question round.** A method asks its questions in one message, each
    with the assumption it will write from if the question is skipped.
16. **A new domain term may be unmarked.** No gate guesses whether a word is
    a domain term; the method's terms step and checkpoint 2 catch it.
17. **Two levels of diagram.** A stage 1 diagram is at one of two levels, set
    by its type. A **system-level** diagram (architecture, workflow, dataflow,
    lifecycle) is the picture people read at a glance: the parts and how they
    hand over to each other; the architecture diagram is always one of them
    (rule 18). A **software-level** diagram is a sequence
    diagram, one per feature: its steps in detail. Each level is a source of
    requirements of its own level (SWE.1 BP1), and a step is derived once, at
    the level that details it.
18. **Every feature reaches the software level.** Stage 1 has at least one
    architecture diagram — the system-level picture whose nodes become the
    components at stage 3; a workflow, dataflow or lifecycle diagram may stand
    beside it, not replace it — and at least one sequence diagram
    (NO_ARCHITECTURE_DIAGRAM, NO_SEQUENCE_DIAGRAM), and every behaviour wish is realised by an element
    of a sequence diagram (WISH_NOT_IN_SEQUENCE). So every
    feature has a source for its software-level requirements, its
    observability requirement (rule 1) and its flows (*@flow*), and every
    software-level requirement has system-level requirements to refine.
19. **The level is checked.** A requirement's level is the level of the
    diagram its *derived_from* names, checked by
    *verify_requirements_to_diagram_link_gate* (LEVEL_MISMATCH). Coverage counts per level: an
    element is covered only by a requirement of its diagram's level.
20. **The levels agree through the requirements.** No gate compares the two
    drawings step by step — only the names of their parts (rule 26); the
    refines tree joins them (every software-level requirement refines a
    system-level one, every system-level one is refined, rule 2). That the picture stays a picture — the parts and
    the main hand-overs, not every step again — the architect confirms at
    checkpoint 1.
21. **Every diagram keeps its picture.** Next to its three files, every
    diagram has a fourth: the page the diagram plugin renders from it (for
    Archify, *&lt;id&gt;.&lt;type&gt;.html*), committed in the same commit as
    the diagram's last change, or a later one. A gate reports a diagram
    without its page, and a page older in git than its diagram. So the
    pull request's reviewers, another clone and every later reader see the
    picture the architect approved. No hash and no receipt of the plugin
    are kept: git's order of commits is the check, and CI needs no plugin.
22. **Each checkpoint is reviewed on one page.** Before checkpoint 1 the
    agent renders the diagrams' review page with a framework tool
    (*agent/render_diagram_review_tool.py*), never by hand, and commits it
    next to them: per diagram its pictures, each linked and shown in
    place, then its rules (*&lt;id&gt;.invariants.yaml*) and the wishes
    each element realises, every wish with its statement — the pictures
    cannot show the rules or the links, yet the approval covers them.
    Before checkpoint 2
    the agent renders the requirements' review page with a framework tool,
    never by hand, and commits it next to them: each system-level
    requirement, shaded, followed by the software-level ones that refine
    it, indented; every field of every requirement under a readable
    header; glossary terms in italics, each acceptance case coloured by
    its case, a threshold in bold; then the glossary.
23. **What changed is marked.** Each page marks what is new, changed or
    removed since the previous approval of its checkpoint — the latest
    approval of other content than the page shows — reading the files as
    they were at the commit that added that approval: the row by its
    state, the removed and added words inside a changed row, a picture
    whose diagram changed. A summary counts the changes; the requirements'
    page also names the diagram files changed since that approval, and can
    hide what did not change. At the first approval nothing is marked.
24. **The review page is its source.** Each page is a function of the
    committed files and the baseline commit only: no clock, no machine, a
    fixed order. While it awaits approval, a gate renders it again from the
    committed files and compares byte for byte, so a page that is stale or
    edited by hand fails, and an approval of a page the files no longer
    render is not merged. Once approved, the approved head holds it,
    so a later framework version that renders differently withdraws no
    approval. That every field of every contract appears on the page is a
    test of the framework, not a gate of the product.
25. **The approval covers what the person saw, and what it rests on.** The
    approval of checkpoint 1 covers the pictures and the diagrams' review
    page with the diagrams; that of
    checkpoint 2 covers the review page with the requirements and the
    glossary, and the diagrams they are derived from — all as the approved
    head holds them. Changing any of them withdraws
    it: a changed diagram sends the product back to checkpoint 1, then to
    checkpoint 2, where the requirements are reviewed against it. Approving
    again restores it, at every checkpoint: a corrected input approved again
    needs only an approval of its current content. The order — the approval
    before the work derived from it — follows from the flow: the derived
    work starts on the main branch after the checkpoint's merge.
26. **A participant is a part of the architecture diagram.** Every
    participant of a sequence diagram is a node of an architecture diagram,
    under the same ID (*check_diagram_contract_gate*, UNKNOWN_PARTICIPANT).
    Every node becomes one component at stage 3, and every participant must
    be one; checked at stage 1, a part named twice is found before
    checkpoint 1, not after the components are written. Without an
    architecture diagram the finding is NO_ARCHITECTURE_DIAGRAM alone, not
    one per participant.
27. **Unclear criteria are settled before the build.** Once the other gates
    of stage 2 pass, a fresh session that sees only the requirements, the
    glossary and the approved diagrams — a temporary folder of them, each
    named in its prompt, started through *tools/start_session_tool.py*
    (*Independent sessions*), its answer a list of questions or the launcher
    fails — flags each acceptance criterion or
    glossary term whose readings would need different tests
    (*agent/clarify_criteria_prompt.md*): two or more readings, each with a
    short example, a reading that contradicts another requirement marked, a
    proposal only with its source — a diagram message, another requirement,
    a term, or *convention:* the behaviour every tool of the kind has
    without being told, proposed also when unsure, *none* only when the
    readings are equally likely — only what the author or a system next to
    the product would notice, an unclear term asked once, on the term, and
    one rule settling several criteria asked once, the others under
    *also*.
    *agent/record_answer_tool.py* records the questions in
    *&lt;requirements_dir&gt;/questions.yaml* (*question.v1*) with the
    SHA-256 of every criterion and term checked, so an unchanged one is
    never asked again, nor one unchanged since the latest approval of
    checkpoint 2; it numbers the questions in the page's order, top to
    bottom. The questions sit in their requirement's row of the review
    page. In the terminal the agent lists those with a proposal, which the
    person accepts with one Y or opens by number, then asks the others one
    at a time; the person answers only with a listed number, or Y where a
    proposal is offered; the last number is *neither: the requirement goes
    back to be rewritten*. Before anything is rewritten, the agent shows
    what the answers accept, per answer a short story in the person's
    words — the situation they are in, what the product will do, what that
    means for them, the requirement last as a reference, written by the
    check with the readings — the risky ones first, each with why: a requirement of high criticality
    or about security, a glossary term every requirement using it follows,
    a reading that contradicts another requirement, a proposal from common
    practice; the person keeps them with Y or answers any one again. The
    agent rewrites each criterion to the reading
    chosen and has it checked again for the wording the rewrite added only,
    once: a criterion settled at two texts since the latest approval is
    checked when rewritten again — and renders the page, which shows the question
    settled — *proposal accepted*, *changed* or *no proposal*. Until the
    approval, CRITERIA_NOT_CHECKED names a criterion or term not checked
    and QUESTION_UNANSWERED one answered *neither* whose criterion is
    unchanged, and — once work derived from the requirements exists — an
    open question: before that it waits for the person, not the agent. An
    approval is refused while any of them holds, and it covers the
    questions file with the page. Appendix A.2,
    *Unclear criteria settled at checkpoint 2*.

#### Architecture stage — stage 3

Stage 3 (SWE.2 Software architecture) produces the tech stack, approved at
checkpoint 3, and the component architecture derived from the approved
architecture diagram.

1. **Format.** Markdown with fenced YAML blocks, in *quality_framework_config.yaml
   paths.architecture_dir*: one ```yaml component block per component
   (*component.v1*: the node it comes from, role, responsibility, size,
   resource budget with value and unit, the requirements it meets, modes,
   concurrency, composition root, *runs_in: untrusted* when it runs where the
   product does not control it) and one ```yaml interface block per
   interface (*interface.v1*: the edge it comes from, from and to, external or
   internal, protocol, data, implementations, security templates).
2. **Decision records.** One Markdown file per decision in
   *paths.decisions_dir*, *NNNN-&lt;slug&gt;.md*, with one ```yaml decision block
   (*decision.v1*: *ADR-NNNN*, status, context, at least two options with pros
   and cons, the choice, consequences). The stack's *decision_record* points
   at one of them.
3. **Scope.** The static architecture, budgets, decision records, the tech
   stack and the dynamic aspects (modes, concurrency). The track rule — an
   architecture change in its own pull request — needs pull-request data and
   belongs to stage 10.
4. **Principle gates.** *check_testability_gate* runs at this stage after
   checkpoint 3 (item 9); *verify_architecture_tests_gate* (an architecture
   pull request changes no code) needs the pull request's branch and paths
   and runs at stage 10.
5. **The method.** *derive_architecture_plugin*: the stack first, stopped for
   checkpoint 3, then components, interfaces and decisions. A threat table for
   every interface crossing a trust boundary (each threat applicable with mitigation and test,
   or N/A with the reason); the product's existing patterns followed; a
   migration for every change.
6. **A checkpoint inside the stage.** The stack is approved before any
   component is designed, so *agent/stages.yaml* splits the stage's gates:
   *gates* (check_stack_decision_gate, verify_decision_records_gate) run
   always; *gates_after_checkpoint* (verify_stack_approval_gate,
   check_design_contract_gate, check_testability_gate) run only while the
   checkpoint-3 approval is current. The resolver walks the stage as: stack
   missing → *gates_failing*; stack written → *awaiting_checkpoint*; stack
   approved, no components → *gates_failing*; architecture complete → done.
   *run_gates_tool --stage* runs the gates the stage has reached.
7. **Links instead of copies.** The architecture links to the approved
   diagram through *derived_from*, which the gate checks, rather than
   embedding the diagram (the same holds for SWE.2 BP2 and SWE.3 BP1/BP2).
   *Size* is a field of *component.v1* (S, M, L, XL; required for a component,
   absent for an external). Every acceptance criterion is assigned at the
   requirement's grain: a component *meets* a software requirement and with
   it all its criteria (UNMET_REQUIREMENT).
8. **The dynamic aspects are gated.** Every participant of a sequence
   diagram is a node of an architecture diagram (UNKNOWN_PARTICIPANT) —
   compared diagram to diagram from stage 1 (stages 1 and 2, rule 26), so a
   missing component stays one finding (UNCOVERED_NODE). Every component states its *modes* (each with the modes
   it moves to; UNKNOWN_MODE otherwise) and its *concurrency*, or declares
   each *not_applicable* with the reason; an external states neither.
9. **Testability (principle #15).** An interface declares what fills its *to*
   end in *implementations*: the *real* one and a *double* (*kind* stub,
   fake, in-memory or mock, and a *name*); the interface is the port. Every
   component declares one *composition_root*, the one place its concrete
   implementations are wired; externals have none. Every interface needs
   both, external ones included. The fields are optional in the schema and
   required by *check_testability_gate* (MISSING_COMPOSITION_ROOT,
   MISSING_IMPLEMENTATIONS). *Components reach each other only through these
   interfaces* needs code and stays with the reviewer.
10. **The stack lists tools, by area.** *stack.v2* holds one row per tool the
    product takes from outside — its area, the tool, the exact version — and
    nothing about how the product is tested: the suite commands live in the
    verification plan, each in its level's section, written with that level's
    tests and agreed at the pull request (unit stages, item 5). Every stack
    holds the areas of *write_stack_table_tool*'s *AREAS*, each with its tools
    or one row *not needed* with the reason (MISSING_STACK_AREA,
    MISSING_REASON); a product may add its own areas. Language, test runner,
    lint, format and the two scanners always name a tool: the gates run them.
    The five areas the framework gives name what it uses — GitHub, GitHub
    Actions, GitHub Issues, and the plugins of the slots
    *create_requirements_plugin* and *create_diagram_plugin* — compared but for
    case, spaces and punctuation, and carry no version (GIVEN_AREA_MISMATCH).
    The architect reads the stack as the *Area · Tool · Version · Status* table
    *write_stack_table_tool* prints, Status *chosen* or *not needed*; the file
    stays the source and the approval covers it.

#### Detailed design stage — stage 4

Stage 4 (SWE.3 BP1–BP2) produces, per component, the detailed design of its
units.

1. **The design diagrams are agreed at the pull request.** No checkpoint
   approves a detailed design. The plugin draws the design diagrams of each
   component at stage 4, the gate checks them consistent with the units and
   the architecture, and they are agreed like all other work, at the pull
   request (SWE.3 BP5: the reviewer agent and the sampled person).
2. **Format.** One file per component, *&lt;component-id&gt;.md* in *quality_framework_config.yaml
   paths.detailed_design_dir*, one ```yaml unit block per unit (*unit.v1*: the
   design-diagram node it comes from as *&lt;component-id&gt;#&lt;node&gt;*, name,
   responsibility, inputs, outputs, and the units of the same component it
   calls).
3. **Range and unit.** Every input and output has a name, a type in the
   product's language, a range and a unit of measure. A range *{min, max}*
   marks a numeric value and needs a real unit (e.g. *count*, *ms*); a range
   *not applicable* needs the unit *not applicable*. The schema checks the
   pairing; *min ≤ max* is a gate rule (INVALID_RANGE).
4. **No requirement link on a unit.** Design ↔ requirements comes from unit →
   code → requirement (SWE.3 BP4); a unit names no requirement.
5. **Reviewed like every feature pull request.** A detailed design gets the
   reviewer agent, which reads it told as stories; a person only for a gap a
   story marks that no requirement answers — a question of what is wanted,
   never a review of the design.
6. **Design here, code later.** Stage 4 writes and checks the detailed design
   only. Test first (SWE.4 BP1) comes between the detailed design and the code
   (SWE.3 BP3), so the tests are stage 5 and the code stage 6. A stage is a
   step of the agent and a process is what ASPICE asks to achieve: ASPICE
   *"neither predefines, nor discourages, any order in which PRM processes or
   Base Practices are to be performed"* (PAM 4.0 § 3.3.4); the life cycle is
   the project's own (MAN.3 BP2), and what counts is that every base
   practice's evidence exists and is consistent.
7. **Its own gate.** *check_detailed_design_contract_gate* checks the detailed
   design; *check_design_contract_gate* stays with the architecture, so each
   stage's gates are its own and every finding names its level.
8. **Diagram files.** Per component, in *paths.detailed_design_dir*:
   *&lt;component-id&gt;.md* (the units), *&lt;component-id&gt;.architecture.json*
   (one node per unit) and *&lt;component-id&gt;.sequence.json* (the interactions
   in one diagram). Both diagrams take the component's ID, which *unit.v1*'s
   *derived_from* uses, and the existing adapter reads them.
9. **Archify draws them.** The plugin of the *create_diagram_plugin* slot
   draws the design diagrams; stage 4 loads it next to the method
   (*also_slots*). *draw_diagram_skill* is not loaded — its wishes file,
   invariants and checkpoint-1 approval belong to stage 1; the structural rules
   that apply are restated in *write_detailed_design_skill*.
10. **Unit IDs are unique in the product.** Code and tests name a unit as
    *@unit[&lt;id&gt;]*, so an ID names one unit anywhere (DUPLICATE_ID across all
    components).
11. **Interactions agree with the calls.** Every participant of a component's
    sequence diagram is one of its units (UNKNOWN_PARTICIPANT); every *calls*
    entry appears as a message between those units, and every message between
    units is a declared call (UNSHOWN_CALL, UNDECLARED_CALL). Consistency with
    the architecture's flows stays with the pull-request review.
12. **Testability is an architecture rule.** Principle #15 takes the
    architecture as evidence, so *ensure_testability_skill* and
    *check_testability_gate* belong to stage 3.
13. **A second plugin at a stage.** *agent/stages.yaml* names, in
    *also_slots*, the plugins a stage loads next to its slot's; stage 4 lists
    *create_diagram_plugin*, so the preconditions check Archify is installed
    before the work starts.
14. **What the method takes from Gentle-AI.** Only *read the existing code and
    patterns before designing* (*sdd-design* v2.0). Data flow is the sequence
    diagram, interfaces are the unit inputs and outputs, the testing strategy
    is SWE.4's plan, the threat matrix is stage 3, file changes are stage 5.
15. **A sequence diagram only when units call each other.** A component of
    one unit, or of units that call none, has no interaction to draw
    (MISSING_DESIGN_DIAGRAM otherwise).
16. **The structure diagram's edges are calls.** Every edge of
    *&lt;component-id&gt;.architecture.json* is a declared call and every call is an
    edge (UNDRAWN_CALL, UNDECLARED_EDGE).

#### Unit construction and verification stages — stages 5 and 6

Stage 5 (SWE.4 BP1: unit tests first) and stage 6 (SWE.3 BP3 unit
construction with SWE.4 BP2–BP5) are the first stages that write code and run
the product's own commands.

1. **Where code and tests live.** *qf.v1 code_dir* is the one directory the
   gates search for *@unit* markers; the unit suite's *test_files* in the
   verification plan (globs relative to *code_dir*, e.g. *\*\*/\*Test.java*;
   one starting with *code_dir* is reported, TEST_FILES_FROM_ROOT) tells a test
   from code. The folder layout is item 6.
2. **Test first, proven by an independent tester and a red run.** TDD's own
   proof that a test bites is the red step: the test fails while the code is
   missing. Two plugins work in turn, one component at a time, as two stages:
   - **The tester** (*create_unit_tests_plugin*, stage 5), in a session of
     its own per component, sees the requirements, the detailed design, the
     interfaces and the verification plan — never the code: its session runs
     in a copy of the committed head without a code file (*Independent
     sessions*). In **one test-only commit** per component it
     writes the unit section of the verification plan (first time only), one
     unit test per acceptance criterion and per range limit (min, max, just
     outside), each with *@unit[x]*, and **one stub per unit** of the detailed
     design (signature and a default return), with *@unit[x]*.
   - **The coder** (*create_unit_code_plugin*, stage 6) replaces each stub
     with the real unit until every test passes, then refactors. It never
     edits a test: a test it thinks wrong goes back to the tester as a
     finding.

   The gates. **On the test commit**, a red run: the commit is checked out,
   the unit suite runs, and every new test fails or errors, never passes, and
   the suite writes its results — a new test of a built unit may pass, it
   guards the code (item 18) (TEST_NOT_FAILING, RED_RUN_WITHOUT_RESULTS;
   item 15); every unit has a stub and a test (MISSING_STUB,
   MISSING_UNIT_TEST). **On the head**, no commit changes a test together with
   code (TEST_CHANGED_WITH_CODE), and a unit's test is committed no later
   than the first file with its *@unit* (CODE_BEFORE_TEST).

   **Units stay as designed.** The number of stubs is the number of units in
   the detailed design. The coder may split a unit into several files with the
   same *@unit[x]*; a new unit is a design change, back to stage 4
   (*verify_code_to_design_link_gate* rejects an undeclared *@unit*).
   **Not checkable:** that a test asserts the right thing — the reviewer agent
   on every pull request, and the person at checkpoint 4, with each
   software-level test described from the test alone next to its requirement.
3. **Product commands in the framework's CI.** The gates' tests use small
   Python fixture products run with pytest; the Java 21 example product is not
   run in CI. The gates only run commands the product declares, so proving
   them with pytest proves them for any stack.
4. **Result formats.** JUnit XML for test results, Cobertura XML for
   coverage; the verification plan states where each suite writes them.
5. **The verification plan.** A Markdown file with one fenced *yaml
   verification_plan* block (*verification_plan.v1*) at *qf.v1
   verification_plan_file*. The tester writes its unit section before the
   first test; it is agreed at the pull request. Each section holds the
   commands of its level's suites (decision 10 of the architecture stage):
   unit in *unit*, integration in *integration*, software, e2e, bench and
   security in *software*, validation in *validation*. Each names its *tool*,
   a test runner of the stack (UNKNOWN_TOOL); once a section exists, every
   suite of its level a requirement names has a command there
   (UNKNOWN_INSTRUMENT).
6. **One folder per component, as a flexible rule.** Every file with
   *@unit[x]* — code, stub or test — has the id of x's component as one
   segment of its path under *code_dir*, at any depth; a hyphen may be written
   as an underscore (*auth-service* → *auth_service*). The rest of the path
   belongs to the stack: *src/main/java/com/acme/auth_service/Login.java* and
   *src/auth_service/login.py* pass, *src/utils/Login.java* fails
   (UNIT_OUTSIDE_COMPONENT). The code tree mirrors the architecture, so
   path-based tools — code owners per component, dependency rules, test scope
   — work.
7. **Two stages.** The tester and the coder are stages 5 and 6 of
   *agent/stages.yaml*, each with its own slot, gates and retry counter, one
   per component. The tester writes every component's tests before the coder
   starts, one test-only commit per component, each with its own red run,
   made by the gates in the product: without the code, the tester's copy
   cannot build. Each works in a fresh session per component
   (*agent/write_unit_tests_prompt.md*, *agent/write_unit_code_prompt.md*),
   started through *tools/start_session_tool.py*.
   *verify_test_first_gate* finds the test commits in the history, so it
   keeps checking at stage 6 and when the pull request re-runs every gate.
8. **The rulebooks.** *enforce_test_first_skill* (stage 5, again at 6),
   *construct_units_skill* (stage 6: unit markers both ways, the component
   folder, requirement markers, stubs replaced in place) and
   *run_verification_suites_skill* (stage 6: the declared commands with their
   pinned tools, JUnit and Cobertura results, every test passing, every unit
   tested).
9. **The gates read the pull request's commits.** The history gates read only
   the commits not yet on the main branch, *base..head*; CI passes the
   pull request's base, on its own events and on its reviews' alike; without
   one it is the merge base with the main branch, local or the remote's.
   Older commits were
   proven when their pull request merged, so the cost stays bounded and a
   product that adopts the framework with code already written is not failed
   forever.
10. **A test-only commit is found from its files.** The first commit in the
    range that adds a test marked *@unit[x]* is x's test commit; it holds only
    tests, stubs and the verification plan (CODE_IN_TEST_COMMIT).
11. **A result is tied to its test file by its path.** A JUnit *testcase*
    belongs to the file its *file* attribute names; without one, its
    *classname* is read as a path (*com.acme.auth_service.CountFailuresTest* →
    *…/com/acme/auth_service/CountFailuresTest.java*), dropping trailing parts
    until a test file matches. A result that matches none is UNMAPPED_RESULT.
    This works as it is for Maven Surefire and pytest; other runners are
    configured to write a file attribute or a path-like classname.
12. **A tool's version is read from the tool.** Every tool the framework runs
    — a test runner, a check, a scanner — has a *version_command* in its
    *stack.v2* row; its output must contain the pinned version
    (TOOL_VERSION_MISMATCH). A suite runs with the version of the test runner
    its *tool* names.
13. **Each command runs once per tree.** A shared run tool runs each declared
    command once per tree and keeps its exit status, output, results and
    coverage under *.qf/runs/&lt;tree-hash&gt;/* (ignored by git); every gate reads
    from it. The tree is HEAD, the uncommitted changes and the files not yet
    committed, with their contents, so an edit to a new file runs everything
    again; ignored files stay out. In CI the product's workflow keeps that folder for the commit: a
    review submitted on a head already checked runs every gate again on the
    kept runs, not the suites; a new commit, and the main branch's own merge
    commit, run every suite afresh (FB-92). A new commit of a pull request
    still finds the red runs of its earlier commits, kept apart by commit:
    a commit never changes, so only its new test commits run (D125).
14. **Code files are named by the stack.** *stack.v2 code_files* (globs
    relative to *code_dir*); a file matching *code_files* and not the unit
    suite's *test_files* is code and needs a unit marker (MISSING_UNIT_MARKER),
    except two files that implement no unit: the file of a component's
    *composition_root*, where the architecture approved at checkpoint 3 puts
    it, and a file that holds no code — empty, or a Python package's
    *__init__.py* with a docstring alone.
15. **Red means fails or errors.** On the test-only commit a new test counts
    as red when its result is a failure or an error; only a pass is
    TEST_NOT_FAILING. A stub returns *0*, *false*, empty or *null*, so a test
    that errors on it is a normal red. A test file that cannot be collected —
    it imports a name the design adds to a built unit — errors as a whole, and
    its error belongs to it: red. A suite that writes no results is
    RED_RUN_WITHOUT_RESULTS.
16. **Coverage over the whole report.** The minimum of the verification plan
    applies to Cobertura's root *line-rate* or *branch-rate*, by the plan's
    metric (COVERAGE_BELOW_MINIMUM).
17. **Environment, logging and security** each have their own contract
    fields, rulebook and gate (items 19–29; logging at the integration stage).
18. **A test is judged at the last test-only commit that changed it.** A test
    fixed in a later test-only commit is judged as fixed; one loosened in a
    later test-only commit runs against the real code and passes, which is
    TEST_NOT_FAILING. The gate judges tests, not files: a test-only commit
    that adds or changes one test of a built unit's file judges that test
    alone, since the file's other tests pass on the code they already have.
    A test is found in its file by its name; its lines run to the next test,
    its annotations and the comments right above it included. In a Python
    file every test the file defines at the commit is a boundary there, so a
    test renamed later still owns the lines it was added with. It changed
    when the commit changed code among its lines: blank lines, comments and
    docstrings change nothing, and a test removed between two others changes
    neither. Code changed before the first test (imports, fixtures, helpers)
    judges no test by itself, but one of the file's tests must fail on that
    commit. A test whose name is not in its file is judged at the file's last
    test-only commit. A new test of a built unit may pass: when every unit its
    file names was built before the commit — by a commit of code without tests
    earlier in the pull request, or before it — it guards behaviour the code
    already has, as a reviewer's missing case does, and the code before the
    file's tests may change for it. A changed test of a built unit still
    fails, or it was loosened, unless it keeps every check of its first
    version, its literal values aside: a format fix the stack's check asks
    for, a value the design renames or an added case cannot fail on built
    code that is right. A new one in a commit that removes a test from its
    file still fails, since a renamed or replaced test is no new case. A
    check a retired behaviour made wrong goes only openly: the commit's
    message names the test and the reason in a *Drops-check: &lt;test&gt; —
    &lt;reason&gt;* line, and each such line is a weakened test a person
    reviews; without it, a new test keeping only a part of the checks of a
    test an earlier commit of the pull request removed is that test loosened
    (FB-96). Code before a built unit's tests (a fixture made faster, an
    import) may change openly in the same way: a *Changes-fixture:
    &lt;file&gt; — &lt;reason&gt;* line, a weakened test a person reviews
    (FB-9). Only those commits are checked out, each red run kept under its
    commit's SHA. A commit that mixes tests and code stays a finding until it
    is rewritten.
19. **The environment read patterns belong to the stack.** *stack.v2
    env_read_patterns*: regular expressions with one capture group for the
    variable's name, e.g. `System\.getenv\("([A-Z0-9_]+)"\)` or
    `os\.environ\[["']([A-Z0-9_]+)["']\]`, applied to the code files.
20. **The variables are declared as records.** *env_variable.v1*: one fenced
    *yaml env_variable* block per variable — name, description, required,
    example and valid values — in the Markdown file at *qf.v1
    env_variables_file*. A product may keep a *.env.example* for its tools; the
    framework does not read it.
21. **Each required variable has its own test, written first.** The tester
    writes, at stage 5, a test per required variable showing the software
    stops at start-up when it is missing or invalid, marked *@env[&lt;NAME&gt;]*
    (UNTESTED_VARIABLE).
22. **Declared and read, both ways.** A variable the code reads but no record
    declares is UNDECLARED_VARIABLE; a record no code reads is
    UNUSED_VARIABLE. A read whose name is computed at run time matches no
    pattern and is left to the reviewer.
23. **The variables are declared with the detailed design.** Stage 4 writes
    the records next to the units; its gate checks their form
    (UNREADABLE_BLOCK, SCHEMA_VIOLATION, DUPLICATE_VARIABLE). The tester tests
    what was designed; a variable the coder finds missing goes back to stage 4.
24. **A trust boundary is where outside input can arrive.** A component
    crosses a trust boundary when it is the product's end of an interface
    whose other end is external, or runs untrusted while it does not:
    *component.v1 runs_in: untrusted* marks a component of the product running
    where the product does not control it, like a frontend in the visitor's
    browser, since anyone can call what it calls. Another boundary inside the
    product (e.g. between tenants) is not found this way; the architect
    reviews it at checkpoint 1.
25. **The boundary's interface names its templates.** *interface.v1
    security_templates*: one or more templates of the catalog, each once, on
    an interface exactly when it crosses a trust boundary
    (MISSING_SECURITY_TEMPLATES, TEMPLATES_WITHOUT_BOUNDARY): a template no
    gate could require is never written. The architect picks them at stage 3
    from the interface's threats.
26. **A catalog of five templates.** *authentication*, *authorization*,
    *input-validation*, *stored-data* and *outbound-calls*;
    *create_security_tests_skill* says what the tests of each must show. A
    template is a checklist, not code, so the framework stays free of any
    language.
27. **Security tests are written first.** They are unit tests of the boundary
    component's units, written by the tester at stage 5 in the same test-only
    commits, red on the stubs, and run in the unit suite.
28. **Checked per component.** For each boundary component and each template
    the interfaces crossing into it name, a test file with an *@unit* marker of one of
    its units names the template as *@security[&lt;template&gt;]* and passes
    (MISSING_SECURITY_TEST); every marker names a catalog template
    (UNKNOWN_TEMPLATE).
29. **Where the security rules run.** *verify_security_tests_gate* runs at
    stage 6; *create_security_tests_skill* is loaded at stages 3, 5 and 6.
30. **The coder's loop runs what the change touches.** While working, the
    coder runs the tests traced to the change first. *select_tests_tool* reads
    the commits since the base branch and, for each changed file, its *@unit*
    and *@component* markers, and selects the unit tests carrying the same
    markers; stages 7 and 8 extend the selection to their levels. A changed
    file with no marker — a configuration, a shared helper, a build file —
    selects every test. Each selected test keeps its reason (the changed file
    and the marker that links them). *python .framework/tools/select_tests_tool.py --root .*
    lists it; a gate run with *QF_RUN=selected* runs it.
31. **The plan runs a given list.** A suite of the verification plan may
    declare *run_selected*, its command with *{tests}* in place of the selected
    tests, and *selected_form*, whether *{tests}* lists file paths or test
    names, for the coder's loop. Every suite runs in parallel by default
    (*run_verification_suites_skill*).
32. **CI runs every test on every change.** Every suite runs in full on every
    CI run, so every gate judges a full run of every change, and the release
    commit is judged like any other. On a selected run of the coder's loop
    every selected test must pass, a test that was not selected is not
    missing, and the gates judge completeness for what the run covers; the
    coverage minimum and every required environment variable having its test
    are judged on full runs only.
33. **Fast by design.** The unit, integration and software sections of
    *verification_plan.v1* may state a *time_budget*: *suite_seconds*, the
    longest the full suite may run on CI, wall clock, and for unit tests
    *test_seconds*, the longest one test may take. Without one, the defaults
    apply: the unit suite 120 s and each unit test 0.5 s, the integration
    suite 300 s, the software suite 600 s — sized for CI with about twice the
    headroom. *check_time_budget_gate* judges the suites' runs: a suite over
    its budget (SUITE_OVER_BUDGET), a unit test over its own
    (TEST_OVER_BUDGET), and a budget looser than the default without its
    *reason* (MISSING_BUDGET_REASON). The remedy is the design of the tests:
    each level tests only what a lower one cannot show — unit tests the logic
    and the rules, integration tests each interaction once, software-level
    tests each acceptance case once, from the outside. The verification
    report shows every suite's time and its slowest tests. Every CI run also
    prints one line per suite — its time, its budget, the median of the
    recent green runs on the main branch and the change against it, its three
    slowest tests (*tools/report_test_time_tool.py*) — and the agent tells the
    person that line after every main-branch run, so the tests cannot grow
    slow unnoticed. The risk analysis is Appendix A.5, *Fast by design*.

#### Integration verification stage — stage 7

Stage 7 (SWE.5 Software component verification and integration verification)
tests the components alone and joined, and verifies the log events (principle
#22). BP7, the summary, comes from the verification report of stage 8.

1. **Two crews in turn.** The assembler (*create_integration_tests_plugin*)
   writes the component and integration tests in test-only commits; then the
   coder (*create_unit_code_plugin*, *also_slots*) changes the code until they
   pass and never touches a test (TEST_CHANGED_WITH_CODE). There is no red run:
   the code exists, and the proof that tests bite was made at unit level.
2. **Their own folder.** *qf.v1 integration_tests_dir* and the integration
   suite's *test_files* in the plan (globs relative to it). The unit gates search only
   *code_dir*, so they never treat an integration test as a unit test.
3. **One suite.** Component and integration tests both run in the plan's
   *integration* suite and are told apart by their markers.
4. **Markers.** A component test names its component as *@component[&lt;id&gt;]*,
   an integration test its flow as *@flow[&lt;sequence-diagram-id&gt;]*.
5. **Interfaces are tested through the flows.** An interface between two
   components of role component counts as tested when a passing *@flow* test's
   sequence diagram has a message between its two ends, in either direction
   (UNTESTED_INTERFACE).
6. **The flows are the approved sequence diagrams.** Every sequence diagram
   under *diagrams_dir* (sealed at checkpoint 1) needs a passing *@flow* test
   (MISSING_FLOW_TEST). The detailed-design sequences stay inside one
   component and are covered by unit tests.
7. **The plan's integration section.** *verification_plan.v1 integration*:
   techniques, pass/fail criteria, entry and exit criteria, infrastructure,
   regression, and the *order*: steps, each with its *components*,
   *preconditions* and *selection* — the flows and components whose tests run
   after it. *check_verification_plan_gate* requires it once integration
   tests exist (MISSING_INTEGRATION_SECTION), and checks the order names
   existing components, every component of role component in some step
   (UNKNOWN_COMPONENT, UNSCHEDULED_COMPONENT).
8. **Step by step, in one run.** The integration suite runs once; every step
   of the order needs at least one passing test among its selection
   (UNTESTED_STEP).
9. **Log events are referenced by a passing test.** For every requirement of
   kind observability, a passing integration test carries its
   *@sdoc[&lt;REQ-UID&gt;]* and names every event of its *events* literally
   (UNTESTED_EVENT).
10. **Every event carries three fields.** The event name, the requirement UID
    and a correlation ID (*emit_log_events_skill*); the reviewer checks them.
11. **The logging rulebook at stages 6 and 7.** The coder emits the events at
    stage 6; the assembler asserts them and the coder fixes them at stage 7.
12. **The integration gates judge the integration results.** Each counts only
    passing tests; *verify_tests_to_flows_link_gate* reports every failing or
    erroring integration result (FAILED_INTEGRATION_TEST) and a run without
    results (MISSING_RESULTS). *verify_tests_to_requirements_link_gate* stays on
    the unit suite.
13. **Names.** *integration_tests_dir*, the integration suite's *test_files*, the plan's
    *integration.order*; *@component*, *@flow*; MISSING_COMPONENT_TEST,
    UNKNOWN_COMPONENT, MISSING_FLOW_TEST, UNKNOWN_FLOW, UNTESTED_INTERFACE,
    UNTESTED_EVENT, FAILED_INTEGRATION_TEST, UNTESTED_STEP; the rulebook
    *verify_integration_skill*; the slot *create_integration_tests_plugin*,
    with *create_unit_code_plugin* in turn.
14. **Regression at this level.** The coder's selection (rules 30–33) adds
    the component tests of each changed component and of the
    components joined to it by an interface, and the *@flow* tests of the
    approved sequence diagrams those components take part in.

#### Software verification stage — stage 8

Stage 8 (SWE.6 Software verification) tests the integrated software against
every requirement of both levels, checks every measured value against its
threshold, writes the verification report, and checks the observability
definitions (principles #37–#39).

1. **Two crews in turn.** The bridge tester (*create_software_tests_plugin*)
   writes the software section of the plan, the software-level tests and the
   observability definitions in test-only commits; then the coder changes the
   code until they pass and never touches a test (TEST_CHANGED_WITH_CODE). No
   red run: the code exists.
2. **Their own folder.** *qf.v1 software_tests_dir* and the software-level
   suites' *test_files* in the plan (globs relative to it). The unit and integration gates
   never read them.
3. **What proves a requirement.** A constraint needs no software test: the
   materials seal (checkpoint 3) and the stack gates prove it. A requirement
   with a *measurement_method* is proved by its measured value meeting its
   threshold (item 6). Every other requirement needs a passing software test
   naming it with *@sdoc[&lt;REQ-UID&gt;]* (UNVERIFIED_REQUIREMENT); a marker naming
   no requirement is UNKNOWN_REQUIREMENT; a failing result is FAILED_TEST.
4. **Which suite runs them.** A system-level requirement's test passes in the
   plan's *e2e* suite, a software-level one in the *software* suite; a
   missing suite or one without results is MISSING_RESULTS.
5. **Its own gate.** *verify_software_tests_to_requirements_link_gate* judges
   the software level; *verify_tests_to_requirements_link_gate* stays on the
   unit suite, which runs at stage 6 before any software test exists.
6. **Measured values in a measurements file.** A suite that measures writes
   JSON files (*measurements.v1*: per entry the requirement, the value and its
   unit) to the path its plan entry names as *measurements*. The measuring
   test is written at the stage of the suite the instrument names: a *unit*
   one with the unit tests (stage 5, red on the stub), an *integration* one
   with the integration tests (stage 7), every other one here.
   *verify_nfr_thresholds_gate* requires a measurement from the instrument's
   suite in the threshold's unit for every requirement with a
   *measurement_method* (MISSING_MEASUREMENT), meeting the threshold
   (THRESHOLD_NOT_MET).
7. **The plan's software section.** *verification_plan.v1 software*:
   techniques, pass/fail, entry and exit criteria, infrastructure (the
   environment), selection, regression and the *order* of suites; required
   once software tests exist (MISSING_SOFTWARE_SECTION).
8. **One report, written by a tool.** *write_verification_report_tool* runs
   every verification suite (each once per tree) and writes *report.md* and
   *report.json* under *.qf/runs/&lt;tree-hash&gt;/*: per unit-test file, per
   component, flow and integration step, per requirement its tests and their
   latest result, and for measured ones the value next to its threshold; while
   a release is proposed, also the validation, problem, quality and change
   sections. *check_verification_report_gate* requires the report for the
   current tree (MISSING_REPORT), written from the suite runs kept for it
   (STALE_REPORT).
9. **Observability definitions.** *qf.v1 observability_dir*: every alert,
   dashboard or health-check definition there names the observability
   requirement it serves with *@sdoc[&lt;REQ-UID&gt;]*. *check_observability_gate*
   requires one per observability requirement (UNOBSERVED_REQUIREMENT) and no
   marker naming an unknown requirement (UNKNOWN_REQUIREMENT).
10. **Names.** The method *derive_software_tests_plugin*; the rulebooks
    *verify_software_skill* and *configure_observability_skill* (with
    *specify_nfr_measurement_skill*, loaded again); the gate
    *verify_software_tests_to_requirements_link_gate*; UNVERIFIED_REQUIREMENT,
    UNKNOWN_REQUIREMENT, MISSING_MEASUREMENT, THRESHOLD_NOT_MET,
    MISSING_SOFTWARE_SECTION, MISSING_REPORT, STALE_REPORT,
    UNOBSERVED_REQUIREMENT.
11. **Regression at this level.** The coder's selection (rules 30–33) adds
    the software-level tests whose *@sdoc* names a requirement the
    changed components meet or the changed code names.
12. **A person approves the results — checkpoint 4.** The stage closes with
    seal 4, on the code host: on the pull request that brings the
    software-level tests, CI posts the results from the verification report
    in plain words, and a person answers each requirement of criticality high
    or of kind security it proves, and each one that did not pass,
    *achieved* or *not achieved*, then approves (§ 5 stage 9, rule 14). The
    person judges what was wanted and whether it was achieved, never the
    build in between.

#### Quality assurance stage — stage 9

Stage 9 (SUP.1 Quality assurance) is the delivery desk: the work arrives in
pull requests (rule 15), CI re-runs every gate, a reviewer agent reviews each,
and a person approves the results and answers the questions of what is wanted
(rule 14).

1. **The reviewer agent reviews every pull request, in a session of its
   own.** From the first pull request on, at every stage, the agent opens the
   pull request and the person's watcher starts the reviewer's own session on
   their machine (*agent/run_reviewer_agent.md*). The watcher,
   *watch_reviews_tool*, runs in a terminal of the person's own, started once
   a working day with the reviewer agent's token given to it alone, in the
   same command line — the terminal never holds the token, and it is gone
   when the watcher stops: for every head of the
   product's open pull requests whose crossing sign waits for the reviewer
   agent and that it has not reviewed, it starts one fresh session, one at a
   time, each head once. A head after one the reviewer agent reviewed is a
   later round: the prompt names that head and the files changed since, and
   the reviewer reads those, what they touch and the fixes of the open
   findings, the rest keeping its last judgement — the whole pull request
   again only when the change is wide; the first round says every finding
   at once. When since an approved head only the framework pin or the
   feedback log changed, and the pull request changes neither, nothing the
   review read changed: the watcher posts the approval again on the new
   head, as the reviewer agent, with one line saying so. The reviewer may read, use the host and the
   framework's own commands, and write its record's folder; no edit of the
   work, no commit, no push. Every change of a pull request's state is one line naming
   who acts next — waits for CI, gates red (the author fixes them), waits for
   your review, ready to merge — and a head without a crossing sign after 10
   minutes is a warning, since CI may not run. A line every 5 minutes says a
   review is still running;
   a session longer than 20 minutes is stopped, a limit for a stuck one. A
   session that ends without a review is shown as a
   banner — *REVIEW STOPPED*, why, what to do, the log under *.qf/reviews/* —
   red where the terminal shows colour, with a desktop notification where the
   system has one; the head is reviewed again only when the person types *R*,
   except after the agent's usage limit, in the review or in a describe
   session: the watcher then tries it again every 10 minutes, one line each
   time, until the limit resets.
   **No LLM is the default** (*Independent sessions*): the watcher starts every session with
   the command the person names in *~/.aspice_agent_secrets/.env*, out of
   the author's reach. A reviewer never changes the work, and that command
   gives it the reviewer's rights only (*Independent sessions*, rule 7). The session runs in a copy of the
   head of its own, a git worktree the watcher makes under *.qf/reviews/*,
   never in the author's folder, where the author and the framework go on
   working. Whatever the agent, the watcher compares that copy's commit and
   changed files (*.qf/* left out) before and after each session: on any
   change it shows the banner *REVIEWER CHANGED THE WORK* — verify the LLM
   settings, see the change in the copy, which is kept — withdraws an
   approval that session posted, with a later review requesting changes on
   that head, and pauses every review until the person types *R*. After a review the session's records
   go to the product's *.qf/reviews/* and the copy is removed. When the
   framework it runs from moves to a newer version — the agent moved the pin
   — the watcher starts again from it on its own, between two reviews, with
   the same command line and environment: the token stays, and no person is
   needed for a bump. Never to an older version, and never while paused.
   Without the watcher, the person starts the session by hand, with the token
   in *QF_HOST_TOKEN* and *GH_TOKEN* as the watcher gives it. The session is
   the only one that holds the
   reviewer agent's token, a token for the product's repository that can
   review and read CI (pull requests, contents, commit statuses, actions),
   and not push. Like an SSH key, the token lives in the person's home
   folder, one file per repository owner:
   *~/.aspice_agent_secrets/reviewer_bot_github_token/<owner>* (on Windows
   *%USERPROFILE%\.aspice_agent_secrets\reviewer_bot_github_token\<owner>*),
   in the one folder for every secret of the ASPICE Agent, readable only
   by the person, outside every product folder, so it is never committed.
   The person loads it into the reviewer's session with one line; no
   framework tool reads it, so the author's session cannot post as the
   reviewer without asking the person to read a file outside its folder. A
   program of the same user can still read it, as with an SSH key; that risk
   is accepted (Appendix A.8). The reviewer works from the slot
   *review_pull_request_plugin* with the rulebook *review_code_skill*, and
   posts from its own account with *post_review_tool*, which writes the
   checklist in a fixed form: correctness, style, traceability, and logging
   when the pull request changes a file under *paths.code_dir*. It posts on
   the head the reviewer read (*--head*, named by the watcher) and refuses an
   approval once the pull request has moved on (FB-11); a record too long for
   one review body continues in *review_part.v1* comments posted just before
   it, which every reader joins again (FB-16). The gate
   proves the review came from a declared reviewer account that is not the
   author, with the items the pull request asks for checked; the person's
   review carries the independence (rule 14). The risk analysis is Appendix
   A.8.
2. **A person's review keeps the pull request red.** CI also runs when a
   review is submitted or dismissed. On a pull request a person must review
   (rule 14) *verify_delivery_reviewed_gate* fails until a person approves
   the current head (MISSING_PERSON_APPROVAL) with every item of the review
   answered yes; the agent sees this as waiting for seal 4. A
   merge without it is caught on the main branch (rule 7) and blocks the
   release.
3. **Non-conformances are the faults left unfixed.** A reviewer's finding
   fixed in the same pull request lives in the review. A finding deferred, or
   found after merge, is an issue labelled *non-conformance* (SUP.1 BP6).
4. **GitHub, behind one host tool.** *read_host_tool* reads pull requests,
   reviews, the checks of a commit, framework tags and issues through the
   GitHub API, with the token in *QF_HOST_TOKEN* — in CI the token every run
   has (*github.token*, with read permissions, *statuses: write* for the
   crossing sign of rule 13 and *pull-requests: write* for the review comment
   of rule 14); on a person's machine e.g.
   *export QF_HOST_TOKEN=$(gh auth token)*. Tests use a recorded host
   (*QF_HOST_FILE*); a host that cannot be read fails the gate closed
   (HOST_UNREADABLE), with a result, never a traceback. GitHub answers a
   repository the token cannot see as missing, so a pull request is reported
   missing only from a repository the token reads; otherwise the result says
   the token cannot read the repository.
5. **The framework is a pinned submodule.** *qf.v1 framework_dir* (e.g.
   *.framework*); the product's CI checks out the submodule.
   *verify_framework_integrity_gate* requires the submodule
   (FRAMEWORK_NOT_PINNED), its working tree unchanged and at the recorded
   commit (FRAMEWORK_MODIFIED), and that commit tagged as a framework release
   (FRAMEWORK_NOT_RELEASED).
6. **No host setting is read; what happened is checked.** *qf.v1 ci_file*.
   *verify_required_checks_gate* requires the CI job that runs the gates
   (MISSING_GATES_JOB), keeping every step of the framework's template that
   runs a framework command — unchanged, in the template's order, never
   allowed to fail silently — with the template's triggers and permissions
   (CI_FILE_NOT_TEMPLATE): no person reviews the CI file, so the gate does;
   the product adds its own steps, such as its toolchain. Branch protection, required checks and code owners are
   not read: on a free plan the host offers none for a private repository, and
   reading them needs an administrator's token. Instead every push to the main
   branch is checked after the fact (rule 7), and a finding blocks the release
   until a person accepts the change after the fact (rule 12) — the risk
   analysis is Appendix A.8.
7. **Who reviewed.** *qf.v1 review*: *agents* (the reviewer accounts) and
   *people* (the accounts CI calls in, rule 14). An approver that is
   neither a declared agent, a bot nor the author counts as a person; GitHub
   forbids approving one's own pull request, so the reviewer agent has its
   own account. *verify_delivery_reviewed_gate* requires a pull request
   (NO_PULL_REQUEST), an approval of the current head by a declared agent
   (MISSING_AGENT_REVIEW), its finding naming the reviewer's session, with
   the items the pull request asks for checked and its review record
   (INCOMPLETE_CHECKLIST), and on every pull request rule 14 calls a person
   to — the results, a question of what is wanted, a change of *quality_framework_config.yaml* or
   *.gitmodules*, the architecture — a person's approval of the current head
   (MISSING_PERSON_APPROVAL). On every push to the main branch, every commit it
   adds came from a merged pull request (MERGED_WITHOUT_PULL_REQUEST) whose
   final head had those approvals and passed the gates check
   (GATES_NOT_PASSED); while a release is proposed, the same holds for every
   commit since the last release. The commit that started the product is
   exempt. Seal 4 is that review on the host, not a file: a file the agent can
   write cannot prove a person approved.
8. **Security scans every pull request.** The *stack.v2* rows of the areas
   *secrets_scanner* and *dependencies_scanner*, each with its command, a
   pinned version, SARIF results and the exit codes of a finished scan
   (*completed_exit_codes*). *scan_security_gate* requires both scans
   finished — an exit among those codes and a SARIF 2.1.0 log with at least
   one run, each naming its tool and listing its results; an exit other than 0
   says the scan found something, so it comes with a result — or the scan did
   not run (SCAN_NOT_RUN), and no
   critical or high finding (SECURITY_FINDING): a result whose rule's
   *security-severity* is 7.0 or more, or any result without one — a found
   secret has no score and always blocks.
9. **Framework feedback.** *qf.v1 framework_feedback_file*.
   *check_framework_feedback_gate* requires every entry complete
   (INCOMPLETE_FEEDBACK_ENTRY): every field of the template, or once filed
   the product's part — Date, Framework version, Status, Issue, Impact on
   this product, Workaround applied — its Issue an issue of the framework's
   repository (the GitHub URL *.gitmodules* records for *framework_dir*). An
   entry still open or reported has its issue (UNFILED_FEEDBACK_ENTRY):
   *tools/file_framework_feedback_tool.py* files it, titled with the
   product's repository name, the full report its body, and shortens the
   entry; the developer agent runs it only after the person approved in the
   session what *--show* prints and its publishing, with the person's own
   GitHub login. The framework answers in the issue and closes it with the
   release that fixes it; the team sets the Status. And a submodule bump in the pull request
   accounted for in the team's own words: an entry whose *Framework version*
   names the new version, or a line *No findings for* it. The framework's
   answers quoted in the log, a version named in any other field or prose,
   and a longer version containing it do not count
   (UNACCOUNTED_FRAMEWORK_BUMP).
10. **What waits for the release.** *check_nonconformances_gate*,
    *check_escalations_gate*, *report_quality_trends_gate* and
    *check_retro_actions_gate* read the issue tracker at release, so they run
    at stage 11. A framework test keeps the rulebook complete: every gate
    script belongs to a practice, and every gate a practice names is a script
    or a planned gate of a stage.
11. **Names.** The slot *review_pull_request_plugin* and its method
    *derive_review_plugin*; the rulebooks *review_code_skill*,
    *report_framework_feedback_skill* and *track_nonconformances_skill*; the
    tools *read_host_tool*, *post_review_tool*, *classify_pull_request_tool*,
    *post_checkpoint_review_tool* and *watch_reviews_tool*, with its logs
    *.qf/reviews/&lt;n&gt;-&lt;sha&gt;.log*; the contract *review.v1* and its
    *```yaml review* block with its *summary*, *stories*, *expected* and
    *covers*; the prompts *agent/describe_tests_prompt.md*,
    *agent/describe_design_prompt.md* and *agent/expect_cases_prompt.md*,
    with the watcher's files *.qf/reviews/&lt;n&gt;-&lt;sha&gt;.tests.yaml*,
    *.stories.yaml* and *.expected.yaml*; the record's *expected*; the
    *qf.v1* fields *framework_dir*, *ci_file*, *framework_feedback_file*,
    *review.agents*, *review.people*; the *stack.v2* areas *secrets_scanner* and
    *dependencies_scanner*; the token
    *QF_HOST_TOKEN*; the rule IDs above.
12. **A delivery accepted after the merge.** A change that reached the main
    branch without the delivery desk — a commit from no pull request
    (MERGED_WITHOUT_PULL_REQUEST), a pull request merged before its reviews
    (MISSING_AGENT_REVIEW, MISSING_PERSON_APPROVAL) or without a gates check
    that passed before the merge (GATES_NOT_PASSED) — blocks the release
    until it is accepted: an issue labelled *non-conformance* names it
    (*nonconformance.v1 found_in*, or *commit* for a direct push), with its
    cause, and a person in *quality_framework_config.yaml urgent_approvers*, not its author,
    comments */accept-delivery* on it. *fixed_by* names what fixed it: the
    revert, or the pull request that fixed a wrong gate; a change that was
    right has nothing fixed, so its acceptance alone closes the issue
    (check_nonconformances_gate). A re-run of the
    gates after the merge does not count: the head is on the main branch by
    then, so the history gates read nothing. A revert alone leaves the
    commit in the history, so it is accepted the same way. Before the merge
    nothing changes: a red pull request is fixed and pushed again. The risk
    analysis is Appendix A.8.
13. **The merge signal.** The author agent merges, never the person; it
    reads, on the pull request, whether to wait or to merge: on every pull request CI posts the commit
    status *qf/merge* on its head with *post_merge_status_tool* — pending
    *Wait: gates running* when the gates start, then failure *Wait: <what
    is missing>* (the reviewer agent's approval, or, for a head it sent
    back, *changes requested by the reviewer agent: fix the findings and
    push*; a person's review when rule
    14 asks for one, naming *quality_framework_config.yaml review.people*, why in a few words and
    what to do — *Wait: a review by alexxo (the feature's results are ready
    for your approval): approve on GitHub*; the gates that are red) or success
    *Ready to merge*. The
    status belongs to the head, so every push and every review starts from
    wait, and no status means wait. One run per pull request at a time
    (*concurrency*), so a late run never overwrites a newer status; runs on
    the main branch are never cancelled. The agent merges only on *Ready
    to merge*, and exactly the head that status belongs to (*gh pr merge
    --match-head-commit*, refused by the host after a newer push); then it
    waits for the main branch's run and reports a red one at once. A merge
    on any other status is still caught on the main branch (rule 12). The
    person's judgement is their answers and their approval of the results,
    never the merge. When the sign waits for a person's review, the
    agent opens CI's review comment in the browser of the computer it runs
    on, once per head (*gh pr view <n> --web*, or Python's *webbrowser*), and
    prints the link; the watcher prints it too, with the people's names:
    the comment, else the pull request's changes. The risk analysis is
    Appendix A.8.

14. **A person decides what is wanted and whether it was achieved, in plain
    words; the build in between is the agents' and the gates'.** The person
    can judge the requirements, which are plain text, and the results; a
    design, tests and code are a black box to anyone who does not read code,
    however plainly described. So *classify_pull_request_tool* calls a person,
    from the files and the reviewer agent's review record (*review.v1*, a
    *```yaml review* block *post_review_tool --record* writes), never by
    number:
    - *For the results — checkpoint 4.* The pull request that adds or changes
      software-level tests brings the results of software verification: the
      feature's last one, stage 8 (rule 15).
    - *For a question of what is wanted*, on any pull request: a story of a
      changed design marks a gap (⚠) that the reviewer agent approved, so no
      requirement answers it; a test got weaker — a test deleted, fewer tests
      in a file, a test switched off, or the verification plan's coverage
      minimum lowered or a time budget loosened, against the base; a finding
      withdrawn or disputed without a change; the reviewer agent asks for a
      person, always with one of five conditions no file shows — the rating
      looks too low, the meaning is unclear, beyond what was approved, cannot
      be undone, cannot be verified (or the same finding after three rounds);
      the product's settings change (*quality_framework_config.yaml*, *.gitmodules*).
    - *Always for the architecture* (checkpoint 3's ground).

    Nothing else is: a changed detailed design, unit and integration tests
    and code merge on the reviewer agent and the gates. The CI file is no
    person's to judge either: *verify_required_checks_gate* keeps it to the
    framework's template (CI_FILE_NOT_TEMPLATE), and a framework pin moves
    only to a released tag (*verify_framework_integrity_gate*).
    *Every design told as stories.* A session that saw the design only
    (*agent/describe_design_prompt.md*) tells each changed design as
    situations, step by step in plain words with the design's values; at
    every step that waits or receives it asks what if no answer comes, the
    answer is wrong, a limit is exceeded — and where the design does not say,
    it writes so as a step marked ⚠, never a guess. Each step names its
    sources (a message of the sequence diagram, a unit, a decision of the
    design; REVIEW_STORY_UNSOURCED rejects one the design does not have). The
    reviewer agent reads the stories: a gap a requirement answers is a
    finding; a gap no requirement answers goes to the person.
    *The cases expected of each criterion.* With the results, a session that
    saw only the statement and acceptance criteria of the requirements the
    pull request proves, and the glossary — never the tests or the code
    (*agent/expect_cases_prompt.md*) — lists the cases each criterion needs
    tested: the case it states, and the limits and failures its words set —
    a number in an example is not a limit — one plain line each. The watcher
    numbers the cases (*.qf/reviews/&lt;n&gt;-&lt;sha&gt;.cases.yaml*), each
    with the test the last approval found when that test's file is unchanged
    since; the reviewer agent gives the test of the others, or *missing*, and
    *post_review_tool --described* puts the cases with their tests into the
    record's *expected*, with the described tests and stories: the reviewer
    agent never copies a list. A
    missing case is a finding for the tester; a case the reviewer agent holds
    wrong shows a criterion read two ways, and it asks for a person
    (condition 2). REVIEW_EXPECTED_CASES_MISSING rejects a record with no
    case of a requirement proved, or one that approves a case no test checks
    without asking a person. Appendix A.8, *The reviewer's independence*.
    *What the person sees.* Once the reviewer agent has approved the head, CI
    posts the checkpoint-4 review as a comment on the pull request
    (*post_checkpoint_review_tool*), after the verification report, mentioning
    *quality_framework_config.yaml review.people* so the host notifies them, readable without code:
    what the pull request does (the record's *summary*), why they are asked in
    one plain sentence, and how to answer; then the questions, each with a
    pair of boxes; the head and the files folded at the end under *Details for
    the record*:
    - *The results.* One line per requirement of criticality high or of kind
      security the pull request proves, and per requirement anywhere that did
      not pass: its text, its software-level tests told as *Given · When ·
      Then it checks · It does not check* by a session that saw the test only
      (*agent/describe_tests_prompt.md*), the measured value next to its
      threshold, and the result — *achieved* or *not achieved*. The other
      requirements are only counted. A *not achieved* goes back as a problem
      (SUP.9), or as a change request (SUP.10) when the requirement itself was
      wrong.
    - *A gap of a design* — the story and its ⚠ step, then *Now:* what the
      build does there, with the lines of the product that decide it, and
      what follows for the user — or, when nothing decides it yet, the
      reading the build will take. The reviewer agent, who reads the code,
      writes both in its record's *gaps*, one per gap it approves, naming
      only lines the product has (INCOMPLETE_CHECKLIST). Keep it as it is
      now, or change it; for a change the agent proposes a change request
      (SUP.10).
    - Each weakened test, before and now; each finding closed without a
      change; the reviewer agent's request.

    The watcher runs the describe sessions and the expected cases in
    temporary folders outside the product, each holding nothing but those
    files, copied from the head,
    without the reviewer's token, the instructions in the prompt, so no
    session has a path to the requirements. Each session takes a small
    portion — 5 test files, 2 designs or 10 requirements — with a checklist
    the watcher makes of every test, design and criterion; an answer refused
    or leaving one out is asked once more, told why. The three prompts carry a
    worksheet — the method, good and bad examples — so a small model does the
    work: what the answers hold is checked by the watcher, not trusted. A test file or a design
    described before, with the same content and the same instructions, keeps
    its description (*.qf/reviews/described/*, by its content), and a
    requirement keeps its expected cases while its statement, its criteria
    and the glossary do not change: a round describes only what changed, and
    an unchanged test or criterion reads the same in every round. The author agent opens the
    comment on its computer (rule 13).
    *How the person answers.* One tick per question — the host saves each at
    once, on any device — then *Approve*, or *Request changes* with the
    reason. *verify_delivery_reviewed_gate* requires the reviewer agent's
    record with every changed design told and, when a person reviews, the
    summary and, with the results, every test described
    (INCOMPLETE_CHECKLIST), every story step's source in its design
    (REVIEW_STORY_UNSOURCED), with the results the expected cases of every
    requirement proved, each tested or asked about
    (REVIEW_EXPECTED_CASES_MISSING), a person's approval of the head
    (MISSING_PERSON_APPROVAL), the comment for that head and those questions —
    for the results, once the tree's verification report exists — with every
    question answered yes — the first box alone; both ticked is unanswered
    (REVIEW_ITEMS_UNANSWERED) — and the comment not changed after the approval
    (REVIEW_CHANGED_AFTER_APPROVAL). Only an approval reads the ticks — an
    edit of the comment runs no gates — so a tick changed after it needs a new
    approval; the comment and the crossing sign say so. Who ticked does not
    matter: the person approved what the comment showed. The comment names the head and a digest
    of its questions, and is rewritten only when either changes. With nothing
    to tick — a change of the product's settings — the comment still says who
    is asked and why, and the approval alone is the review. After the merge
    the files are not classified again: the gates check before the merge
    proved them (rule 7); a merged pull request needs the person for the
    architecture, the product's settings, or its record's request and
    disputes. The risk analysis is Appendix A.8.
15. **A feature arrives in four pull requests.** Stages 4 to 8 deliver in
    four: the detailed design (stage 4); the unit tests with the code that
    makes them pass (stages 5 and 6); the integration tests with their code
    changes (stage 7); the software tests with theirs (stage 8). The design
    is agreed — by the reviewer agent, a gap no requirement answers by the
    person — before any test builds on it, and each level comes with its
    tests and code. Stage 5 alone would leave the main branch with tests that
    fail on purpose and empty units. Each pull request is classified on its
    own (rule 14); the last one brings the results to the person
    (checkpoint 4). The risk analysis is Appendix A.8.

#### Configuration management stage — stage 10

Stage 10 (SUP.8 Configuration management) is the librarian: the delivery
joins the main branch, and a release is recorded as the official baseline.

1. **A release is a pull request.** A release pull request adds a release
   record: the version, the configuration items changed since the previous
   release, and the framework version. It comes from *checkpoint/5*; the
   release gates run on it, and the architect accepts it there on behalf of
   the customer (seal 5, stage 11). After the merge, CI tags the merge commit
   with an annotated tag, checks it, and publishes the GitHub Release.
2. **The version number is computed.** SemVer from the Conventional Commits
   since the previous release tag: a breaking change (*!* or *BREAKING
   CHANGE:*) is major, *feat* is minor, anything else is patch; the first
   release is *1.0.0*. The release gate rejects any other number.
3. **What runs on every pull request.** *check_commit_conventions_gate*
   (every non-merge commit is a Conventional Commit naming a requirement or
   issue; only the branch names that carry meaning are checked — *arch/slug*
   for the architecture track and *checkpoint/&lt;n&gt;* for a checkpoint's
   work, the release's included — and
   any other name is free, since every commit names its reason),
   *verify_history_kept_gate* (rule 7),
   *check_config_items_gate*, *check_track_rule_gate*
   (architecture and feature paths never in one pull request; architecture
   changes from an *arch/* branch, the stack from *checkpoint/3*) and *verify_architecture_tests_gate* (an
   architecture pull request contains no code).
4. **The configuration items.** Every path declared in *qf.v1* plus the
   framework pin and *quality_framework_config.yaml* itself; a product may add items in *qf.v1
   config_items*, never remove the framework's. *check_config_items_gate*
   requires every item to exist and be tracked by git — none missing,
   untracked or ignored; an empty folder counts as missing.
5. **What runs at release.** *verify_baseline_gate* requires the release
   record complete, its version the computed one, every configuration item
   present, and, after the merge, the annotated tag on a commit of the main
   branch (rule 9).
6. **No plugin versions in the release.** The gates prove the output, not the
   crew that wrote it, so the release names only the framework version.
7. **The history is never rewritten.** On every push to the main branch,
   *verify_history_kept_gate* requires the main branch before the push to be
   in its history after it (MAIN_REWRITTEN): a force-push that drops commits is
   caught on the push itself, and the lost commits come back from any clone
   that has them. No host setting is read. The rulebooks forbid the agent to
   force-push or reset any pushed branch: a pull request's branch behind
   main catches up by a merge of main into it, never a rebase, since its stage
   done records and reviews name the pushed commits.
8. **Every change on the main branch has a reason.** On a push to the main
   branch, *check_commit_conventions_gate* checks the commits it adds as it
   checks a pull request's, so a commit that reached it without one still
   names its requirement or issue (MISSING_REQUIREMENT_TOKEN).
9. **A release tag never moves.** *verify_baseline_gate* requires every
   release tag to point to the commit of the main branch where its release
   record first appeared — the merge of the release pull request (TAG_MOVED).
10. **The developers' clones are the copy.** No mirror is required: every
    developer keeps a clone of the product with the framework submodule
    fetched, and the host stores repositories redundantly — the accepted risk
    of losing the repository or the framework repository (Appendix A.9).
11. **Names.** The release record *releases/&lt;version&gt;.yaml* (*qf.v1
   releases_dir*, *release.v1* with *version*, *changed* and *framework*); the
   *qf.v1* field *config_items*; the release branch *checkpoint/5*; the tool
   *write_release_tool* (with *--notes*, the GitHub Release's text); the rulebook
   *record_baseline_skill*; the CI template *templates/github/release.yml*;
   the rule IDs NOT_CONVENTIONAL, MISSING_REQUIREMENT_TOKEN, BAD_BRANCH_NAME,
   MAIN_REWRITTEN, MISSING_CONFIG_ITEM, UNTRACKED_CONFIG_ITEM, MIXED_TRACKS,
   ARCHITECTURE_OFF_BRANCH, CODE_IN_ARCHITECTURE_PR, INCOMPLETE_RELEASE_RECORD,
   WRONG_VERSION, TAG_NOT_ANNOTATED, TAG_NOT_ON_MAIN and TAG_MOVED.

#### Validation stage — stage 11

Stage 11 (VAL.1 Validation) is the village crossing: the product is checked,
on a staging deployment, against what the customer wished for, and the
architect accepts or rejects the release on the customer's behalf (seal 5).

1. **Seal 5 is the architect's review, for the customer.** Checkpoint 5:
   quality_framework_config.yaml *review.architect* approves the release pull request from
   *checkpoint/5* on the code host on behalf of quality_framework_config.yaml *customer*, or
   requests changes with the reason; the customer needs no host account.
   *record_checkpoint_tool* merges the approved head; the merge covers the
   release record and the validation record as that head holds them, so a
   changed record withdraws it.
2. **One validation record per release.** *validation.v1* names the
   environment, the deployed commit and, per scenario, the technique and the
   result (pass or fail, with a note). *write_validation_record_tool* fills in
   the automated results from the *validation* suite; the person who ran a
   guided demo or a trial use enters its result.
3. **A crew of its own writes the scenarios.** The method
   *derive_validation_scenarios_plugin* fills the slot
   *create_validation_scenarios_plugin*. It reads the wishes, the diagrams and
   the outside interfaces of the architecture, never the requirements or the
   code, so validation does not repeat verification.
4. **The framework never deploys.** The product's own pipeline deploys to
   staging; the framework only reads which commit was deployed, from the
   validation record.
5. **What a scenario is.** A file under *validation_scenarios_dir* that names
   at least one wish with *@wish[W-n]*; its repository path identifies it. A
   file matching the *validation* suite's *test_files* in the plan is an
   automated scenario run by that suite; any other is written steps run by a
   person. A file naming no wish is a helper. The *validation* suite is
   optional: a product validated only by hand declares none.
6. **The scenarios arrive with the deliveries.** The scenarios and the
   verification plan are configuration items, so scenarios written on a
   release pull request would make its record stale. The specification rules
   of *verify_acceptance_to_wishes_link_gate* (every wish has a scenario, no
   marker names an unknown wish) run on every pull request, and the crew
   writes a delivery's scenarios in its own pull request. The release rules
   wait for a proposed release, except that every release tag holds its
   validation record (BP5), checked always.
7. **Which wishes a release affects.** At the grain of configuration items a
   change to code touches every wish, so a release that changes any item of
   what the customer gets — the wishes, the diagrams, the requirements and
   glossary, the architecture and its decisions, the stack, the detailed
   design, the code, the configuration variables or the observability
   definitions — affects every wish; one that changes only the framework pin,
   the tests, the plan, the approvals or the records affects none. Every
   automated scenario runs at every release; among the scenarios run by hand
   the plan's selection chooses, and every affected wish needs at least one
   scenario with a result.
8. **What was validated is what is released.** The deployed commit is in the
   release pull request's history, and after it nothing changes but the
   validation record and the checkpoint 5 approval (WRONG_DEPLOYED_COMMIT). A
   fix after the deployment means a new deployment and a new record.
9. **The release's own evidence is not a configuration change.** The
   validation records, like the release records, are evidence of a baseline,
   not items of it.
10. **Seal 5 holds the merge.** The release pull request waits for the
    architect's approval of its head (*verify_delivery_reviewed_gate*,
    MISSING_PERSON_APPROVAL), and only the agent merges it, after that
    approval; a merge without it is UNAPPROVED_MERGE. Checkpoint 5 is due
    only while a release is proposed; a delivery passes stage 11 without it.
    After the merge, the release workflow tags it and publishes the GitHub
    Release: *Release &lt;version&gt;. Accepted on behalf of &lt;customer&gt;
    by @&lt;architect&gt;, #&lt;number&gt;.* A request for changes closes the
    pull request, and its reason comes back as a new or changed wish.
11. **A failed scenario blocks the release.** The customer is asked only about
    a release whose recorded results all pass; a failure is fixed, deployed
    and run again, or the release is dropped (FAILED_SCENARIO).
12. **The per-wish summary.** While a release is proposed, the verification
    report has a validation section: per wish, its scenarios and their
    results, and whether checkpoint 5 is approved.
13. **The SUP.1 release gates run here.** *check_nonconformances_gate*,
    *check_escalations_gate*, *report_quality_trends_gate* and
    *check_retro_actions_gate* run at stage 11 and act while a release is
    proposed (problem resolution stage, item 3).
14. **Names.** The *qf.v1* paths *validation_scenarios_dir* and
    *validation_records_dir*; *validation.v1* (*version*, *environment* with
    *name* and *commit*, *results* with *scenario*, *technique*, *result* and
    *note*); the *validation* section of *verification_plan.v1* (per scenario
    its technique, pass/fail criteria, entry criteria and environment, plus the
    selection and the regression rule); the suite *validation* and its
    *test_files*; the slot *create_validation_scenarios_plugin*,
    the method *derive_validation_scenarios_plugin* and the rulebook
    *validate_release_skill*; the tool *write_validation_record_tool* (with
    *--environment* and *--commit*); the rule IDs MISSING_SCENARIO,
    UNKNOWN_WISH, UNVALIDATED_WISH, MISSING_VALIDATION_RECORD,
    WRONG_DEPLOYED_COMMIT, MISSING_RESULT, UNKNOWN_SCENARIO, FAILED_SCENARIO,
    MISSING_VALIDATION_SECTION and UNSELECTED_SCENARIO; the *qf.v1* field
    *customer*. UNSELECTED_SCENARIO is a scenario the plan's
    validation section does not list; MISSING_RESULT an automated scenario
    without a result; UNVALIDATED_WISH an affected wish without one.
15. **The scenarios folder is required once it exists.** It is the one
    configuration item written after stage 10, so *check_config_items_gate*
    requires it only once it exists; MISSING_SCENARIO requires the scenarios
    themselves at stage 11, and *verify_baseline_gate* requires the folder in
    every release tag.
16. **One rule ID, one meaning.** UNCOVERED_WISH is stage 1's (a wish no
    diagram realises); UNVALIDATED_WISH is stage 11's (a wish the release
    affects with no scenario result).

#### Problem resolution stage — stage 12

Stage 12 (SUP.9 Problem resolution management) is the repair book: it runs
when a defect is found, not in the flow. The four SUP.1 gates that read the
same issues at release belong to this round too.

1. **Problems are host issues.** A problem is an issue labelled *problem*
   whose body holds one fenced *problem* block (*problem.v1*).
   Non-conformances (SUP.1) and retrospective actions are issues the same way,
   with a *nonconformance* and a *retro_action* block.
2. **The fixing pull request is checked.** On every pull request, every
   problem a test names with *@problem[n]* exists, is analysed (cause, impact,
   severity, origin, escape) and, if critical, authorized — so "analysed before it is fixed"
   (BP2) and "authorized before the merge" (BP3) hold before the merge. At
   release, every problem is checked for its record, its alert, its closure
   and its confirmation.
3. **The SUP.1 release gates read the same issues.**
   *check_nonconformances_gate*, *check_escalations_gate*,
   *report_quality_trends_gate* and *check_retro_actions_gate* use the same
   host reader, at release (stage 11).
4. **An event stage's gates run once the flow is done.** The resolver walks
   only the flow; once every flow stage is done, it runs the gates of every
   built event stage, so their rules hold on every pull request. Without
   problems they find nothing.
5. **A crack is reproduced first.** The tester (*create_unit_tests_plugin*)
   writes a test of the level where the crack shows, marked *@problem[n]*, in
   a test-only commit where it fails; the coder (*create_unit_code_plugin*)
   then fixes the code. The test-first rules of *verify_test_first_gate* apply
   as at stage 5; a failing crack bench is caught by the suites' gates.
6. **The vocabulary.** Status: open, under-analysis, fixed, closed. Severity:
   low, medium, high, critical.
7. **"Before the merge" and "after the fix".** A problem is fixed on the main
   branch from the first main-branch commit that holds its *@problem[n]* test.
   */authorize-urgent-fix* counts when given before that commit (on the fixing
   pull request, before now); */confirm-fixed* counts when given after it.
8. **Who confirms.** The host knows no customer role, so */confirm-fixed*
   counts from the issue's author — the person who reported the crack, the
   customer included when they reported it.
9. **Closed without a test.** A problem whose fix needs a change of
   requirements or design names its change request (*change_request*);
   closure then needs no test.
10. **The trends.** While a release is proposed, the verification report
    counts the problems opened, fixed and still open since the previous
    release, by severity, by component and by the stage they got through, and
    the non-conformances opened,
    closed and escalated since then. *report_problem_trends_gate* and
    *report_quality_trends_gate* require their section (MISSING_TREND_SECTION).
11. **Escalation and rescheduling.** A non-conformance's age counts from its
    issue's creation to the check (*qf.v1 escalate_after_days*). A
    retrospective action is rescheduled by moving its *due* date.
12. **Names.** The labels *problem*, *non-conformance*, *escalated* and
    *retro-action*; *problem.v1* (*what*, *where*, *reproduce*, *expected*,
    *actual*, *status*, *cause*, *impact* with *requirements* and *components*,
    *severity*, *origin*, *escape* with *stage* and *why*, *affected_parties*,
    *notified*, *change_request*); the form *problem_report.yml*;
    *nonconformance.v1* (*found_in*, *fixed_by*) and *retro_action.v1*
    (*owner*, *due*); the *qf.v1* fields *urgent_approvers* and
    *escalate_after_days*; the marker *@problem[n]*; the host reader's
    *issues*; the rulebooks *resolve_problems_skill* (stage 12) and
    *track_nonconformances_skill* (stage 9, where the reviewer records
    non-conformances); the commands */authorize-urgent-fix* and
    */confirm-fixed*; the rule IDs INCOMPLETE_PROBLEM_RECORD, MISSING_ANALYSIS,
    MISSING_ALERT, UNAUTHORIZED_URGENT_FIX, UNKNOWN_PROBLEM,
    MISSING_PROBLEM_TEST, CLOSED_WITHOUT_FIX, MISSING_CONFIRMATION,
    MISSING_TREND_SECTION, NONCONFORMANCE_WITHOUT_FIX,
    UNESCALATED_NONCONFORMANCE and OVERDUE_RETRO_ACTION. Stage 12 has no crew
    of its own: the tester and the coder work in turn.
13. **A defect found in operation.** No agent runs in operation. Whoever
    finds the defect opens an issue with the product's problem form
    (*.github/ISSUE_TEMPLATE/problem_report.yml*, labelled *problem*); it
    passes the gates while it is open and no test names it. The next
    developer session analyses it: writes the block from the form's answers,
    with its *origin* and its *escape* — both stage ids of
    *agent/stages.yaml*. An escape that is the framework's weakness becomes a
    framework feedback entry that names the problem, filed as an issue of the
    framework's repository once the person approved it (stage 9, rule 9).

#### Change request stage — stage 13

Stage 13 (SUP.10 Change request management) is the change desk: it runs when
the customer changes their mind, not in the flow.

1. **Commits name the change they build.** A pull request implements change
   request *#n* when one of its commits names *#n* and *#n* is an issue
   labelled *change-request*; every commit already names its requirement or
   issue. What the change touches comes from the change request's list of
   affected items.
2. **The architect signs the change.** A person in *qf.v1 change_approvers*
   comments */approve-change* on the change request before the first commit
   that names it (UNAPPROVED_CHANGE); the change then follows checkpoints 1
   and 2 as any other work.
3. **Change requests are host issues.** An issue labelled *change-request*
   whose body holds one *change_request* block (*change_request.v1*): what,
   initiator, reason and status (requested, analysed, approved, implemented,
   closed); from the analysis on, the affected wishes, diagram elements and
   requirements by identifier, the change requests it depends on, and its size
   (S, M, L or XL).
4. **When the rules run.** On every pull request: every change request a
   commit names has its record, its analysis, existing affected items, links
   to its problem, and its approval before that commit. At release: every
   change request, its closure and the report's section.
5. **The change re-enters at stage 1.** Once approved, the change is a new or
   amended wish; the resolver finds stage 1 due again on its own.
6. **A problem and its change name each other.** The problem's
   *change_request* names the change request, and the change request's
   *problem* names the problem (UNLINKED_PROBLEM).
7. **Who confirms.** The person, by accepting the release that implements the
   change (checkpoint 5), after trying it: no confirmation per change, which
   nobody can give before the product can be tried (D147 D). The release pull
   request lists each change with its scenarios and mentions every other
   initiator.
8. **The report.** While a release is proposed, the verification report lists
   the change requests the release implements — named by a commit since the
   previous release — and those still open (MISSING_CHANGE_SECTION).
9. **No crew.** The agent records and analyses a change request with
   *manage_changes_skill*; the work itself is done by the crews of the stages
   it re-enters.
10. **Names.** The label *change-request*; *change_request.v1* (*what*,
    *initiator*, *reason*, *status*, *affected* with *wishes*, *elements* and
    *requirements*, *depends_on*, *size*, *problem*); the *qf.v1* field
    *change_approvers*; the command */approve-change*;
    the rulebook *manage_changes_skill*; the rule IDs INCOMPLETE_CHANGE_RECORD,
    MISSING_CHANGE_ANALYSIS, UNKNOWN_DEPENDENCY, UNAPPROVED_CHANGE,
    UNKNOWN_AFFECTED_ITEM, UNLINKED_PROBLEM, CLOSED_WITHOUT_IMPLEMENTATION
    and MISSING_CHANGE_SECTION.

---

## Appendix A — Fork decisions

Every place where the design chose between real options: what was chosen, and
why the others were not. Kept so that a later revision does not repeat a
question already weighed, and changes an answer on purpose. The current rules
are in the main document; an entry here names the rule it led to. Card labels
(D1, D2…) are the names the options carried when they were decided; the
numbering restarts in some rounds, so an entry is identified by its stage and
label together.

### A.1 Framework-wide

- **Scope: no SYS processes** (2026-10-02). *Chosen:* SWE.1–6, VAL.1, SUP.1,
  SUP.8, SUP.9, SUP.10; system-level requirements verified in SWE.6, because
  the products are pure software. *Not taken:* adopting SYS.1–SYS.5, which
  adds a system architecture and integration that pure-software products do
  not have. → § 2 *Scope*.
- **Observability as requirements** (2026-09-30). *Chosen:* a requirement of
  kind observability states the log events, alerts and health checks a feature
  needs, so SWE.1 has something to trace. *Not taken:* logging and alerting as
  coding rules only, which leave SWE.1 nothing to trace. → § 2.
- **The operating model: review** (2026-10-01, option C). *Chosen:* a reviewer
  agent on every pull request, a person on every architecture pull request and
  on a deterministic sample of the others — the sample by number superseded
  by the person's review by risk (FB-41, Appendix A.8). *Not taken:* agents only — an
  agent reviewing an agent is not independent (SUP.1 BP1); the other options
  (A, B) were not recorded. → § 5 *Operating model*.
- **From wishes to diagram** (2026-10-01, option B). *Chosen:* an agent
  drafts the diagram from the wishes with the diagram plugin; the architect
  corrects and approves it. The other options were not recorded. → § 5
  *Operating model*.
- **No advisory practices** (2026-10-01). *Chosen:* every practice is
  mandatory and its gate blocks. *Not taken:* a *mandatory* / *advisory*
  attribute, whose practices would erode into warnings. Desired properties that
  cannot be a hard gate may be encouraged by defaults, but are not practices.
  → § 5 *The rule that holds it together*.
- **One slot table for every plugin** (2026-10-02). *Chosen:* every stage is
  a slot and every external skill set a plugin filling slots, configured in
  one table in *quality_framework_config.yaml*. *Not taken:* a separate method-provider contract
  next to a diagram-tool setting. → § 5 *Slots and plugins*.
- **Plugin versions are not tracked** (2026-10-05). *Chosen:* the gates prove
  the work product, whatever produced it. *Not taken:* pinning plugins in a
  lockfile (*skills-lock.json*), then in *quality_framework_config.yaml* with commits and hashes —
  machinery that proves nothing the gates do not. → § 5 *Slots and plugins*.
- **Plugins are tools on the person's machine** (2026-10-05). *Chosen:* the
  person installs them; an *environment.yaml* (never committed) or the
  conventional folders tell the agent where they are. *Not taken:* plugins
  vendored into the product, or installed by the framework.
- **The framework writes its own methods** (2026-10-05). *Chosen:* one method
  skill per stage, following ODD and learning from Gentle-AI 2.3.0's SDD skills
  and OpenSpec. *Not taken:* depending on an external provider's SDD skills,
  which were retired upstream. → § 5 *Method skills — the schema*.
- **The feature document is temporary** (2026-10-05, option B). *Chosen:*
  *.qf/tasks/&lt;feature&gt;.md*, ignored by git, a working document for resuming;
  the evidence that counts is committed elsewhere. The other option was not
  recorded.
- **Requirements as Markdown with a YAML block** (2026-10-03). *Chosen:* a
  fenced *yaml requirement* block per requirement, checked by its schema
  directly, with the prose readable at checkpoint 2. *Not taken:* fields at
  column 0 read by a custom parser (can drift from the contract); pure YAML
  files (unreadable at review). → § 5 *Contracts*.
- **Invariants in a framework file** (2026-10-03, option A). *Chosen:*
  *&lt;diagram&gt;.invariants.yaml* next to the diagram, merged by the adapter,
  because Archify cannot express an invariant. The other options were not
  recorded. Filed upstream as tt-a1i/archify#782: if Archify gains
  invariants, the adapter reads them there and the file goes away.
- **The framework owns the diagram adapters** (2026-10-03). *Chosen:* one
  adapter per diagram tool, written and tested in the framework, the first
  reading Archify's JSON. *Not taken:* plugins shipping their own adapter; a
  Mermaid text parser.
- **Where a diagram's wish links live** (2026-10-05). *Chosen:* a
  *&lt;diagram&gt;.wishes.yaml* next to the diagram. *Not taken:* in the wishes file
  (design links in the customer's words), in the invariants file (two
  concerns), in a display field of Archify's JSON (unchecked, fragile),
  matching words automatically (a guess).
- **The tech stack is a work product of stage 3** (2026-10-04). *Chosen:*
  *stack.v1*, proposed by the agent after the requirements and approved at
  checkpoint 3. *Not taken:* the stack in *quality_framework_config.yaml* (human-owned
  configuration, valid before any stack exists); choosing the stack before the
  requirements (it depends on them) or after the architecture (the components
  depend on it).
- **Constraints derive from wishes** (2026-10-04). *Chosen:* a constraint
  names its wish as *W-&lt;n&gt;*. *Not taken:* attaching every constraint to a
  diagram element, which gives product-wide constraints an artificial home and
  hides where they came from.
- **Python for the framework** (2026-10-04). *Chosen:* Python 3 for the gates,
  adapters and agent scripts; YAML and JSON Schema read natively. *Not taken:*
  bash, which already called *python3* and *yq* for anything structured.
- **One file per gate** (2026-10-04). *Chosen:* every gate its own file,
  sharing code in *tools/*. *Not taken:* grouping the gates into 12–15 scripts
  by data source, which hides gates behind script names.
- **Names: action_what_kind with underscores** (2026-10-03, 2026-10-04).
  *Chosen:* the first word is the action, the last the kind, underscores only,
  so a name is also a valid Python module name. *Not taken:* hyphenated names,
  and the earlier *&lt;what&gt;-gate* form.
- **Findings of the first real run** (2026-10-05). A new domain term left
  unmarked is *accepted* as not checkable — a heuristic gate would guess.
  *Not taken:* a gate that guesses which words are domain terms.
- **D65 — Diagrams name every gate and skill** (2026-10-12, option A).
  *Chosen:* the flowchart and both sequence diagrams name each stage's
  plugins, framework skills and gates, complete in one picture; a consistency
  test holds them to *agent/stages.yaml*. *Not taken:* diagrams that show the
  flow and the plugins only and point to the stage table for the gates and
  skills (B) — fewer names to keep in step, but no picture shows a stage
  whole. → § 5 *The ASPICE Agent — the flow*.

- **The risk analysis behind what CI fails on** (2026-10-17, from the product
  team's FB-12 to FB-15). Two purposes. **P1:** every change on its way to the
  main branch is checked, at once, by every rule that applies to it, and only
  for what it contains — no false green (a rule that applies is never
  skipped) and no false red (a change never fails for work it does not
  contain; a false red teaches people to merge on red, which hides the next
  real red). **P2:** the agent gets a fixed number of tries to fix its own
  failing work, then a person steps in. The scales and the rule are those of
  configuration management (A.9); the scenarios come from the framework's own
  gating, so the ratings start from the framework before this analysis.

  | # | Scenario | O | S | D | Risk | Decision | Residual |
  |---|---|---|---|---|---|---|---|
  | C1 | The rules that guard every change do not run before their stage | 7 | 7 | 7 | 343 | G1: the always-on gates run on every change from the setup on | 7·7·2 = 98 |
  | C3 | CI does not say which gates it skipped | 10 | 5 | 9 | 450 | R1: every gate not run is listed with its reason | 10·5·2 = 100 |
  | C5 | A change with no stage work fails on the current stage's missing work | 8 | 7 | 4 | 224 | F1: only finished stages fail CI; the current stage is reported | 1·7·4 = 28 |
  | C6 | A stage's work and its checkpoint approval fail on the next stage's missing work | 9 | 6 | 4 | 216 | F1 | 1·6·4 = 24 |
  | C2 | Work of a later stage arrives early and its stage's gates do not run | 4 | 6 | 6 | 144 | Accepted: checked once its stage is reached, then enforced by F1 | 144 |
  | C7 | A stage split over several pull requests fails on every one but the last | 6 | 6 | 4 | 144 | Closed by F1 | low |
  | R1 | Passing attempts use up the retry budget | 6 | 4 | 2 | 48 | Only consecutive failing attempts count; a pass starts a new round | — |
  | R2 | A change the person asks for starts no new round | 6 | 4 | 2 | 48 | As R1 | — |
  | R5 | A large stage progresses on every try and still escalates | 4 | 4 | 2 | 32 | As R1 | — |

  *Out of scope:* C4 — each pull request passes, the main branch fails once
  both are merged (plain git; CI on the main branch shows it at once); C8 —
  merging on red after false reds (it is why C5–C7 are severe, so it is in
  their severity); R3 — the retry counter lives in the clone, and R4 — the
  agent never records its attempts (the budget is a signal to call the
  person, not a control, and the person sees the agent working). R1, R2 and
  R5 are low, and fixed all the same: the new counting rule is one rule.

  *Not taken:* G2 — the always-on gates as a stage 0, a stage that never ends
  and has no checkpoint; G3 — every gate of every stage run, unreached ones
  informative, which does not close C1 and floods every pull request; F2 —
  only findings the change adds fail CI (*clean as you code*), which runs the
  gates, test suites included, on the base and on the head and needs a stable
  identity per finding; F3 — the change classified by its paths, which closes
  C5 only; F4 — commits before the first release exempt, which leaves the
  pull request red. For telling a finished stage from one in progress where
  no checkpoint shows it: *chosen* X1, the *stage done* record; *not taken*
  X2 — resolving the base branch too, which runs the finished stages' gates
  twice, and X3 — enforcing those stages only after the first release, itself
  a high risk (5·7·6 = 210). F1's own gap — a pull request that makes the
  unfinished current stage worse — is accepted: the checkpoint and the
  release still need the stage green. → § 5 *What CI fails on*, *The ASPICE
  Agent — the flow* (retry policy).
- **One pattern for every decision** (2026-10-27, Alex). The framework put
  choices to a person in six ways — numbered options with a proposal, rounds
  of free-text questions with an assumption, named choices in free text, tick
  boxes, slash commands, a key — each described in its own file, and the
  checkpoint-2 summary named criteria by number (FB-61). *Chosen:* one
  contract, *choice.v1*, in plain language: the question, the options in
  sentences, the options to select by number, and a proposal with its reason
  when something decides one; one tool prints it, in the terminal or on the
  code host, and takes only a listed number or Y. It covers every occasion,
  rounds included, their assumption becoming the proposal. Risk kept: in the
  terminal no gate sees what the agent printed, so a decision asked in the
  agent's own words is caught only by the person — the code host's
  comments and the watcher's banner are printed by the tool itself. *Not
  taken:* a richer contract with the situation, a story per option, the
  risk and the reference as fields (Alex: too complex — the person is told
  the information plainly, in three parts).
  → § 5 *Inside the ASPICE Agent*.
- **One layout for the person** (2026-10-29, Alex, O4). Three pages, a
  terminal card and a code-host comment each had their own look, and the
  checkpoint-4 comment folded its details. *Chosen:* one renderer,
  *tools/render_page_tool.py* — the page frame, the sections and the card,
  its lines always Question, Why you, Before, Options, Select, Proposed,
  Answer — used by every page and by *ask_person_tool*; nothing folded
  (Alex: everything shall be visible); a framework test fails on a page
  written any other way. *Not taken:* O1 — an HTML template file, needing a
  template engine and stopping no tool from writing its own HTML; O2 — a page
  contract, which fixes the content, not the look, on top of *choice.v1* and
  *decision.v1*; O3 — the renderer alone, without the rule and the test that
  keep the next page from drifting. → § 5 *Inside the ASPICE Agent*.
- **Independent sessions on any LLM** (2026-11-13, Alex). The tester and the
  coder worked in the orchestrator's session, so *the tester never reads the
  code* held only by the order of the stages: when a changed requirement
  brought stage 5 back, the code existed and the session could read it, or
  still held the coder's work. And every independent session ran on Claude
  Code, the reviewer's alone replaceable.

  | # | Scenario | S | O | D | RPN |
  |---|---|---|---|---|---|
  | M1 | The tester reads the code on a rerun after a requirement change | 8 | 5 | 7 | 280 |
  | M2 | Components drift apart, each session choosing its own conventions | 7 | 6 | 5 | 210 |
  | M3 | Parallel sessions collide in git and in the product's commands | 7 | 7 | 3 | 147 |
  | M7 | One stuck component escalates the whole stage | 6 | 5 | 3 | 90 |

  *Chosen:* D8 B — a fresh session per component for the tester (stage 5)
  and the coder (stage 6), the tester in a copy of the committed head without
  its code, so the rule holds by construction whatever the LLM (M1); the
  method, the rules, the existing tests and the gates keep the components
  alike (M2); one after another, never in parallel (M3); attempts counted per
  component (M7). Only stages 5 and 6: they alone hold a rule that two roles
  stay apart. D10 A — every independent session is LLM-agnostic: no
  default, a command per session with a fallback per side; the names say
  what they are (*QF_COMMAND_TO_START_&lt;SESSION&gt;_SESSION*, the prefix
  marking a setting the framework reads, not the product's code). D11 —
  two *.env* files, the product's for the author's sessions, the person's
  *~/.aspice_agent_secrets/.env* for the checks: the side that is checked
  never configures who checks it; the reviewer token joins that folder as a
  file of its own (FB-34). Vendor flags left out: the framework names no
  model and no tool's options, and isolation comes from the folders. *Not
  taken:* D8 A — a fresh session holding the code back by instruction only,
  too weak once another LLM's command-line tool may not restrict its reads;
  D8 C — the order of the stages alone; one setting per side only (Alex: a
  different LLM per session when it makes sense); the commands on the
  watcher's command line (Alex: no key or setting typed into a command).
  → § 5 *Independent sessions*.
- **How a retry reaches the tester** (FB-78 of wp_publisher). The reviewer's
  findings on a component's tests sit under *.qf/reviews/*, ignored by git;
  the tester's copy is the committed head, so they never reached it, and the
  orchestrator may not write tests itself: the retry loop of stage 5 could
  not close.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | R1 | A finding on the tests never reaches the tester: the pull request never gets the reviewer's approval | 8 | 7 | 3 | 168 |
  | R2 | A finding quotes code, and the tester reads it | 3 | 5 | 7 | 105 |
  | R3 | The findings are committed to reach the copy: review records in the product's history | 4 | 3 | 3 | 36 |

  *Chosen:* the launcher's *--findings*, the review's findings file as the
  reviewer wrote it — copied into the tester's folder, named to the coder —
  and a retry rule in both prompts: the work still follows the component's
  design as it stands, and also fixes what the findings name; a case the
  tester holds is not a test gets its reason in the report (R1, R3). One
  file is enough because the reviewer restates every open finding in full
  in each round, never by pointing to an earlier review (FB-79 of
  wp_publisher: a later round's *listed there* left the tester half the
  list). *Not taken:* *--findings* taking every round's file — the
  launcher would merge rounds the reviewer already merges.
  R2 is accepted: a finding names a case or a file and line, and a finding on
  the tests is about the tests. The same file serves the two other ways back
  to the tester (FB-83 of wp_publisher: a test file failing the stack's lint
  stopped stage 6, with no owner the orchestrator could act on): the coder's
  report of a test it holds wrong, and the gates' findings in a test file,
  saved as the resolver printed them. *Not taken:* the tester running the
  stack's checks on its files — its line runs nothing, and its copy holds no
  code to check them with; the orchestrator fixing a test file — the tests
  are the tester's alone. *Not taken:* the orchestrator retelling the
  findings — it has read the code too, and it would choose what the tester
  hears.
- **No retrieval or memory beside the work products** (2026-11-14, Alex).
  A retrieval over the decision records (embeddings, vector file, a
  comparator) and an agent memory of the Engram or rsc-brain kind were
  weighed for what a session must know. The purpose: the tester and the
  coder of a component know the approved decisions that bind it, without
  reading every record and without missing one.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | K1 | A decision that binds the component is missing from the session's context | 4 | 8 | 5 | 160 |
  | K4 | A superseded decision is used as if it still applied | 2 | 7 | 4 | 56 |
  | K5 | The tester reads a decision that shows how the code is built | 3 | 5 | 6 | 90 |

  No risk is high. A session already starts from what ASPICE asks to be
  kept — requirements, architecture, detailed design, decision records,
  problem records, reviews — each traced and checked by a gate: the work
  products are the memory. A decision record names its requirements and
  the architecture the requirements each component meets, an exact link a
  similarity search could only approximate and could miss; the pilot's
  records fit a session whole (7, about 6,000 tokens); a record says
  *superseded* itself (K4); records hold design, not code (K5). *Not
  taken:* retrieval by embeddings — a second index of the same records,
  outside the gates; an agent memory server — knowledge written beside the
  work products, unapproved (Engram) or approved outside the product's
  repository (rsc-brain). *Reopened when:* the reviews show one kind of
  mistake repeated across rounds or components that no work product
  carries; a second product would reuse the pilot's lessons; or a
  component's records no longer fit a session whole. This holds for the
  sessions that build; the approver_bot's memory is the next entry.

- **The approver_bot: an agent that decides in the person's place** (2026-12-01
  to 2026-12-02, Alex, D98–D124). The person approved so many pull requests,
  checkpoints and changes that the approvals slowed the work. On a product that
  is not critical, the person may let an agent of its own take some of them.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | B1 | The approver_bot approves everything: the review becomes a stamp | 6 | 8 | 7 | 336 |
  | B2 | It invents the person's preference where no record says it | 6 | 8 | 6 | 288 |
  | B3 | It decides a red line on a product of criticality high | 4 | 10 | 5 | 200 |
  | B4 | It widens its own rights | 3 | 10 | 6 | 180 |
  | B5 | The author's LLM grades its own work | 5 | 7 | 6 | 210 |
  | B6 | Nobody can tell afterwards who decided what, and why | 4 | 6 | 5 | 120 |

  Every risk is high, so every one has an answer. *B4*: the modes allowed and
  the product's criticality are in *approver_bot_config.yaml*, a settings file only a
  person's review changes; plain code asks the mode before the chat starts
  (D105); the tools and the gates refuse anything beyond it. *B3*: on
  criticality high every red line stays the person's in every mode. *B1, B2*: it decides
  from the person's intent brief and records, never the author's words (D110);
  it checks the reviewer agent's record against the diff (D112); a question no
  record answers goes to the person (*ask_person*); red lines — architecture,
  settings, a weakened test, the results, the release, the irreversible and the
  unverifiable — are the person's in every mode on criticality high, and on
  standard the person's own review (checkpoints 1 to 3), the settings and the
  release are; it starts as a proposer
  (*bot_proposes_person_decides*) until its verdicts match the person's, and
  the person's overrules are read by every fresh chat (D111). *B5*: its own
  account and token, its own chat, any LLM the person names for it. *B6*: every
  decision carries its record on the host (*approver_bot_decision.v1*) with the
  records it rests on.

  **Its memory** (D99 C, D102 A, D114–D118). A decision needs the records that
  matter, not all of them. The records the change traces to — its components'
  designs, the requirements they meet, the decisions the designs name, the
  answers to the requirements' questions — are certain and never cut. Beyond
  them, a local index finds the most similar passages (embeddings from Ollama on
  the person's machine, plain SQLite, search in Python: no extension, no cloud),
  best first until a budget; when the linked records alone exceed it, the
  person decides. No LLM in the memory: the approver_bot alone decides. *Not
  taken:* a memory MCP server that answers questions itself — two LLMs would
  decide and its writes would bypass git (an MCP wrapper stays possible); the
  oldest records cut first — they are the purpose and the first decisions;
  sqlite-vec — the product sessions' Python cannot load extensions. The index
  is rebuilt locally and never committed.

  **The orchestrator's choices** (FB-16, D130 A). The orchestrator's own
  choices — how a change is delivered, what to do while a fault stands —
  reached only the person in the terminal, so routine questions waited for
  them while the approver_bot ran idle (S 5, O 7, D 2: RPN 70). *Chosen:*
  the orchestrator hands each terminal choice to a running approver_bot and
  waits a few minutes; within the mode, as on pull requests, it proposes, and
  in *bot_decides_routine* and *bot_decides_all* it decides the choices the
  orchestrator marked routine — settled by the person's records, never a red
  line. Its lines start with *┃ APPROVER_BOT*, so the person sees at a glance
  who proposed or decided what; Y is offered only when the proposals agree; an
  overrule told to the orchestrator reaches its memory. Every answer carries
  its record (*approver_bot_answer.v1*) in the choices folder and its decision
  log. *Not taken:* proposals only, never answers — in the deciding modes the
  person would still answer every routine card; terminal choices left the
  person's — the person asked for the approver_bot to take them.

  **It keeps listening** (FB-19, D133 B). Its chat paused the loop on a red
  line it could not decide, which it had told the person only in the chat, so
  the same head came back on every look; a choice handed over then waited
  eight minutes for nothing, silently (S 6, O 6, D 7: RPN 252). *Chosen:* a
  red line always goes out as *ask_person* on GitHub, which marks the head
  handled; the loop never stops; each look for work leaves a heartbeat
  (*.qf/approver_bot/listening*), and a card does not wait for a chat silent
  for over ten minutes, and says so with the bar. *Not taken:* a second record
  of handed-over heads — the *ask_person* comment already is one; the
  launcher restarting a silent chat — it would hide why it stopped.

  **Criticality: high or standard** (D134–D136, N36–N37). The requirements
  review is the last point where the person can judge the work: once code is
  written it is a black box to them, so on most products the red lines of
  the later stages waited for a person who could only trust the agents.
  *approver_bot_config.yaml* names the product's *criticality*. On *high* —
  harm to people, money, safety or the law — every red line stays the
  person's. On *standard*, in *bot_decides_all*, once checkpoints 1 to 3 are
  approved and current (stage 4 on), the approver_bot also decides a change
  of the architecture, a test weakened with a reason its commit names, the
  reviewer agent's request on an irreversible or unverifiable change, the
  results (checkpoint 4) while every requirement is achieved, and any choice
  the orchestrator hands it. On both, checkpoints 1 to 3 — diagrams,
  requirements, stack, where the person still reads what they approve — the
  settings and the release are the person's; at checkpoints 1 to 3 the
  person sees both proposals, the orchestrator's and the approver_bot's.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | C1 | A change voids the requirements the person approved | 4 | 10 | 7 | 280 |
  | C2 | It widens its own rights | 3 | 10 | 5 | 150 |
  | C3 | It accepts a weakened test: defects stay hidden | 5 | 8 | 7 | 280 |
  | C4 | Orchestrator and approver_bot share one model's blind spot | 5 | 7 | 7 | 245 |
  | C5 | A release reaches the customer without a person's sign-off | 3 | 10 | 8 | 240 |
  | C6 | The person loses track of what it decided | 6 | 5 | 7 | 210 |

  *C1*: the wider rights hold only while checkpoints 1 to 3 are approved and
  current — a changed requirement withdraws checkpoint 2 and everything goes
  back to the person. *C2, C5*: the settings and the release are the person's
  on every product. *C3*: only a weakening its commit explains
  (*Drops-check*) is the approver_bot's. *C4*: the launcher warns when it
  would decide red lines on the orchestrator's model. *C6*: its approval
  names the red lines it took, its decision log keeps them, and the release
  pull request lists them (*--red-lines*) for the person to take back.
  *Not taken:* three levels with a critical one where the approver_bot never
  runs — the person keeps that with *person_decides* alone; wider rights in
  every deciding mode — *bot_decides_routine* stays as it was.

- **The coder runs what its line allows** (FB-82 of wp_publisher). The
  coder's line allowed the stack's commands by their start, and nothing told
  the coder so: it ran commands with pipes and `&&`, an interpreter's path,
  `git -C`, and the reading tools the person's own instructions prescribe,
  and every one was refused without a word. It wrote code it never ran, or
  stopped.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | P1 | The coder runs no test: its code reaches the gates unrun | 9 | 7 | 3 | 189 |
  | P2 | The coder stops at its first refused command | 6 | 6 | 2 | 72 |
  | P3 | A wider line lets the coder run what its role must not | 3 | 7 | 5 | 105 |

  *Chosen:* the prompt says what passes — the plan's and the stack's
  commands as written, *git status*, *git diff* and *git log*, one command
  at a time, files read with the session's own file tools — and that these
  rules come before any other instruction about tools (P1, P2); the line
  adds *git log*; a consistency test keeps every git command of the prompt
  allowed by the line. *Not taken:* allowing pipes, readers and shells on
  the line — each one widens what the coder may run, per person (P3);
  dropping the person's own settings from the session — their model and
  environment settings live there too, and the prompt's precedence is enough.

- **Cost monitoring ships with the framework, optional** (2026-11-16).
  The cost of a product's LLM sessions was visible on one computer only,
  from a guide and a dashboard outside the framework. *Chosen* (D1 A): an
  optional companion, *monitoring/*, released with the framework — a later
  release labels each session by pull request and stage, and the dashboard
  that reads those labels must come with it. Every platform the guide
  serves elsewhere: macOS, Linux and Windows (D2 B). Switched on in the two
  *.env* files that name the sessions' commands, from QUICKSTART step 10
  (D3 A): one place, reaching every session the framework starts. *Not
  taken:* a repository of its own — a second version to keep in step with
  the labels; a description only, each team building its own — every team
  would meet again what the guide records (cumulative numbers, the first
  value *increase()* drops). The framework stays tool-agnostic: nothing in
  it depends on the companion.
- **The cost of a stage, from its first session to its last** (2026-11-19,
  Alex D24 A–D31 A). Every session counted per tab only, and the stack keeps
  15 days, shorter than a stage can run. *Chosen:* the sessions the
  framework starts carry qf.kind, qf.stage and qf.pr (D24), and qf.product,
  the product's repository name, set by the framework — the orchestrator's
  by its launcher — never by a person's *.env* or profile, which serve every
  product they work on (D88 A); the profile sets
  *qf.product=started-by-hand*, which the framework replaces, so a session
  started outside the launcher shows as one (D92 A); each adds one
  row to a ledger when it ends (D29 C), stored outside the clone where the
  person's *.env* names it, *QF_COSTS_DIR* (D30 B), its cost read from the
  session's own answer (D31 A): Claude's result object, the answer passed on
  as text so every reader stays as it is. A stage's cost is the sum of its
  rows whatever their age (D28 D); no limit yet, two weeks of watching first
  (D26 A); no pull request comment (D25 A). The ledger is a SQLite file Grafana
  reads with a pinned community data source (D33 A), so the dashboard shows
  it without the framework sending anything; the orchestrator is one row per
  session, no stage, written by the status line (D34 A), shown among the
  kinds, beside the stages' total (D35 A); each row names the LLM that ran it
  and how long, so sessions and hours compare every LLM (D36 A). Every name
  the dashboard colours has its own colour in every chart that shows it, and
  a chart colours one grouping only: the kinds of session in *Cost by kind*
  (D37 A), and in the live sections too, where the sessions are shown by kind
  and the person's own as the orchestrator (D38 A); the plan's window panels
  show their values only, sized by the panel (D39 B). *Not taken:* a longer store, by
  days or by size (holds every number long to keep a few totals); a total
  rolled up every 14 days (a missed run loses its days); a downsampling
  store (heavy for one computer); the cost asked from the stack at session
  end (needs it running and reachable, and misses the last numbers not sent
  yet); the readers taught Claude's object (one unwrap instead of five, and
  every other LLM's output read as it is); the ledger in the clone (lost
  with it) or committed (a commit per session, conflicts between machines);
  JSON lines (Grafana reads no file without a server in front); the totals
  sent to the stack (code that talks to it, nothing shown after 15 quiet
  days); the orchestrator split by stage (a stage marker and increases per
  stage, for a session that drives every stage); a kind split by LLM in one
  chart (a bar two things at once, its colour one); colours shared between
  groupings by meaning (one colour, two things).
- **Cost monitoring set up by role, every setting in a file** (2026-11-20,
  Alex D50 A–D56 A). The pilot's ledger stayed empty and nothing said why:
  the orchestrator's setting lived in a terminal's own settings, read when
  the tab opened; its status line was a remark in another section; every
  failure was silent. *Chosen:* the status line finds the ledger in the two
  *.env* files the sessions read (D50 A); the cost setup is numbered steps,
  the status line one of them (D51 A); where the row cannot be written, the
  status line says why, and the guide checks a row arrived (D52 C);
  QUICKSTART step 10 closes only once the agent finds its own row (D53 A);
  step 8 says one user runs a developer's clone, agent, watcher and secrets
  (D54 A); the person's own session reads its numbers' settings from a file
  too, the product's local Claude settings (D55 A); one guide per role,
  product developers and framework maintainers, beside one for the stack
  both share, the maintainer's with placeholders, since the repository is
  public (D56 A). *Not taken:* the settings in the shell profile (one more
  file, read only by tabs opened after it); the person's user settings for
  the numbers (they would reach the sessions the framework starts, which read
  the user's settings, and could replace their labels); one guide for both roles
  (the maintainer's second user is no product team's case).
  *Superseded in part* (2026-11-21, D61 A): D55 A placed the settings where
  Claude Code ignores them, see the next entry.
- **The own session's numbers from the shell profile** (2026-11-21, found
  verifying the pilot's dashboard; Alex D61 A). The pilot's own session sent
  nothing after 5.4.3: Claude Code ignores its telemetry settings in a
  repository's *.claude/settings.json* and *.claude/settings.local.json*
  (documented), and before, they had come only from lines typed into a tab,
  lost at its restart (S 6, O 10, D 6 — 360). *Chosen:* the person's shell
  profile, read by every new terminal, as a file; the status line stays in
  the product's local Claude settings, where it is read. The sessions the
  framework starts inherit the profile's values and take their own from
  their *.env*. Risk kept: a Claude started before the profile was changed
  sends nothing until it is started again — the guide's check shows it.
  *Not taken:* the person's user settings (their *env* reaches the sessions
  the framework starts after their *.env*, and would label each one as the
  person's); managed settings (one per computer, an administrator's file).
- **A fresh orchestrator session after each merged pull request** (2026-11-28,
  Alex D71 B, D72 A, D90 A). In the pilot 98 % of the tokens were the
  conversation read again on every turn, and the orchestrator, kept for days
  across many pull requests, was 72 % of the recorded cost. *Chosen:* the
  person starts the orchestrator through *tools/run_orchestrator_session_tool.py*,
  whose command the product's *.env* names
  (*QF_COMMAND_TO_START_ORCHESTRATOR_SESSION*); after each merge the agent's
  last action asks for a fresh session, which writes *.qf/sessions/restart*
  only when the pull request is merged into the branch and the feature
  document is newer than the merge (STATE_DOCUMENT_NOT_UPDATED), so the next
  session starts where it says. The launcher gives the session 20 s to
  finish its answer, notifies, ends it with the stop signal — which keeps its
  transcript, so the agent's own resume still works (tried on Claude Code
  2.1.326) — and only then offers 15 s to stay: while the session runs it
  owns the terminal. Restart only after a merge (D72 A), not on a context
  size. The launcher also gives the session its product's label (D88 A).
  *Not taken:* a notification only, the person typing */exit* (D71 A);
  a restart on context size; ending the session before the feature document
  is current.
- **A fresh session after every task, and short output** (2026-12-04, Alex
  D132 B). In Create_00 the orchestrator was 78 % of the cache reads, and a
  few long sessions most of them: one grew from 39k to 338k tokens over 126
  steps without compacting, so its later steps each read about 300k again
  (30 M in all). What entered it was the agent's own output (about 58 %),
  command output (26 %) and files read (17 %). *Chosen:* the orchestrator
  also asks for a fresh session after each task of its feature document and
  after recording a stage (*--request-restart --done*, refused until the
  document was updated in this session, *.qf/sessions/started*): an
  estimated 40–60 % fewer cache reads. And it keeps the conversation small:
  a large file found first and read in parts, a log's failing part only,
  GitHub's fields with *--jq*, and the framework's state and gates with
  *--brief* — one line per finding, every finding kept, messages cut at 160
  characters; a retry names its findings the same way. *Not taken:* RAG for
  the building sessions — it shrinks only the files read, mostly files the
  agent must change whole (about 5–10 %); restarts only, measured first —
  both together lose only the split of what each saved.

### A.2 Diagram and requirements stages — stages 1 and 2

- **The clarify session is told its files** (2026-11-19, FB-93 of
  wp_publisher; Alex D41 A, D42 A). The prompt named no file, the read-only
  command line lets a session read files but not list a folder, and the
  setup's own layout puts them under *docs/*: the session guessed names,
  found none and answered in prose, and the launcher reported success — 1 of
  1 runs in the pilot since the launcher, stage 2 stopped (S 8, O 9, D 3 —
  216, high); a session that read nothing and answered no questions would
  have marked every criterion checked unnoticed (S 8, O 3, D 9 — 216).
  *Chosen:* the prompt names every file the folder holds, as the describe
  sessions' do, for any LLM and any layout; the launcher fails when the
  answer is no list of questions, naming the problem. Risk kept: a session
  that names no question without reading — nothing proves it read; named
  files remove the cause. *Not taken:* the files' text in the prompt (a
  large prompt for many requirements); a listing right on the command line
  (one LLM's flag, and the session still has to search); no check (the gate
  red, the launcher saying it worked).

- **Acceptance criteria state their case** (2026-10-05). *Chosen:* happy,
  edge, error, with the happy case always required and an edge or error case
  for criticality high. *Not taken:* the method's "full" depth as the trigger
  — it is not recorded, so not deterministic.
- **Two levels of diagram** (2026-10-16, O4, from the product team's FB-16
  and FB-17). A stage 1 diagram serves two needs: **people understand the
  system at a glance**, and **requirements are derived from it**. *Chosen:*
  O4 — both levels derive requirements, at different depths: the picture
  (architecture, workflow, dataflow, lifecycle) gives the system-level
  requirements, the feature's sequence diagram the software-level ones, each
  refining a system-level one. It covers every element of both drawings,
  derives a step once, and completes the system → software tree that SWE.1
  BP2 already asked for (ASPICE's SYS.2 → SWE.1 split, the zoom of the C4
  model). *Not taken:* O1 — one diagram serves both needs, every element of
  every diagram covered at one level: a flow drawn as a picture and as a
  sequence doubles its requirements; O2 — the picture is never a source and
  the type decides: simplest, but the picture is never checked against the
  requirements; O3 — the role declared per diagram (*role: overview*):
  flexible, but marking a diagram *overview* turns its coverage off, a way
  around the derivation; O5 — only sequence diagrams drawn, the picture
  generated from them: needs a generator the diagram plugin does not have.
  → § 5 stages 1 and 2, rules 17–20; SWE.1 BP1, BP2.
- **What the person approves** (2026-10-17, from the product team's FB-18 and
  FB-19). The purpose: **the person approves what they can actually read,
  and exactly that** — readable (a picture, a table, not raw JSON or YAML),
  the same (provably what the repository holds and the work is built from)
  and findable (every later reviewer sees what the approver saw); at a
  re-approval, what changed is visible. The scales and the rule are those of
  configuration management (A.9); the ratings start from the framework
  before this analysis (no review page, the pictures in Archify's ignored
  working folder). Revised after the team's first use (FB-20 to FB-23): the
  diagrams are reviewed on their pictures, with no page of their own; the
  requirements' page takes the layout of the team's template; an approval
  is refused on a stale page; and the requirements' approval rests on the
  diagrams. Revised again for FB-57: a change to a diagram's rules or wish
  links, which no picture shows, was approved unseen (O 5, S 7, D 6 —
  210), so the diagrams have a review page after all — their pictures in
  place, with the rules and the wish links, changes marked — held to the
  same rules as the requirements' page.

  | # | Scenario | O | S | D | Risk | Decision | Residual |
  |---|---|---|---|---|---|---|---|
  | F1 | The view lives outside the repository | 10 | 5 | 9 | 450 | Pictures and the review page committed (rules 21, 22) | low |
  | V1 | The architect reviews raw JSON or YAML and misses a wrong element or requirement | 9 | 7 | 7 | 441 | The pictures at checkpoint 1, the review page at checkpoint 2, laid out to be read (rule 22) | low |
  | F2 | The approval does not name the view | 10 | 4 | 9 | 360 | The approval covers the pages (rule 25) | low |
  | V4 | At a re-approval nothing shows what changed | 8 | 6 | 7 | 336 | Changes marked word by word against the previous approval's commit (rule 23) | low |
  | S1 | The view is stale: the work changed after it was rendered | 6 | 7 | 8 | 336 | Review page re-rendered and compared by a gate; a picture older in git than its diagram reported (rules 21, 24) | low |
  | D1 | A diagram changes after checkpoint 2 and the requirements no longer say what it means | 6 | 7 | 7 | 294 | The requirements' approval covers the diagrams; the page names those changed (rules 23, 25) | low |
  | S2 | The view is written or edited by hand | 5 | 7 | 8 | 280 | As S1 | low |
  | S4 | An approval is recorded on a page the files no longer render | 4 | 8 | 8 | 256 | The approval is refused (rule 24) | low |
  | V2 | Software-level requirements not shown under the system-level one they refine | 7 | 6 | 6 | 252 | The table is the refinement tree (rule 22) | low |
  | V3 | A field is not shown | 5 | 5 | 6 | 150 | Every field shown, a framework test (rule 24) | low |
  | S3 | The picture looks faithful but is wrong (the plugin draws it) | 3 | 7 | 7 | 147 | Accepted: the gates check the elements behind it | 147 |
  | S5 | The view is not deterministic | 6 | 3 | 3 | 54 | Low; closed by rule 24 all the same | — |

  *Out of scope:* the source changed after the approval (already withdrawn by
  the approval's hashes, APPROVAL_OUTDATED); the later checkpoints over files —
  the stack, the release — whose files are short and readable as they are.
  *Not taken:* the page left uncommitted and rendered on demand, which leaves
  the pull request's reviewers without it; the team's two-step flow — a
  committed review model with a hash per requirement, three hashes in the
  approval and three findings — whose model file, drift check and field
  check repeat the byte comparison, the approval's hashes and a framework
  test; re-rendering the pictures in CI, which needs the plugin there;
  pictures drawn by the framework from *diagram.v1*, far poorer than the
  plugin's and so not understood at a glance; the plugin's receipt with the
  spec's hash, which holds paths of the developer's machine and a random id.
  Each picture costs about 800 KB of history per render, accepted for a
  picture every reader can open. The team's local snapshot as the baseline
  before the first approval is not taken: a mutable file on one machine.
  Nor is a page of the diagrams' elements and wish links: it repeats the
  pictures in a form nobody reviews by, and the wish links are checked by
  the gates. Nor the reason for a change taken from the plugin's change
  summary, which is a report, not a file.
  → § 5 stages 1 and 2, rules 21–25.
- **Correcting an approved input** (2026-10-22, from the product team's
  FB-39). The purpose: **an approval is a decision on the input, not a stamp
  on work already built from it**, and **an approved input found wrong can
  be corrected**, approved again, with what was derived from it reviewed
  again (rule 25). Checked against the first commit of the derived work, the
  order made every later approval too late, so no correction could pass, at
  checkpoints 1, 2 and 3. Rated from plain git, without the framework's
  measures.

  | # | Scenario | O | S | D | Risk | Decision | Residual |
  |---|---|---|---|---|---|---|---|
  | S1 | Work derived before the first approval; the approval stamps it | 7 | 7 | 6 | 294 | The first approval at the checkpoint precedes the first derived file (APPROVED_TOO_LATE); since v4.0.0 the flow itself: the derived work starts on the main branch after the checkpoint's merge, and work brought into the checkpoint's pull request is in front of the architect | low |
  | S4 | A correction approved, the downstream review skipped | 6 | 7 | 7 | 294 | Already closed: the downstream approval hashes its input (APPROVAL_OUTDATED); a journey test walks the whole correction | low |
  | S5 | Commit dates rewritten by a rebase, amend or cherry-pick make a late approval look on time | 5 | 5 | 8 | 200 | The author date, which they keep; since v4.0.0 no date is compared: the merge's place in the history counts | — |
  | S3 | Derived work edited before the corrected input is approved | 7 | 4 | 6 | 168 | Accepted: the downstream checkpoint reviews it against the corrected input | 168 |
  | S2 | A correction can never be approved | 8 | 9 | 2 | 144 | Only the first approval is ordered; a later one covers the current content | low |

  *Not taken:* a chain — each downstream approval dated after the upstream
  one it rests on — which narrows only S3, a medium risk, for a new rule in
  two gates; the order against the derived work's last change, which forces
  a commit when a correction changes nothing downstream and passes work
  derived before the approval once it is touched again; the commit graph
  instead of dates, which a squash merge folds into one commit.
  → § 5 stages 1 and 2, rule 25.
- **The architecture diagram at stage 1** (2026-10-23, following the
  product team's FB-38). The purpose: **the parts that become the
  components at stage 3 are on the diagrams the architect approves at
  checkpoint 1**, so the sequence participants, the requirements and the
  components name the same parts from the start. Any system-level picture
  used to do at stage 1; stage 3 then found the architecture diagram
  missing, two checkpoints late. S1–S3 rated as they were; S4–S6 the cost
  of requiring the diagram. The architect rated S1's occurrence 7: agents
  draw one picture.

  | # | Scenario | O | S | D | Risk | Decision | Residual |
  |---|---|---|---|---|---|---|---|
  | S1 | The architecture diagram is first drawn at stage 3: the approved diagrams change, checkpoints 1 and 2 again | 7 | 6 | 5 | 210 | Required at stage 1 (NO_ARCHITECTURE_DIAGRAM) | low |
  | S5 | A workflow beside the architecture diagram draws the same hand-over twice, doubling system-level requirements | 5 | 5 | 5 | 125 | Accepted: rule 20 and checkpoint 1 keep each picture to its own hand-overs | 125 |
  | S2 | Participants named with no architecture diagram to compare against, found at stage 3 | 4 | 6 | 5 | 120 | Closed with S1: the participant check always has its reference | low |
  | S3 | The architecture's nodes bring new system-level requirements late | 5 | 5 | 4 | 100 | Closed with S1 | low |
  | S4 | A product of one part draws a one-node diagram to pass | 3 | 2 | 1 | 6 | Accepted | 6 |
  | S6 | A product past stage 1 without an architecture diagram turns red | 1 | 6 | 1 | 6 | Accepted: a required migration | 6 |

  *Not taken:* keeping any system-level picture enough and leaving S1 to
  stage 3, recoverable since rule 25 works (FB-39) — rejected once S1 was
  rated high; the architecture diagram derived from the workflow, which
  needs a generator the diagram plugin does not have.
  → § 5 stages 1 and 2, rules 17, 18 and 26.
- **Unclear criteria settled at checkpoint 2** (2026-10-26, Alex). The
  tester, the coder and the reviewer agent run the same model on the same
  text, so a criterion that can be read two ways is read the same wrong way
  by all three; tests and code then agree, both wrong, and a lower-rated
  requirement never reaches the person again (risk A of *The reviewer's
  independence*, Appendix A.8 — 252). *Chosen:* before checkpoint 2 a session
  that sees only the requirements, the glossary and the approved diagrams
  flags each criterion whose readings would need different tests — one that
  passes for one reading fails for the other; wording alone is never
  flagged. Each reading is checked against the other requirements, a
  conflicting one marked or left out; an unclear term is asked once, on the
  glossary term, and its answer fixes every requirement using it. The
  questions sit in the requirement's row of the review page, each reading
  with a short example (✗ ✗ ✗ → locked), a last option *neither: the
  requirement goes back to be rewritten*, and a proposal that names its
  source — a diagram message, another requirement, a term — or *no proposal*
  when nothing approved decides it. In the terminal the agent asks one
  question at a time; the person answers only with a listed number, or Y to
  accept the proposal (no Y without one); anything else asks again. The
  agent rewrites each criterion to the reading chosen and renders the page
  again, which shows it marked changed and the question settled, *proposal
  accepted* or *proposal changed*; the approval is proposed the same way and
  refused while a question is open. An answer stays with its criterion: a
  later checkpoint 2 asks only about criteria changed since. Risk A falls to
  O 4 — 168, with the expected cases of Appendix A.8 to 112. Risks kept: the
  person accepts proposals without reading — S 7, O 4, D 5 (the options come
  before the proposal, each with its reason; the record shows how often the
  proposal was taken) — 140; a criterion every session reads the same wrong
  way is not flagged — S 7, O 3, D 6 — 126. *Not taken:* free-text answers —
  an answer the agent could misread; answers on the page itself (a script
  and a copy step), a local server (a process to run) or on the host like
  checkpoint 4 (checkpoint 2 lives in the product's files); an *accept all
  proposals* key — the rubber stamp the check exists to prevent.
  Revised after the first change request (FB-58, FB-59): the check sent
  27 questions, most with a conventional answer, and 9 with no proposal
  though the build had settled them; the person asked why the agent made
  no decision itself. The person ticking through trivial questions
  without reading — O 9, S 7, D 8 — 504 — outweighs the rubber stamp of a
  list. *Chosen:* a proposal may name *convention* — the behaviour every
  tool of the kind has without being told — and the questions with a
  proposal are accepted in one list with Y, any one opened by number;
  those without are asked one at a time. The list's own risk — a risky
  reading accepted unseen in a batch (Alex, 2026-10-26) — is met by a
  summary in plain words of what was accepted, the risky ones first with
  why, shown before anything is rewritten; any answer can be given again
  before the final decision. A criterion unchanged since the
  latest approval of checkpoint 2 counts as checked, so a change request
  checks only what it changed; a rewritten criterion is checked for the
  wording the rewrite added only; the questions are numbered in the page's
  order. *Not taken:* the build as a source — the check would see what
  was built, the reading it exists to question; an answer by the agent
  itself — a reading the person never saw.
  Revised again (FB-60): each rewrite raised a new round one edge case
  deeper, some without a proposal where a convention settled them, the
  same convention asked once per criterion — rounds that end only when the
  check runs out of edge cases, O 9, S 7, D 6 — 378. *Chosen:* the check
  asks only what the author or a system next to the product would notice
  and a careful builder could build either way; it proposes a convention
  also when unsure — the summary marks it and it can be answered again —
  and *no proposal* only when the readings are equally likely; one rule
  settling several criteria is one question, the others named under
  *also*; and a criterion is checked again once after its rewrite — one
  settled at two texts since the latest approval counts as checked when
  rewritten again, its new wording marked on the page. Risks kept: an edge
  case someone would notice is judged unnoticed and not asked — S 7, O 3,
  D 6 — 126; what a third round would have found is built unasked — S 6,
  O 3, D 5 — 90. *Not taken:* listing the unasked edge cases as
  assumptions — the summary would carry the noise the change removes.
  Revised (FB-61): the summary named each answer by requirement ID and
  criterion number, with glossary terms unexplained, so the person could
  not follow what they kept — the risk it exists for, back at S 7, O 8,
  D 6 — 336. *Chosen:* the check writes, with the readings, the situation
  the person is in and what each reading means for them, in their words,
  no ID and no term without its plain meaning; the summary tells each
  answer in that order, the requirement's statement and ID last. *Not
  taken:* the agent retelling the summary itself — a retelling the person
  cannot check against the record.
  → § 5 stages 1 and 2, rule 27.

### A.3 Architecture stage — stage 3

- **Testability: ports** (2026-10-09, D5 option A). *Chosen:* *implementations*
  (real and double) on the interface, which already is the port; no separate
  port block. The other options were not recorded.
- **Testability: entry point** (2026-10-09, D6 option A). *Chosen:* one
  *composition_root* per component, since a component is what gets started.
  The other options were not recorded.
- **Testability: externals** (2026-10-09, D7 option A). *Chosen:* external
  interfaces need a real implementation and a double too — they are where an
  isolated test cannot reach the real thing. The other options were not
  recorded.
- **Modes as data** (2026-10-09). *Chosen:* *modes* and *concurrency* in
  *component.v1*. *Not taken:* a state diagram, which would have to be drawn
  and approved at stage 1, before components exist.
- **Where the suite commands live** (2026-10-19, FB-31, D1 option A).
  *Chosen:* in the verification plan, each in its level's section, written
  with that level's tests and agreed at the pull request; the stack holds
  only the tools. *Not taken:* B — a file of their own written at stage 3
  and covered by the checkpoint-3 approval, which keeps the architect
  approving how the product is tested, a decision that is not theirs.
- **Areas the framework gives** (2026-10-19, FB-32, D2 option A). *Chosen:*
  version control, CI/CD, task management, requirements engineering and the
  diagram tool are areas of the stack like any other, each checked against
  what the framework knows (the host, the slots); documentation is an
  ordinary area, since the framework fixes no tool for it.
  *Not taken:* B — left out of the stack and listed once in this document,
  which leaves the architect an incomplete picture.
- **The stack's source** (2026-10-19, D3 option A). *Chosen:* YAML rows, one
  per area, rendered as an *Area · Tool · Status* table for checkpoint 3 and
  the pull request. *Not taken:* B — the Markdown table as the source, which
  cannot hold commands and patterns and would have to be parsed.

### A.4 Detailed design stage — stage 4

- **Who agrees the design diagrams** (2026-10-09, option B). *Chosen:* agreed
  at the pull request. *Not taken:* A — units drawn into the stage-1
  diagrams, so the architect draws every unit before any requirement exists;
  C — a sixth checkpoint, which puts the architect on every component change.
- **Review of detailed designs** (2026-10-09). *Chosen:* the reviewer agent
  plus the sample, as for any feature pull request — now a person when the
  design is important or risky (§ 5 stage 9, rule 14). *Not taken:* a person on
  every detailed design (a bottleneck); dropping the sample for feature pull
  requests (agents reviewing agents are not independent).
- **Code in its own stage** (2026-10-09, option B). *Chosen:* stage 4 designs,
  the tests come next, the code after them. *Not taken:* A — design and code
  in one stage, which builds the unit before its test.
- **One gate per level** (2026-10-09). *Chosen:*
  *check_detailed_design_contract_gate*. *Not taken:* extending
  *check_design_contract_gate* with stage-aware logic.
- **Diagram files** (2026-10-09, D1 option A). *Chosen:* one structure and one
  sequence diagram per component, named after it. *Not taken:* B — a folder
  per component with several sequence diagrams, needing a recursive adapter
  and a new *derived_from* form.
- **Who draws them** (2026-10-09, D2 option A). *Chosen:* the diagram plugin
  (Archify), loaded next to the method. *Not taken:* B — the method writing
  Archify JSON itself.
- **Unit IDs** (2026-10-09, D3 option A). *Chosen:* unique in the product.
  *Not taken:* B — unique per component with qualified markers
  *@unit[&lt;component&gt;/&lt;id&gt;]*.
- **Interactions** (2026-10-09, D4 option A). *Chosen:* participants are units,
  calls and messages agree both ways. *Not taken:* B — participants only;
  C — each message also mapped to an architecture flow, needing a new link.
- **A second plugin at a stage** (2026-10-09, D8 option A). *Chosen:*
  *also_slots* in the manifest, checked by the preconditions. *Not taken:* B —
  the method asking for the plugin with nothing in the manifest.
- **What the method takes from Gentle-AI** (2026-10-09, D9 option A).
  *Chosen:* only "read the existing code and patterns first". *Not taken:*
  B — a testing-strategy table per unit (writes SWE.4's plan twice); C —
  nothing.
- **When a sequence diagram is needed** (2026-10-09, D10 option A). *Chosen:*
  once a unit calls another. *Not taken:* B — always, forcing empty diagrams.
- **Structure diagram edges** (2026-10-09, D11 option A). *Chosen:* edges are
  the calls, both ways. *Not taken:* B — edges ignored; C — a structure
  diagram without edges.
- **A change request on a built product** (2026-10-29, FB-63). A stage done
  record never went outdated, so after change request #37 added and rewrote
  requirements the product went straight to checkpoint 4 with none of it
  built (S 7, O 6 — every change request on a built product, D 6 — new
  requirements caught only at stage 8, rewritten criteria only by review:
  RPN 252). *Chosen:* stages 4 to 7 (*built_from_requirements* in the
  manifest) are done only while no requirement was added or changed since
  their latest record, compared with the requirements at the record's commit;
  the resolver makes the first of them the current stage again, naming the
  requirements and the components that meet them, its work still enforced;
  each is recorded again, naming them. When git cannot show the record's
  commit, the record counts. *Not taken:* withdrawing the records per
  component (the resolver walks stages, not components; the reason names the
  components); a gate tying each requirement to a unit (unit.v1 has no link
  to requirements; SWE.6 checks them at stage 8); a decision record per
  changed requirement before the detailed design is recorded again (v3.8.0,
  dropped in v3.8.1, FB-64: most changes hold no choice, so a critical one
  became a card that asks nothing — the decision records gate already keeps a
  critical choice the person's); a requirement counted as served when the
  design names it since the record (FB-64's proposal: a second text search
  for one check, and an already-named requirement would never count).
- **A change request's new requirements before its architecture** (2026-11-14,
  FB-76). The merge of a change request's checkpoint 2 turned the main branch
  red: its new requirements were met by no component of the finished
  architecture, and every other pull request — a framework bump too — failed
  until the change's architecture merged (S 8, O 7 — every change request
  that adds a requirement, D 1 — the red shows at once: RPN 56; the cost is
  every product blocked for the length of a change). *Chosen:* the architecture follows the
  requirements as stages 4 to 7 do, and in a stage following the
  requirements, a finding that names a requirement added or changed since
  its latest record is reported until the stage is recorded again; every
  other finding stays enforced, and every finding while a release is
  proposed. *Not taken:* the whole reopened stage reported (FB-76's
  proposal) — an unrelated break of its work would pass every pull request
  until the record; *qf/merge* refusing checkpoint 2 while its merge would
  leave main red (FB-76's alternative) — the architecture is derived from
  the approved requirements only after that merge, so the change could never
  proceed.
- **A change request's new unit before its tests** (2026-12-04, Alex, D129
  A, FB-15). A change request that added a unit to a built component's
  design could not deliver its design: the finished stage 5 failed at once on
  the unit's missing stub and test, so the stage 4 pull request never turned
  green (S 8, O 6, D 2: RPN 96). *Chosen:* as for a changed requirement
  (FB-76), a finding naming a unit added or changed in the detailed design
  since a later stage was recorded done is that stage's work to come,
  reported until it is recorded again; every other finding stays enforced,
  and every finding while a release is proposed. *Not taken:* every unit of a
  component meeting a changed requirement (FB-15's proposal) — it would hide
  findings of units the change never touched; stages 4 to 6 of a change
  request in one pull request — it changes the delivery desk for one case.
- **Who decides a design choice** (2026-10-29, Alex, D1–D3 A). *Chosen:* the
  person only when a critical requirement depends on it — criticality high,
  or kind security, as checkpoint 2 approved — asked as the one card with a
  proposal; never again what they answered (a record that changes it
  supersedes it, its choice shown as *Before*); every other choice the
  agent's, written down in the decision records (*decided_by: agent*, the
  requirements, why not critical, where in the work), all four kinds on one
  decisions page, nothing folded, each agent decision with a *Change this*
  link that opens a change request filled in. *Not taken:* a box per changed
  requirement at checkpoint 4 (clicks on what no critical requirement needs);
  a separate log for the agent's decisions (a second place and form);
  reversal only by a change request written by hand.

### A.5 Unit construction and verification stages — stages 5 and 6

- **Where code and tests live** (2026-10-10, D1 option A). *Chosen:* *qf.v1
  code_dir* and the stack's test-file pattern. *Not taken:* B — scanning the
  whole repository (docs and fixtures); C — a fixed *src/&lt;component&gt;/tests*
  layout.
- **How test first is proven** (2026-10-10, D2). *Chosen:* an independent
  tester with stubs, and a red run on the test-only commit. *Not taken:* A —
  one plugin writing tests then code, the gate replaying every commit (the
  same agent knows the code it will write, and nothing stops a test being
  weakened later); B — order only, without checking the tests failed; C — the
  order read from commit messages, on the plugin's word; mutation testing
  (heavy, and outside TDD); content-only checks, which never see a test fail.
- **Product commands in the framework's CI** (2026-10-10, D3 option B).
  *Chosen:* Python fixture products run with pytest. *Not taken:* A — a JDK
  and a build tool in the framework's CI; C — switching the example to Python,
  which breaks its approved stack.
- **Result formats** (2026-10-10, D4 option A). *Chosen:* JUnit XML and
  Cobertura XML. *Not taken:* B — a translator per tool format from the start.
- **The verification plan's form** (2026-10-10, D5 option A). *Chosen:*
  Markdown with a YAML block. *Not taken:* B — a plain YAML file.
- **The folder layout** (2026-10-10, D6 option C). *Chosen:* the component's
  id as one path segment, at any depth. *Not taken:* A — the coder decides,
  unchecked; B — the tester decides, unchecked; D — no rule. The rigid
  *src/&lt;module&gt;/tests/* layout was not taken either: it fights the stacks'
  own layouts.
- **Two stages, not two turns** (2026-10-10, D7 option A). *Chosen:* tester
  and coder as stages 5 and 6. *Not taken:* B — one stage with a list of
  turns (a new manifest field and logic in five tools); C — the order written
  only in the rulebooks, which nothing tests.
- **The rulebooks of stages 5 and 6** (2026-10-10, D8 option A). *Chosen:*
  three rulebooks, the environment, logging and security ones in rounds of
  their own. *Not taken:* B — the unit rules inside the suites rulebook; C —
  all six at once.
- **Which commits the history gates read** (2026-10-10, D9 option A).
  *Chosen:* the pull request's, *base..head*. *Not taken:* B — the whole
  history on every run.
- **Finding the test-only commit** (2026-10-10, D10 option A). *Chosen:* from
  its files. *Not taken:* B — from commit messages, on the plugin's word.
- **Tying a result to its test** (2026-10-10, D11 option A). *Chosen:* by the
  test file's path. *Not taken:* B — every test name containing its unit ID,
  which cannot tell a new test of a unit from an old one, and forces a naming
  rule languages do not allow.
- **Tool versions** (2026-10-10, D12 option A). *Chosen:* read from the tool
  with *version_command*. *Not taken:* B — trusting the declaration.
- **Running each command** (2026-10-10, D13 option A). *Chosen:* once per
  tree, kept and shared. *Not taken:* B — each gate runs what it needs.
- **Code files** (2026-10-10, D14 option A). *Chosen:* named by the stack's
  *code_files*. *Not taken:* B — every file under *code_dir*.
- **What red means** (2026-10-10, D15 option B). *Chosen:* a failure or an
  error. *Not taken:* A — a failure only, which makes every null-returning
  stub a finding.
- **Coverage grain** (2026-10-10, D16 option A). *Chosen:* the whole report.
  *Not taken:* B — per component.
- **Environment, logging and security after the core** (2026-10-10, D17
  option A). *Not taken:* B — before the core test-first path.
- **Environment read patterns** (2026-10-10, D18 option A). *Chosen:* in the
  stack. *Not taken:* B — in *quality_framework_config.yaml*.
- **Declaring the variables** (2026-10-10, D19 option B). *Chosen:*
  *env_variable.v1* records. *Not taken:* A — *.env.example* with comments
  (cannot carry *required* and valid values reliably); C — records plus a
  generated *.env.example*.
- **Testing the variables** (2026-10-10, D20 option A). *Chosen:* a test per
  required variable, written first by the tester. *Not taken:* B — one
  configuration test by the coder, breaking test first.
- **Declared versus read** (2026-10-10, D21 option A). *Chosen:* both ways.
  *Not taken:* B — read → declared only.
- **When variables are declared** (2026-10-10, D22 option A). *Chosen:* with
  the detailed design. *Not taken:* B — by the tester with its tests; C — at
  the architecture stage, sealed at checkpoint 3.
- **Trust boundaries** (2026-10-10, D23 option A). *Chosen:* the product's end
  of an external interface. *Not taken:* B — a *trust_boundary* flag on
  components; C — both. *Extended* (2026-11-21, D62 A): also the end that does
  not run untrusted of an interface with one that does, below.
- **Choosing security templates** (2026-10-10, D24 option A). *Chosen:* the
  external interface names them. *Not taken:* B — inferred from the direction
  (cannot tell stored data); C — all five on every boundary.
- **Trust boundaries inside the product** (2026-11-21, FB-9 and FB-10 of
  TBO-STUDIO; Alex D62 A, D63 A). A frontend in the visitor's browser is a
  component of the product, so its calls to the backend are internal and no
  gate required their security tests, though anyone can make them (S 8, O 7,
  D 5 — 280, high); and an edge between two external actors had to name
  templates no gate could require (S 3, O 4, D 2 — 24). *Chosen:* *runs_in:
  untrusted* on the component; an interface crosses a trust boundary when an
  end of the product meets an external end or one that runs untrusted, and
  names templates exactly then, checked by check_design_contract_gate, since
  the schema cannot see the ends' roles. *Not taken:* a mark on each
  interface (set again for every new one, and silent on which end is tested);
  the reviewer only (the risk stays); an empty template list (an external
  interface with an end of ours could then name none).
- **A check dropped openly** (2026-11-21, FB-96 of wp_publisher; Alex D66
  A). A change request retired a value a test still asserted on; the
  tester's fix dropped that one assert, and the gate refused it at every
  retry, since a changed test of a built unit keeps its checks — while
  removing the test and adding it again under a new name passed (S 8, O 6,
  D 2 — 96). *Chosen:* a *Drops-check: &lt;test&gt; — &lt;reason&gt;* line in
  the commit's message lets the named test lose checks, and makes it a
  weakened test a person reviews; a new test keeping only a part of the
  checks of one an earlier commit of the pull request removed is that test
  loosened unless named. *Not taken:* the coder's report as the proof (in
  *.qf/sessions*, ignored and absent in CI); refusing at stage 5 an assert on
  a value the commit removes from the fixtures (guesswork, one language).
- **Where templates live** (2026-10-10, D25 option A). *Chosen:* a catalog of
  checklists in the framework. *Not taken:* B — template code kept by the
  product; C — code templates per language shipped by the framework.
- **Who writes security tests** (2026-10-10, D26 option A). *Chosen:* the
  tester, first, as unit tests. *Not taken:* B — a separate *security* suite at
  stage 6.
- **Checking security tests** (2026-10-10, D27 option A). *Chosen:* per
  component. *Not taken:* B — per interface, needing a marker naming it.

- **Which tests run on a change** (2026-10-15, Alex: D1 option A plus a full
  run). *Superseded* by *Fast by design* below (2026-10-18): CI runs every
  test on every change, and the selection serves the coder's own loop.
  *Chosen:* selection by the traceability markers the products already
  carry (*@unit*, *@component*, *@flow*, *@sdoc*), falling back to every test
  for a change that traces to nothing, with one required full run on the
  release commit — simple, the same for every language, and readable by an
  auditor (changed file → marker → test). Rated against that full run, its
  cons are low: a change reaching code two steps away, or a wrong marker, is
  caught at the release; shared code without a marker and coarse markers cost
  time, never a missed test; coverage is measured on the full run. *Not
  taken:* B — the stack's own impact tool (pytest-testmon, Nx, Bazel,
  Gradle), different in every language; C — the layered model of large
  companies (a full run after every merge, a nightly run, a gate tracking
  missed failures, the stack's build graph, flaky-test quarantine). Each of
  C's parts pays off only past a measured trigger: more than about 30 % of
  changes falling back to every test with a full suite over 15 minutes (a
  build graph); many merges between releases, so a failure at release names
  no single merge (a full run after merge); releases weeks apart (a nightly
  run); tests that fail and pass without a change (quarantine). Running every
  test on every change was not taken either: about 19 minutes per change for
  the framework's own suite of 883 tests.

- **Fast by design** (2026-10-18, Alex: D1 A, D2 A, D3 A, the default
  budgets). The purpose: **every change gets a verdict that is trustworthy
  and fast because of how the tests are designed, not because tests are
  skipped** — minutes per change, the full suite affordable on every change,
  each behaviour proven once at the lowest level that can show it, and the
  suite kept fast as the product grows. What must be tested stays with the
  traceability gates; here it is the constraint. The framework's own suite is
  the first product: 21 minutes for 966 tests, 62 % of it in 25 scenarios
  that re-test the gates' rules through the whole flow. The ratings start
  from the framework before this analysis (selection on a change, a full run
  at the release, no budget, nothing measured); agents write the tests, which
  raises occurrence.

  | # | Scenario | O | S | D | Risk | Decision | Residual |
  |---|---|---|---|---|---|---|---|
  | E8 | Slowness unseen: no budget, no times recorded | 9 | 5 | 9 | 405 | A time budget per level, measured from the suites' JUnit times; over budget fails (M1) | low |
  | E2 | The same behaviour tested at several levels | 8 | 5 | 8 | 320 | Each level tests only what a lower one cannot show (M2); the budget makes a repeat costly | medium: judged by the reviewer |
  | E1 | The suite grows without bound | 9 | 5 | 7 | 315 | The budget (M1) | low |
  | E9 | Selection hides slowness until the release run | 7 | 6 | 7 | 294 | The full suite on every change (M3) | low |
  | E3 | Logic tested through a slow level | 7 | 5 | 8 | 280 | As E2 | medium: judged by the reviewer |
  | E5 | Tests that can only run one after another | 8 | 5 | 5 | 200 | Suites run in parallel by default (M3); the budget shows the rest | low |
  | E4 | Heavy fixtures: the whole environment built per test | 7 | 4 | 7 | 196 | Accepted: the budget shows them | 196 |
  | E10 | The coder reruns the whole suite on every edit, or skips it | 5 | 4 | 8 | 160 | Accepted: the selection serves the coder's loop (rule 30) | 160 |
  | E6 | Flaky tests: timing, order, the machine | 5 | 6 | 5 | 150 | Accepted: tests are hermetic | 150 |
  | E7 | Real outside services in low-level tests | 4 | 6 | 5 | 120 | Accepted: ports and a composition root (testability) | 120 |

  The default budgets, on CI and with about twice the headroom a healthy
  suite needs: the unit suite 2 minutes and each unit test 0.5 s, the
  integration suite 5 minutes, the software suite 10 minutes; a product may
  tighten them, and loosen one only with a reason. *Not taken:* a budget
  overrun only reported (D1 B), which leaves E8 as it was; the selection kept
  on CI (D2 B), which keeps E9; a gate counting tests per level (D3 B), a
  proxy agents can game while the budget already bounds the cost. The
  framework's own full suite has a budget of 600 s on CI (Alex, D1 A, D158):
  GitHub's machines differ about 1.8 times in speed; a 300 s budget failed a
  run of 312 s whose tests all passed, and a 420 s one runs of 421 and 430 s.
  → § 5 unit stages, rules 30–33.
- **Code files that implement no unit** (2026-10-25, FB-50). The
  composition root, where the architecture puts it, and a package's
  *__init__.py* could meet no rule: without a marker MISSING_UNIT_MARKER,
  with one UNIT_OUTSIDE_COMPONENT, and stage 6 could not pass. Taken: both
  need no marker — the composition root's file, resolved from the
  architecture's *composition_root*, and a file with no code (empty, or a
  docstring alone). Risk kept: logic hidden in the composition root, no unit
  tracing it — S 6, O 4, D 4 (the coverage of the unit suite still counts
  it, the reviewer agent reads it, the coder's method says logic belongs in a
  unit) — 96. *Not taken:* the composition root as a unit of its own in the
  detailed design — a unit with no behaviour of its own to design or test,
  still outside its component's folder, so a second exception to the folder
  rule instead of this one. → § 5 unit stages, rule 14.
- **Tests judged one by one** (2026-10-25, FB-51). The red run judged a
  whole test file, so once a unit's code existed a new or changed test of
  that file failed the gate through its unchanged neighbours: no review
  finding or change request could be fixed test-first. Taken: a test is
  judged at the last test-only commit that changed its lines, found by its
  name. Risks kept: a changed test taken for unchanged — its behaviour
  changed through a helper inside another test's lines — S 7, O 2, D 4 (that
  other test is judged instead, and code changed before the first test needs
  a failing test) — 56; an unchanged test taken for changed, a false TEST_NOT_FAILING —
  S 4, O 3, D 2 (the finding names the test) — 24. *Not taken:* comparing
  the red runs of the commit and its parent — a second run per commit, and
  a test that passes on both is still not told apart from a new one; a new
  test file per change — a removed or changed test stays in the old file,
  and one unit's tests spread over files. → § 5 unit stages, rule 18.
- **A test's own code** (2026-10-26, FB-52). Comparing a test's lines with
  the parent's, cut by the new commit's names, made a renamed or removed
  test's neighbour changed; and any change before the first test judged every
  test, so a new assumption in a docstring or a test double following a
  changed interface failed the gate on a built unit. Taken: a test changed
  when the commit's diff changes code among its lines; blank lines, comments
  and docstrings change nothing; a test removed between two others changes
  neither; code changed before the first test needs one of the file's tests
  to fail on that commit. Risks kept: a fixture change that weakens tests
  while another test of the file fails — S 7, O 2, D 4 (the reviewer agent
  reads the tests' diff) — 56; lines removed at the end of the file's last
  test taken for a removed test — S 6, O 2, D 4 — 48; a fixture that follows
  a changed interface its tests rightly ignore asks for a failing test — S 5,
  O 3, D 2 (the finding names the file) — 30. *Not taken:* cutting the
  parent's file by the parent's own test names — they need a red run of the
  parent or each language's test syntax, which the diff needs neither of.
- **A test renamed later** (2026-10-29, FB-66). The test names came from the
  latest red run, so at an older commit a test renamed since was no
  boundary: its lines fell to the test above, which was judged there and
  passed on its code — the only way past was a name saying the opposite of
  the test (S 5, O 4, D 2 — 40, but it blocks the stage). Taken: in a Python
  file the tests the file defines at that commit (pytest's *test\** rule)
  are boundaries too; a test of another language keeps the latest names.
  *Not taken:* following a rename through the history (a removed and an
  added test in one commit read as one) — a second mechanism for what the
  commit's own file already says.
  → § 5 unit stages, rule 18.
- **Stage 5 on built code** (2026-11-14, FB-81). A reviewer's missing case
  of behaviour the code already has passes on its test-only commit, so only
  a test against the reviewer's word could pass the gate; and a test file
  that imports a name the design adds to a built unit errors at collection,
  where pytest writes no classname, so its error belonged to no file
  (RED_RUN_WITHOUT_RESULTS). Every change request on built code met both
  (S 9, O 8, D 1 — 72, and it blocks the stage). Taken: a new test of a file
  whose units are all built — by a commit of code without tests, earlier in
  the pull request or before it — may pass; a changed one still fails, and
  so does a new one in a commit that removes a test from its file; a
  collection error belongs to the module its name gives. Risks kept: a
  hollow new test of a built unit passes — S 6, O 3, D 4 (the reviewer
  reads every test) — 72; a unit merged with its stub alone, before its code,
  counts as built — S 6, O 2, D 4 — 48. *Not taken:* the tester writing
  stubs of the new names of a built unit — it would replace code it never
  sees; a pass accepted for every test — a loosened test would pass too.
  → § 5 unit stages, rules 15 and 18.
- **A changed test of built code that cannot fail** (2026-11-15, FB-85). The
  stack's format check on a test's signature, or a value the design renames
  in a test that only passes it through, goes back to the tester (FB-83);
  its change keeps the test as strong, the code is built and right, so the
  test passes and stage 6 ended in an escalation every time (S 8, O 7, D 1 —
  56, and it blocks the stage). Taken: a changed test of a built unit may
  pass when it keeps every check of its first version — at the base, or at
  its first commit in the pull request — its literal values aside: its
  asserts and the calls it opens with *with*, compared on Python's syntax
  tree. Risks kept: a check loosened by its value alone (*== 2* to *== 3*)
  passes — S 6, O 2, D 4 (the reviewer reads the tests' diff) — 48; a test
  of another language keeps the strict rule — S 5, O 2, D 2 — 20; a check
  made stronger by its shape still has to fail — S 4, O 3, D 1 — 12, the
  tester leaves it as it was. *Not taken:* judging a test at its first
  commit only — a stage-5 test loosened after the code is built would pass;
  a pass for a commit that answers a finding naming the test — the findings
  are not in the history the gate reads.

### A.6 Integration verification stage — stage 7

- **Crews** (2026-10-10, D29 option A). *Chosen:* the assembler, then the coder
  in turn. *Not taken:* B — the assembler alone, a failing test escalated;
  C — two stages.
- **Folder** (2026-10-10, D30 option A). *Chosen:* *integration_tests_dir*.
  *Not taken:* B — inside *code_dir* by name pattern; C — inside each
  component's folder.
- **Suite** (2026-10-10, D31 option A). *Chosen:* one *integration* suite.
  *Not taken:* B — a new *component* suite kind, which changes the vocabulary
  requirements share.
- **Markers** (2026-10-10, D32 option A). *Chosen:* *@component* and *@flow*.
  *Not taken:* B — also *@interface*.
- **Interfaces** (2026-10-10, D33 option A). *Chosen:* tested through the
  flows. *Not taken:* B — an *@interface* marker; C — left to the reviewer.
- **Flows** (2026-10-10, D34 option A). *Chosen:* the approved sequence
  diagrams. *Not taken:* B — the detailed-design sequences too.
- **Plan section** (2026-10-10, D35 option A). *Chosen:* required once
  integration tests exist. *Not taken:* B — optional.
- **Steps** (2026-10-10, D36 option A). *Chosen:* one run, a passing test per
  step. *Not taken:* B — one run per step.
- **Log events** (2026-10-10, D37 option A). *Chosen:* named by a passing
  test. *Not taken:* B — read from a captured log (binds every product to one
  log format); C — the marker only.
- **Event fields** (2026-10-10, D38 option A). *Chosen:* three fields in the
  rulebook, checked by the reviewer. *Not taken:* B — events as objects in
  *requirement.v1*.
- **Logging rulebook** (2026-10-10, D39 option A). *Chosen:* stages 6 and 7.
  *Not taken:* B — stage 7 only.
- **New gates** (2026-10-10, D40 option A). *Chosen:* the integration gates
  judge integration results. *Not taken:* B — a level switch in
  *verify_tests_to_requirements_link_gate*, which runs before any integration
  test exists.

### A.7 Software verification stage — stage 8

- **Measured values** (2026-10-11, D42 option B). *Chosen:* a
  *measurements.v1* file per suite. *Not taken:* A — a JUnit property, which
  pytest's default format lacks and each tool writes differently.
- **Which suite proves a system requirement** (2026-10-11, D43 option A).
  *Chosen:* *e2e* for system level, *software* for software level. *Not
  taken:* B — any passing software test, which lets a unit-sized test pass as
  system proof.
- **Observability definitions** (2026-10-11, D44 option A). *Chosen:* checked
  now; their deployment at release. *Not taken:* B — the whole gate at release,
  where a missing alarm shows up late.
- **A level's test files** (2026-12-04, FB-14). Only the suite named
  *software* gave the software level its test files, so a plan whose e2e
  suite named other files left their passing tests unread (S 6, O 5, D 3:
  RPN 90). *Chosen:* each level's test files are those of every suite of its
  section of the plan. *Not taken:* telling products to cover every file with
  the software suite's pattern — a rule the plan's form cannot show.
- **Who writes a unit or integration measurement** (2026-10-29, FB-67). The
  plan, the suites and the gate already read a measurement from any suite,
  but only stage 8's plugin said to write one, under the software tests
  folder; a requirement measured by the *unit* or *integration* suite was
  measured by nobody (S 6, O 7 — every such requirement, D 2 —
  MISSING_MEASUREMENT: 84). *Chosen:* the instrument's stage writes the
  measuring test — stage 5 with the unit tests, stage 7 with the integration
  tests; the gate stays at stage 8. No code changes. *Not taken:* stage 8
  adding unit and integration tests (a unit test written after its code
  breaks test-first); dropping *unit* and *integration* from the instrument
  vocabulary (every approved requirement naming them changes, and a
  component's own limit is best measured where the component is tested).

### A.8 Quality assurance stage — stage 9

- **Where the reviewer agent runs** (2026-10-11, D46 option B). *Chosen:* on
  the person's machine, posting from its own account. *Not taken:* A — a
  review job in CI, which ties the framework to one agent vendor, needs an API
  key and a cost per pull request, and breaks *CI needs no plugin*.
- **The sampled person's approval** (2026-10-11, D47 option A). *Chosen:* it
  blocks the merge. *Not taken:* B — checked after the merge, letting
  unreviewed work reach main. *Superseded* by the risk analysis below
  (2026-10-15): a missing approval turns the pull request red, but nothing on
  a free plan blocks the merge; a merge without it is detected on main and
  blocks the release.
- **What becomes a non-conformance** (2026-10-11, D48 option B). *Chosen:*
  only faults left unfixed. *Not taken:* A — an issue per remark, which buries
  the trends in noise.

- **The risk analysis behind the stage** (2026-10-15, Alex). The stage serves
  one purpose: **every change that is released has been reviewed — by the
  reviewer agent and, where required, by a person — and passed every gate, and
  every change that reaches the main branch without it is detected there.**
  The scales and the rule are those of configuration management (A.9); the
  ratings start from plain git and the host's defaults. The host offers no
  prevention on a free plan for a private repository, and a paid plan is not
  an option, so the measures detect: on every push to the main branch, CI
  checks what happened, with the token every CI run has, and a finding blocks
  the release until a person accepts the change after the fact (below).

  | # | Scenario | O | S | D | Risk | Decision | Residual |
  |---|---|---|---|---|---|---|---|
  | Q1 | A change reaches the main branch without a pull request | 5 | 8 | 7 | 280 | Every commit new on the main branch belongs to a merged pull request | 5·8·2 = 80 |
  | Q2 | A pull request is merged while its gates are red, or before CI finished | 5 | 8 | 5 | 200 | The merged pull request's head had a passing gates check | 5·8·2 = 80 |
  | Q3 | A pull request is merged without the review it needs | 5 | 7 | 7 | 245 | The merged pull request had the approvals it needed — the reviewer agent's, and a person's on an architecture one or one rule 14 calls for | 5·7·2 = 70 |
  | Q6 | New commits arrive after the approval, and the old approval still counts | 7 | 6 | 7 | 294 | The approvals of Q3 must be of the head that was merged | 7·6·2 = 84 |
  | Q5 | The gates are weakened inside the pull request: the CI file, the framework pin or *quality_framework_config.yaml* changed | 3 | 9 | 7 | 189 | A pull request that changed the CI file, the framework pin or *quality_framework_config.yaml* had a person's approval, and the pin is a framework release | 3·9·3 = 81 |
  | Q4 | The review is not independent: the reviewer agent runs with the coder's session or token | 3 | 7 | 8 | 168 | Medium: no measure | — |
  | Q9 | CI is broken or down, and someone merges anyway | 3 | 7 | 5 | 105 | Medium: no measure | — |
  | Q8 | Pull requests green alone leave the main branch red together | 5 | 5 | 3 | 75 | Low | — |

  *Out of scope* then, both reduced since by the person's review by risk
  (below, FB-41): a test weakened or deleted so the gates pass (Q7) and a
  review approved without reading (Q10) — the quality of the work, not of the
  process. *Not taken:* the host's settings preventing each scenario — a
  branch rule requiring pull requests, the gates check and reviews, dismissing
  old approvals, enforcing code owners (residuals 40–63) — which need a paid
  plan for a private repository, an administrator's setting, an
  administrator's token for the framework to read them, and read classic
  rules and rulesets differently; both prevention and detection, for the same
  reasons.

- **The reviewer on every pull request** (2026-10-18, D1 option A, D2
  option C, from the product team's FB-24). Since the delivery desk's gate
  runs on every pull request, the purpose holds from the first one: **every
  change is reviewed by a reviewer agent independent of its author, on what
  the change contains**. The ratings start from the framework before this
  analysis: the reviewer named only at stage 9, a fixed four-item checklist,
  and the reviewer agent's token in the author's session. Q4 above is rated
  again here as R3: the reviewer now runs on every pull request, so the
  author's session holds the token far more often.

  | # | Scenario | O | S | D | Risk | Decision | Residual |
  |---|---|---|---|---|---|---|---|
  | R3 | The author's session posts the approval itself, with the reviewer agent's token it holds | 6 | 8 | 8 | 384 | The token lives only in a session started for the review, never in the author's; the token can only review (rule 1) | low |
  | R2 | A checklist item that does not apply is ticked all the same, so the checklist means nothing | 9 | 4 | 7 | 252 | The items follow what the pull request changes: *logging* only with code (rules 1, 7) | low |
  | R1 | A pull request before stage 9 never reaches the reviewer: CI stays red and the flow stops | 10 | 6 | 4 | 240 | Every pull request goes to the delivery desk; the finding names the next step (rule 1) | low |
  | R4 | Every checkpoint's commit is a pull request of its own, each with a review | 8 | 2 | 2 | 32 | Accepted | 32 |

  *Not taken:* for R2, an item marked *n/a* with a reason (D1 B), which lets
  the agent drop the item a code change needs; a checklist per kind of change
  (D1 C), more than the problem needs. For R3, the token kept in the author's
  session, narrowed and left to the person's sample (D2 B): a skipped review
  passes four times in five; the token alone in a separate session (D2 A),
  which leaves a leaked token able to push. A review job in CI stays out for
  the reason of D46.
  → § 5 stage 9, rules 1 and 7.
- **A delivery accepted after the merge** (2026-10-19, D1 A, D2 A, D3 A,
  D4, from the product team's FB-29). The purpose: **every change on the
  main branch since the last release either passed its gates and reviews,
  or a declared person accepted it after the fact, on the record; a release
  never ships an unchecked change, and neither a framework defect nor a
  revert blocks a product for good.** The scales and the rule are those of
  configuration management (A.9); the ratings start from the framework
  before this analysis, where only a passing gates check on the merged head
  cleared GATES_NOT_PASSED and nothing cleared the other findings of a
  change that reached the main branch without the delivery desk.

  | # | Scenario | O | S | D | Risk | Decision | Residual |
  |---|---|---|---|---|---|---|---|
  | C4 | A re-run after the merge passes without checking: the head is on the main branch by then, so the history gates read an empty range | 5 | 7 | 7 | 245 | Only a gates check finished before the merge counts | 1·7·2 = 14 |
  | C3 | The way out becomes a loophole: the author or the agent clears a wrong change itself | 4 | 9 | 6 | 216 | Only an urgent approver's command counts, never the author's, an agent's or a bot's, given on the host | 4·9·2 = 72 |
  | C5 | Nobody notices that the main branch went red after a merge, and more changes pile up on it | 6 | 5 | 5 | 150 | After a merge the agent waits for the main branch's run and reports a red one | 6·5·2 = 60 |
  | C1 | The gate itself was wrong (a framework or CI defect): a correct, approved change is red after the merge, and nothing clears it but a rewrite of the main branch | 5 | 9 | 3 | 135 | A non-conformance naming the delivery and its cause, accepted by an urgent approver's command; the release waits only for that | 5·4·1 = 20 |
  | C2 | The change was wrong and is reverted, but the reverted commit stays in the history the release checks | 4 | 9 | 3 | 108 | As C1, its fix the reverting pull request | 4·4·1 = 16 |

  *Chosen:* D1 A — the delivery is accepted on an issue labelled
  *non-conformance* (*nonconformance.v1*) naming it, with the cause in the
  issue and the fix in *fixed_by*, by a person's command on the issue.
  D2 A — the person is one of *quality_framework_config.yaml urgent_approvers*, already declared
  for decisions outside the normal path; never the author, an agent or a
  bot. D3 A — a gates check counts only if it finished before the merge.
  D4 — the same acceptance clears every finding of a change that reached the
  main branch without the delivery desk: a commit from no pull request, a
  pull request merged before its reviews or with red or unfinished gates.
  Before the merge nothing changes: a red pull request is fixed and pushed
  again, with no one's decision. *Not taken:* D1 B, the re-run of the
  merged head alone, which cannot clear a head whose own CI file is wrong
  (FB-28), never clears a revert, and leaves C4 open; D1 C, a revert found
  automatically, brittle with squash merges for little over D1 A; D2 B, any
  person but the author, the weakest proof against C3; D2 C, a new role in
  *quality_framework_config.yaml*; D3 B, every passing re-run, which keeps C4. The wording "until
  it is reverted or reviewed" was not true: a revert alone never cleared it.
  → § 5 stage 9, rule 12.

- **How the issue of a delivery that was right closes** (2026-10-19, Alex,
  FB-30). Every non-conformance must reach an end, closed with a true
  record of what resolved it; yet an accepted delivery whose change was
  right had nothing for *fixed_by* to name, so its issue could neither
  close (NONCONFORMANCE_WITHOUT_FIX) nor stay open past
  *escalate_after_days* (UNESCALATED_NONCONFORMANCE).

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | S2 | The issue is closed with a made-up *fixed_by* — the accepted pull request or any merged one — just to pass the gate: the record lies | 6 | 6 | 7 | 252 |
  | S1 | The issue stays open for good: escalation noise, and open faults learn to be ignored | 7 | 4 | 6 | 168 |
  | S3 | Acceptance becomes a routine way around the desk | 4 | 7 | 5 | 140 |
  | S4 | The issue is closed without saying why | 5 | 3 | 4 | 60 |

  *Chosen:* D1 B — the acceptance closes it: a closed non-conformance with
  no *fixed_by* passes when a person in *urgent_approvers*, not the author
  of the pull request it names, commented */accept-delivery* on it.
  *fixed_by* keeps one meaning — a real fix: the change, a revert, or the
  fix of a wrong gate. S3 stays as it was: acceptance already needs an
  urgent approver who is not the author, on the record. *Not taken:* D1 A,
  *fixed_by* naming the accepted pull request itself, which makes the
  record read "fixed by the faulty change". → § 5 stage 9, rule 12.

- **The merge signal** (2026-10-19, Alex, D1 A, FB-33). The person who
  merges must see, on the pull request, whether to wait or to merge, so no
  change reaches the main branch outside the delivery desk for want of
  knowing: five merges came in seconds after the person's approval, before
  the reviewer agent posted or the gates finished, and each needed an
  acceptance after the fact.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | S1 | The person merges before the reviewer agent posted or while the gates run, not knowing to wait | 9 | 6 | 4 | 216 |
  | S2 | A "ready" shown for an older head or before the gates finished | 3 | 8 | 7 | 168 |
  | S3 | The person merges despite a clear "wait" | 5 | 6 | 4 | 120 |
  | S4 | No sign is written (e.g. a fork's read-only token) | 2 | 4 | 3 | 24 |

  *Chosen:* D1 A — a commit status *qf/merge* on the head, posted by CI:
  wait with what is missing, or ready to merge. Defaults: the status
  belongs to the head and starts at wait on every run (S2); no status
  means wait (S4); one run per pull request at a time; S3 stays caught on
  the main branch (rule 12). *Not taken:* D1 B, every pull request opened
  as a draft and marked ready by CI, a speed bump one click removes, for
  twice the write rights. → § 5 stage 9, rule 13.
- **Who merges** (2026-10-24, Alex, D1 A, FB-41). The flow diagrams had
  the agent merge, the agent's instructions and the QUICKSTART "the person
  who merges": products read it as the person, who then waited on every
  pull request for a click that holds no judgement. The person's judgement
  is their review of an important or risky pull request, which the gate requires
  before *Ready to merge*.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | M1 | The agent merges a head other than the one that is ready (a push after it read the status) | 3 | 6 | 2 | 36 |
  | M2 | The agent merges on *Wait* ("the gate is flaky") | 3 | 6 | 3 | 54 |
  | M3 | A ready shown for an older head or before the gates finished | 3 | 8 | 7 | 168 |
  | M4 | The agent merges and does not watch the main branch's run | 4 | 5 | 4 | 80 |
  | M5 | The person loses track of what reached the main branch | 3 | 3 | 3 | 27 |

  *Chosen:* D1 A — the author agent merges, only on *Ready to merge*, with
  *gh pr merge --match-head-commit* on the head the status belongs to (M1),
  then waits for the main branch's run and reports a red one (M4). M2 stays
  caught on the main branch (rule 12); M3 is the merge signal's S2, the
  same whoever merges. *Not taken:* D1 B, the person merges, a wait on
  every pull request that adds no control. → § 5 stage 9, rule 13.
- **The person's review by risk, in plain words** (2026-10-24, Alex,
  FB-41 points 1, 2 and 5). After checkpoint 3 a person approved 1 in N
  pull requests chosen by number, on the diff alone: an architect who reads
  no code could only click, a security change escaped four times in five,
  and opening an issue moved the sample (GitHub numbers issues and pull
  requests together). What a person must catch is what both agents can
  miss, where a miss costs most.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | H1 | The person approves without being able to judge | 9 | 7 | 9 | 567 |
  | H2 | A high-risk pull request is not sampled | 8 | 8 | 9 | 576 |
  | H3 | A test does not check its criterion, and both agents miss it | 5 | 8 | 8 | 320 |
  | H4 | The reviewer agent gives in to the author | 5 | 6 | 8 | 240 |
  | H5 | The person's judgement is not recorded | 9 | 4 | 6 | 216 |
  | H6 | A test is deleted while its unit keeps another | 3 | 8 | 6 | 144 |
  | H8 | The person gets too many reviews and skims | 4 | 5 | 7 | 140 |
  | H7 | The sample moves with issue numbers | 3 | 5 | 8 | 120 |

  *Chosen:* for H2, triggers from the files and the review record (§ 5
  stage 9, rule 14), the importance being the architect's rating at
  checkpoint 2 through the links the files carry; no random floor (Alex):
  what is not important or risky is not reviewed by a person. The reviewer
  agent may add a review, for one of five conditions, never remove one: it
  is the one being checked, the author can argue with it, and no gate can
  repeat its judgement. Gaps closed: an unmarked file counts as touching
  every requirement; a detailed design takes its component's requirements,
  a few reviews too many and none missed. For H1, H3 and H4, the review in
  plain words, generated, never written by the author: each test described
  from the test alone next to its criterion, the weakened tests, the
  disputes. For H5, D1 A improved (Alex: the experience decides): one tick
  per item, then one approval — the convenience of the checkboxes, the
  evidence of an approval the gate already reads, and no edit history to
  parse. H6 and H7 close with the triggers. *Not taken:* D1 B, the ticks
  alone as the record, read from the comment's edit history — fragile, a
  new trigger, and the reason for a *no* in a separate reply; D2 A, a floor
  of 1 in 10 by number. → § 5 stage 9, rule 14.
- **A tick changed after the approval** (2026-10-25, FB-48). A person who
  corrects a tick after approving waits on a crossing sign that never moves.
  Risk: S 3 (a delay, no wrong merge), O 6, D 7 (nothing said it) — 126.
  Taken: the comment and the sign say *approve again*; D falls to 3 — 54.
  *Not taken:* a run on every edit of the comment (*issue_comment*) — the
  rule that an approval covers the ticks it saw stays (H5), so that run could
  only say *approve again* too, for a new trigger, a write token on comment
  events and a CI file change in every product.
- **The reviewer's independence** (2026-10-26, Alex). The reviewer agent
  is a separate session of the same model as the author: an agent reviewing
  an agent is not independent, and during the build (stages 4 to 8) it is
  the only check of what the gates cannot see. Rated with today's measures —
  the tester who never sees the code, the red run, the blind stories and
  test descriptions, the scanners, checkpoint 4 for high and security
  requirements:

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | A | An unclear criterion read the same wrong way by tester, coder and reviewer; tests and code agree, both wrong | 6 | 7 | 6 | 252 |
  | B | Tests that miss limits and failures, red once, judged by the reviewer as the tester did | 6 | 6 | 6 | 216 |
  | E | A shallow review of a large pull request; nobody checks the review | 4 | 6 | 7 | 168 |
  | C | The reviewer takes the author's reasoning and withdraws a right finding | 5 | 6 | 5 | 150 |
  | D | A security flaw in the code neither model sees; no gate scans the code itself | 3 | 9 | 5 | 135 |
  | G | Text the author wrote steers the reviewer | 2 | 7 | 6 | 84 |
  | F | A framework prompt's defect misleads author and reviewer alike | 3 | 6 | 4 | 72 |

  *Chosen* for A: the unclear criteria settled at checkpoint 2 (Appendix
  A.2), and **expected cases** — before the review of a pull request that
  brings the results (it adds or changes software-level tests, which name
  their requirements), the watcher runs a session that sees only the
  acceptance criteria of the requirements they prove and the glossary, never
  the tests or the code, and
  lists the cases it expects of each: the normal case, the limits, the
  failures. The reviewer agent compares them with the tests and records each
  case with the test that covers it or *missing*; a missing case is a
  finding for the tester, a case the reviewer holds wrong shows an unclear
  criterion and goes to the person as a question of what is wanted. A falls
  to O 4, D 4 — 112. B, C, D and E are accepted, with their mitigations
  above. Risk kept with A: the expected-cases session shares the misreading
  the checkpoint-2 check did not flag — 126 (Appendix A.2). Cost: no CI
  time; one more session per such pull request on the person's computer,
  against the same usage limit. *Not taken:* a different model as reviewer
  — every session reads the same unclear text, so its gain is unknown until
  measured, and it needs another vendor; the reviewer's own black-box tests
  — a session and a run per pull request; mutation testing for B and a code
  scanner for D — not chosen now; two reviewers — the cost doubled; expected
  cases for unit tests — they trace to units, not to criteria, and the
  criteria are tested at the software level. → § 5 stage 9, rule 14.
- **No person is asked during the build** (2026-10-25, FB-49). Each plugin
  of stages 4 to 8 asked the person a round of build questions, against the
  split of v3.0.0. Risk of the agent settling them: a choice that was the
  person's — S 6, O 4, D 3 (the reviewer agent judges every stated
  assumption; a design's gap shows as ⚠) — 72. Taken: the agent settles them
  as stated assumptions in the work; a question of what is wanted reaches the
  person only through the reviewer agent. → § 3, method sections (*Ask*).
- **The design in the person's review, told as stories** (2026-10-25, Alex,
  D1 A and D2 A, FB-43 and FB-44). The checkpoint-4 comment asked the
  person whether a design "fits" 45 bare requirement IDs, through links to
  JSON and HTML source; the reasons were lists of IDs and arrows. A person
  who reads no code could not judge it, and "the unit receives the
  confirmation" is a claim they cannot check either: a person judges
  behaviour told as a story, never how parts are wired.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | S5 | Too many questions, one per asked requirement, so the person ticks without reading | 7 | 7 | 8 | 392 |
  | S2 | The design is vague and the storyteller fills the gap, so a gap reads like a feature | 6 | 7 | 7 | 294 |
  | S1 | The storyteller invents or drops a step | 4 | 8 | 5 | 160 |
  | S3 | The reviewer agent maps a happy-path story to a requirement about failure | 5 | 7 | 4 | 140 |
  | S4 | A requirement no story shows is hidden | 5 | 8 | 3 | 120 |
  | S7 | The comment exceeds the host's length | 3 | 6 | 2 | 36 |
  | S6 | The storyteller fails or runs out of time | 3 | 4 | 2 | 24 |

  *Chosen:* the design told as stories by a session that sees the design
  only, the reviewer agent naming the story of each asked requirement, CI
  only copying. D1 A for S5: one question per situation, every asked
  requirement it must satisfy above it, so fewer questions and related
  requirements seen together. D2 A for S2: a gap is a step marked ⚠ where it
  happens, never filled. S1 by sources CI checks; S3 and S4 by the
  requirement's text next to the story, and a question of its own for a
  requirement no story shows. *Not taken:* D1 B, one question per
  requirement — the same story repeated; D2 B, gaps listed apart at the end —
  the step they belong to lost; diagrams as images in the comment — the
  stories carry their content. → § 5 stage 9, rules 13 and 14.
- **What a kept gap keeps** (2026-10-26, FB-54). The person was asked to
  keep a design's gap — "the design does not say whether the workbook is
  written once or after each row" — without being told what the build does
  there; the code decided it, and a run stopped midway saved no row.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | G1 | The person keeps a gap without knowing what is kept, and an unwanted behaviour ships approved | 9 | 7 | 7 | 441 |
  | G3 | The behaviour is named but not what follows for the user, so the person cannot weigh it | 6 | 6 | 6 | 216 |
  | G4 | Nothing decides the gap yet (a design before its code), so *keep* keeps nothing | 5 | 6 | 6 | 180 |
  | G2 | The reviewer agent names a behaviour the code does not have | 4 | 7 | 5 | 140 |

  *Chosen* for G1 and G3: at each gap it approves, the reviewer agent — who
  reads the code — writes what the build does there now, the lines that
  decide it, and what follows for the user (review.v1 *gaps*); the comment
  shows it as *Now:* before the choice, and the gate requires one per
  approved gap. With it, G4: with no line deciding it, the reading the
  build will take, shown as *nothing decides it yet*. G2 only in part: a
  named line must exist in the product. *Not taken:* the storyteller
  telling the current behaviour — it sees the design only, so the gap
  stays visible; a machine check that the line does what *now* says — no
  gate can read behaviour. → § 5 stage 9.
- **Who decides, step by step along the V** (2026-10-25, Alex, D1 A, D2 A,
  D3 B, U1 A, U2 A, U3 A, FB-45). Checkpoint 2 is the last point before the
  build where the architect can read everything, yet the person was called
  into every important pull request of stages 4 to 8 — in a product whose
  main component serves 23 high-criticality and 6 security requirements,
  every one — and no person approved the results before the customer. The
  person can judge what is wanted and whether it was achieved; the build in
  between is a black box, however plainly told.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | R1 | The person approves build steps they cannot judge: a click, not a review | 9 | 6 | 9 | 486 |
  | R2 | The results checkpoint becomes a click too: every requirement, read by no one | 7 | 7 | 8 | 392 |
  | R3 | A test checks something else; the gates say passed, the person sees achieved | 5 | 8 | 8 | 320 |
  | R9 | Results approved only by the customer, per release: too much, too late | 6 | 6 | 7 | 252 |
  | R4 | A weakened test merges without a person | 5 | 8 | 6 | 240 |
  | R5 | The reviewer agent gives in to the author without a person | 5 | 6 | 7 | 210 |
  | R6 | The CI file is changed so a gate no longer bites; no person can judge YAML | 3 | 10 | 7 | 210 |
  | R7 | A design flaw no requirement catches is found only at stage 8 | 4 | 7 | 5 | 140 |
  | R8 | A pin moved to a tagged framework release breaks something | 2 | 8 | 3 | 48 |

  *Chosen:* D1 A — no person's review of the build; R1 is gone, and R7 stays
  low because a story's gap no requirement answers still reaches the person
  early. D2 A — checkpoint 4 becomes the approval of the results, per
  feature, after stage 8, on the pull request that brings them; for R2 only
  the requirements of criticality high or of kind security it proves and
  every one that did not pass are ticked, the rest counted; for R3 each line
  shows the test described from the test alone next to the requirement. R4
  and R5: a weakened test and a disputed finding still call the person, as
  questions of what is wanted. D3 B with R6: a gate keeps the CI file to the
  framework's template, a pin to a released tag needs no person, and
  quality_framework_config.yaml and .gitmodules — settings a person can read — still do. For the
  experience: U1 A, the results on GitHub with the gesture the person
  already knows, tick then approve; U2 A, a question during the build is
  answered before more is built on it, as a comment the agent opens; U3 A,
  the agent's terminal, its browser tab and the watcher, the comment still
  mentioning the people. *Not taken:* D1 B, a person on the design only — a
  click again; D2 B, the results in the customer's checkpoint — too late;
  D3 A, a person on every gates' file; D3 C, no person on the settings
  either; U1 B, the results in the agent's session — only at that computer;
  U2 B, the questions collected for the results — the build goes on around
  an open question. → § 5 stage 8, rule 12; stage 9, rules 14 and 15.
- **How big a feature pull request is** (2026-10-24, Alex, D1 A, FB-41
  point 4). Stages 4 to 8 could arrive as one pull request or five.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | Z2 | A pull request too big to review well (one for stages 4–8) | 7 | 7 | 7 | 343 |
  | Z1 | A design mistake found only once code is written (one for stages 4–8) | 5 | 7 | 5 | 175 |
  | Z3 | Failing tests and empty units on the main branch (stage 5 alone) | 9 | 6 | 2 | 108 |
  | Z4 | More pull requests, more review rounds (four) | 8 | 2 | 1 | 16 |

  *Chosen:* D1 A — four: 4 | 5+6 | 7 | 8; the design agreed first, each
  level with its tests and code, the smallest reviews; the person's time
  does not grow with the number, since only important or risky pull
  requests reach them. *Not taken:* D1 B, two (4 | 5–8), three levels in
  one review; D1 C, one. → § 5 stage 9, rule 15.
- **Who starts the reviewer agent** (2026-10-24, Alex, D2 A, FB-41
  point 3). The person started a reviewer session by hand after every push,
  often several times per pull request: the last routine task left to them.
  The token stays out of the author's session (T1 below).

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | W2 | The reviewer runs unattended and the pull request's content tells it to do something | 3 | 8 | 6 | 144 |
  | W1 | A review is not started: the pull request waits for hours | 8 | 3 | 2 | 48 |
  | W3 | An unattended reviewer is stuck on a question with nobody there | 5 | 3 | 3 | 45 |
  | W4 | A loop reviews the same head again and again, or another repository | 2 | 4 | 2 | 16 |

  *Chosen:* D2 A — a watcher the person starts once a working day, in a
  terminal of their own with the reviewer's token (§ 5 stage 9, rule 1):
  every head once, one at a time, this product only (W4) — a product rarely
  has two pull requests waiting, since each of the four builds on the one
  before; a review may take 20 minutes, a limit for a stuck session, and a
  line every 5 minutes says it is still running (2026-10-24, Alex); the reviewer's
  tools only — reading, the host, the framework's commands (W2); a stop or a
  question ends the session, shown as a banner, never a wait (W3; Alex: the
  reason shown very clearly). *Not taken:* D2 B, the agent prints the
  command to paste, one paste per push; D2 C, the review in CI (D46).
- **How the reviewer's commands get its token** (FB-77 of wp_publisher).
  The runbook prefixed every `gh` command with *GH_TOKEN=$QF_HOST_TOKEN*;
  the reviewer's line allows *gh api* by its start, so the session refused
  its own preconditions and no pull request was reviewed.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | G1 | The runbook and the line disagree again: no review, nothing merges | 6 | 8 | 2 | 96 |
  | G2 | A hand-started session reads with a developer's login | 3 | 6 | 4 | 72 |

  *Chosen:* the commands drop the prefix — the watcher already gives the
  session the token as *GH_TOKEN* — and the first check, *gh api user*,
  stops unless *gh* acts as one of *review.agents* (G2); a test matches
  every command of the runbook against the line (G1). *Not taken:* the line
  allowing the prefixed form — a wider entry, its matching unverified.
- **Where the reviewer agent's token lives** (2026-10-19, Alex, FB-34).
  The person types the token into every reviewer session; a *.env* in the
  product folder would sit in the author's working folder.

  | # | Scenario | O | S | D | Risk |
  |---|---|---|---|---|---|
  | T1 | The author's session reads the token and approves its own pull request | 6 | 9 | 9 | 486 |
  | T2 | Typing the token each time makes people skip the reviewer | 6 | 5 | 4 | 120 |
  | T3 | The token file is committed | 2 | 9 | 3 | 54 |

  *Chosen:* like an SSH key, in the person's home folder, one file per
  repository owner (a fine-grained token belongs to one owner):
  *~/.aspice_agent_secrets/reviewer_bot_github_token/<owner>* (since
  2026-11-13, in the one folder for the agent's secrets), readable only by the
  person; loaded into the reviewer's session with one line, read by no
  framework tool, never named in the author's guide. Outside every product
  folder it is never committed (T3), and the author's session would have to
  ask the person to read it (T1). *Accepted:* a program of the same user
  can read it, as an SSH key; no file the reviewer's session can read is
  out of reach of the same user. *Not taken:* a *.env* in the product
  folder, in the author's working folder (T1); a framework tool that reads
  the file, which the author's session could run to post as the reviewer.
  → § 5 stage 9, rule 1.

- **Who proves a recorded checkpoint decision** (2026-10-30, FB-68, FB-69).
  The decisions of checkpoints 1, 2, 3 and 5 were files: the agent, a pasted
  command or a hand-written file gave the same record, and nothing but the
  instruction kept the agent from approving for the person (S 9 — unagreed
  work built on, O 2, D 5: 90). v3.9.0 made the pull request that adds such
  a file wait for a person's approval on the host; the person then decided
  twice — a pasted command in the session, an approval on the host.
  *Chosen* (Alex: every approval is given on the code host): the person
  decides on the pull request — *Approve*, or *Request changes* with the
  reason — and *record_checkpoint_tool* copies that review, naming it, as the
  file the resolver reads offline; CI checks each copy against the review it
  names (UNPROVEN_CHECKPOINT_DECISION). One act per decision, no paste, and
  no decision the agent can write in the person's name. Records written
  before stay as they are. *Not taken:* the resolver reading the host at every
  stage (it stays offline; the copy is checked in CI); a decision file
  approved again at the final head (v3.9.0's rule, dropped). *Superseded*
  (v4.0.0): no copy at all, the next entry.

- **The checkpoint is its merged pull request** (2026-10-30, v4.0.0, Alex:
  start greenfield, the user experience first; no customer GitHub account, no
  paste). A copy needs a proof, and the proof was checked only in CI and only
  for the copies a pull request changed; the customer at checkpoint 5 needed a
  host account. *Chosen:* the work of checkpoint *n* travels from branch
  *checkpoint/n*; quality_framework_config.yaml *review.architect* approves its head on the host —
  at checkpoint 5 on behalf of quality_framework_config.yaml *customer*; the agent merges with a
  merge commit only after that approval and a *Ready to merge* sign
  (*record_checkpoint_tool*), and the merge is the record. Every gate reads it
  from git, offline; *verify_delivery_reviewed_gate* checks the latest merge
  of every checkpoint against the host on every run (UNAPPROVED_MERGE), and
  a checkpoint pull request waits for the architect (MISSING_PERSON_APPROVAL).
  The release workflow publishes the GitHub Release, which names who accepted
  on whose behalf, and the tool opens it. It works on GitHub's free plan for a
  private repository. *Not taken:* branch protection with required reviewers
  and a GitHub Environment for the release — the usual setup, a paid plan for
  a private repository; the customer's own approval on the host, which needs
  their account; a written acceptance committed by a representative, a paste
  in another form; the date check APPROVED_TOO_LATE, which the flow makes
  structural and which an existing product's checkpoints, approved again as
  pull requests, would fail.
- **A changed checkpoint waits for its own merge** (2026-11-02, v4.0.2,
  FB-72). A pull request from *checkpoint/n* that changed approved work could
  never merge: the stage counted as finished, so its approval gate's
  APPROVAL_OUTDATED failed CI, and only the merge makes the approval current.
  *Chosen:* on *checkpoint/n* (in CI the head branch the run's event names —
  a review's run too, which has no GITHUB_HEAD_REF (FB-73) — else the
  checked-out one) the stage closing checkpoint *n* is the current one again;
  its approval findings are reported, every other finding of its work fails,
  and the architect's approval of the head is still required
  (MISSING_PERSON_APPROVAL). *Not taken:* treating the approval findings as
  a person's review to wait for — the architect's approval already is one,
  and the findings stay until the merge, so the sign could never turn *Ready
  to merge*.
- **An answer names no one** (2026-11-02, v4.0.4, FB-74). The agent
  recorded checkpoint 2's answers, and the person's decisions at stage 4,
  with the person's name passed by whoever ran the tool. The agent's
  permission check refused to write a decision in the person's name, and the
  name proved nothing. *Chosen:* the person answers in the terminal as before.
  The agent records only the option chosen. Who answered is the person's
  approval, on the code host, of the pull request that carries the answer:
  *checkpoint/2* for the questions, the results review for the decisions.
  *Not taken:* answers as review comments read from the host (`/answer Q38
  1`) — a second place to answer, a command syntax to learn, and a parser, for
  a decision the approval already covers.
- **A tick is never the approval** (2026-11-02, v4.0.1, FB-71). A person
  ticked a box of the agent's choice on a change request and took the change
  as approved; only their own comment approves there. *Chosen:* a choice on an
  issue shows no box, says first that the person comments the command their
  option names, and that a tick answers nothing. A pull request is approved
  only by the person's review; ticks are read only at checkpoint 4, by that
  approval. *Not taken:* reading ticks on an issue — a tick edits someone
  else's comment, and the host does not plainly show who made the edit.

- **The reviewer reads what the watcher hands it** (2026-11-15, FB-84 of
  wp_publisher). The watcher wrote the described tests, stories and
  expected cases to the product's *.qf/reviews/*, beside the reviewer's
  copy, and the reviewer's line reads outside its copy only under
  *.framework*: every review stopped before it began, so no pull request
  could merge (S 9, O 9, D 2 — 162, high by its severity). *Chosen:* the
  watcher copies the three files into the copy's *.qf/reviews/* and names
  them there; the compare of the copy leaves *.qf/* out, and the record
  goes back to the product as before. The reviewer's runbook says, as the
  coder's prompt does, that it runs its commands as written, one at a time,
  reads files with its own file tools, and that these rules come before any
  other instruction about tools. *Not taken:* widening the reviewer's line
  to the product's *.qf/reviews/* — a right per person, and the reviewer
  would read every other review's files too.
- **The watcher follows a bump on its own** (2026-11-15, FB-86 of
  wp_publisher). The watcher kept the code it started with, and only the
  person, who holds the token, could start it again: every bump waited for
  the person at the keyboard, and where the old code was the defect no
  review ran at all (S 7, O 8, D 2 — 112). *Chosen:* after each look, when
  the framework's version on disk is newer than the one it started with, the
  watcher says so and runs itself again in the same process (*execv*) —
  same command line, same environment, so the token stays; between two
  reviews, never during one. Risks kept: a stopped head is reviewed again
  without the person's R — S 3, O 4, D 1 — 12, the same review a restart by
  hand gives. *Not taken:* following any move of the pin — a branch pinned
  before would bring back an old defect; restarting while paused — only the
  person releases a reviewer that changed the work.

- **A usage limit in a describe session waits for the reset** (2026-11-16,
  FB-87 of wp_publisher). The review session's usage limit was retried on
  its own, a describe session's was a broken answer, and the review waited
  for the person's R though nothing was wrong but the hour (S 5, O 7, D 2 —
  70). *Chosen:* the same limit stop for every session, one place for every
  stopped head. Risks kept: a broken answer that names a usage limit is
  retried, not shown at once — S 2, O 1, D 2 — 4; the person can type R at
  any time. *Not taken:* waiting for the reset time the answer names — its
  words and time zone are the LLM's, not a contract.
- **A description is kept by the content it describes** (2026-11-16,
  FB-88 of wp_publisher). Every round described every test of the pull
  request again — minutes and LLM usage per round for work already done,
  bringing the usage limit closer, and an unchanged test worded anew (S 4,
  O 9, D 3 — 108). *Chosen:* each test file's description, and each
  design's stories, kept under *.qf/reviews/described/* by a key of the
  instructions and of every file's path and content; a round describes only
  the files with no kept description. Risks kept: a description wrong once
  stays wrong while the file does not change — S 4, O 2, D 3 — 24, the
  reviewer still reads the test itself; the person removes the kept file to
  have it described again. *Not taken:* keeping the expected cases — they
  depend on the criteria and the glossary, not on the pull request's files
  (kept since, by those: *An approval holds while nothing it read changed*).
- **An approval holds while nothing it read changed** (2026-11-17, FB-89 of
  wp_publisher). An approved head lost its approval after a merge of main
  that moved only the framework pin and the feedback log: the expected
  cases were listed anew, and an LLM lists differently each time, so a round
  found new cases on unchanged files and the review had no end (S 6, O 8,
  D 4 — 192, high). *Chosen:* the expected cases of a requirement are kept
  by the instructions, its statement and criteria, and the glossary, as the
  descriptions are; and when since the approved head only the framework pin
  or the feedback log changed, and the pull request changes neither, the
  watcher posts the approval again on the new head with one line naming
  what changed. CI runs every gate on the new head first, as for any head.
  Risks kept: an approval carried over a framework bump that changed the
  review's rules — S 3, O 3, D 5 — 45; the next push is reviewed under the
  new rules, and the gates of the new version run on the carried head.
  *Not taken:* carrying an approval over a main merge that brings other
  product files — they may change what the pull request's code calls (taken
  since, for files now as they are on the default branch: *A review costs
  what its judgement needs*); keying
  stories without the instructions — a changed instruction would never
  reach a kept story.
- **A later round reviews what changed** (2026-11-17, FB-90 of
  wp_publisher). Every round reviewed the whole pull request from nothing —
  some 175k tokens per round on #32, 17 rounds, one to four findings each,
  and the usage limit reached on two days, which stops every review (S 6,
  O 9, D 3 — 162, high). *Chosen:* the watcher names in the prompt the
  agent's last reviewed head and the files changed since; the reviewer reads
  those, what they touch and the fixes of the open findings, the rest
  keeping its last judgement, and reviews the whole again when the change is
  wide; the method asks for every finding in the round that finds it. Risks
  kept: a problem where an unchanged part meets a changed one is missed — S
  6, O 2, D 4 — 48; what a changed file touches is read with it, CI runs
  every gate on every head, and a missed problem found later is still a
  finding. *Not taken:* a record that points to earlier records instead of
  listing every finding — a record goes only with an approval, not every
  round, and the person's checkpoint reads it whole.
- **Feedback reaches the framework as an issue** (2026-11-18, FB-91 of
  wp_publisher, part 1; Alex D14 A, D15 B, D16 A, D17 A, D22 C). The log
  was a file in the product's repository, read from the product's folder
  on the framework's machine: a product built anywhere else had no way to
  reach the framework, and nothing told it an entry was new (S 7, O 5,
  D 9 — 315, high). *Chosen:* every entry still open or reported is an
  issue of the framework's repository, the GitHub URL *.gitmodules* records
  for the framework, filed by the developer agent with the person's own
  login once the person approved in the session the repository, title and
  body and their publishing — the issue is public; the issue holds the full
  report and the framework's answer, closed with the fixing release; the
  entry keeps the product's part and the issue's URL, the gate checking
  both, as a distribution keeps a bug *forwarded* upstream. Risks kept: a
  product's text published that should not be — S 6, O 2, D 3 — 36; the
  person sees every word before it goes. *Not taken:* the agent filing on
  its own (nobody would see what goes public); issues only, the file
  deprecated (the gate would read another repository over the network on
  every pull request, and the product would lose its own record); the full
  entry kept in both places (two copies drift); an issue form (the entry
  is the form); a tool that copies the answer back (the team sets its
  Status); labels (a reporter who is no collaborator cannot set them).
- **A review does not run the suites again** (2026-11-19, FB-92 of
  wp_publisher; Alex D40 A). Every review on a pull request — an approval,
  changes requested, a dismissal — ran the whole workflow again on a head
  already checked: in the pilot, 121 such runs in five weeks, 143 of its 423
  CI minutes (34 %), the suites 68 of a run's 95 s, up to 55 minutes on one
  pull request, each approval blocking the merge for about 1.5 minutes;
  visible in every run, unnoticed for five weeks (S 6, O 9, D 6 — 324, high).
  *Chosen:* the workflow keeps the runs of *.qf/runs* for the commit
  (*actions/cache*, keyed by the commit alone) and restores them before the
  report: every gate still runs and decides, on the runs already kept. Risk
  kept: a test that passed by chance is not tried again on the same commit —
  S 4, O 2, D 5 — 40; the main branch's merge commit runs it afresh. *Not
  taken:* only the gates that read reviews, the rest from the last run's
  status (a status that can be stale or set by hand would decide part of the
  sign); no change (a third of CI time).
- **A push does not repeat the red runs** (2026-12-03, Create_00; Alex D125
  A). The kept runs were keyed by the head alone, so every push to a pull
  request ran every red run again, each a fresh checkout and install: on a
  unit pull request with 17 test commits, about 5 of a run's 6 minutes, also
  for a one-line design fix (S 5, O 9, D 2 — 90). *Chosen:* the workflow
  keeps the red runs (*.qf/runs/commit-&lt;sha&gt;*) in a cache of their own,
  restored from the branch's earlier runs; the suite runs never are. Risk
  kept: a red run whose unpinned dependency changed since — S 8, O 2, D 5 —
  80, as before. *Not taken:* a shared install for the red runs (about 15 s
  each after A; the red run could import the head's code instead of the
  stub — S 8, O 4, D 8 — 256 — and the install is the stack's own command);
  no change.
- **An approval covers only the head it read** (2026-12-03, FB-11 of
  Create_00; Alex D126 A). The reviewer's approval was posted on the pull
  request's head at posting time: a push during the review got an approval
  of code nobody read, and qf/merge said *Ready to merge* (S 9, O 5, D 8 —
  360, critical). *Chosen:* *post_review_tool --head*, the head the watcher
  named, is the commit the review is given on, and an approval is refused
  once the pull request has moved on; the new head gets its own review. *Not
  taken:* only posting on the old commit, without the refusal (the same
  protection, with no word to the reviewer).
- **A review record too long for one body** (2026-12-03, FB-16 of
  TBO-STUDIO; Alex D127 A). GitHub refuses a review body over 65,536
  characters; a stage 8 record with hundreds of described tests and expected
  cases could not be posted, so the stage could not be delivered (S 8, O 6,
  D 3 — 144). *Chosen:* the longest lists go, in numbered parts, into
  *review_part.v1* comments of the reviewer's own account, posted just before
  the review, which names them by *parts*; *review_record* joins them, and a
  part missing makes the record unreadable. *Not taken:* listing only the
  high-criticality, security and failed items (it drops what the person may
  want to read).
- **A fixture of a built unit changes openly** (2026-12-03, FB-9 of
  Create_00; Alex D128 B). A test-only commit that changes code before a
  built unit's tests — a fixture made faster for the time budget — can make
  no test fail, so the gate blocked it with no way through (S 4, O 5, D 3 —
  60). *Chosen:* a *Changes-fixture: &lt;file&gt; — &lt;reason&gt;* line in the
  commit's message, a weakened test a person reviews, like *Drops-check*.
  *Not taken:* allowing it when every test keeps its checks (a fixture can
  weaken the data every test uses, and no check shows it).
- **Smaller fixes of 2026-12-03** (Create_00; Alex accepted the defaults).
  The watcher's retry drops a stopped head whose pull request was merged or
  has a newer head, as the usage-limit retry did (FB-12, S 3, O 4, D 2 —
  24); a component's attempts are judged by the findings in its own folder,
  so the others' tests, not built yet, never use up its retries (FB-8, S 6,
  O 7, D 4 — 168); a failing stack check shows the last 20 lines of its
  output, not only the last, which may be the runner's notice (FB-7, S 4,
  O 7, D 3 — 84).

- **A scan counts only when it finished** (2026-11-20, FB-7 of TBO-STUDIO;
  Alex D57 A). A scanner exits non-zero both when it finds something and when
  it fails, and the gate read any JSON object as the scan: a crashed scanner
  that left a clean report, or wrote *{}*, passed as clean (S 9, O 4, D 9 —
  324, critical). *Chosen:* each scanner row of the stack names its
  *completed_exit_codes* — the exits of a finished scan, with or without
  findings — and the report must be a SARIF 2.1.0 log whose runs name their
  tool; anything else is a scan that did not run. Risk kept: a scanner that
  uses one exit code for both findings and errors — the stack chooses a
  tool option that separates them (gitleaks *--exit-code 3*). *Not taken:*
  the report's shape only (a stale clean report still passes); validating
  the full SARIF schema (heavy, and the exit is still unread). *Extended*
  (FB-11 of TBO-STUDIO): a log with no run, or a run without a list of
  results, did not run either, and a finished exit other than 0 means the
  scan found something, so a report listing no result is not that scan's —
  the row's other exits never stand for "nothing found".
- **A session never runs the person's own hooks** (2026-11-20, FB-8 of
  TBO-STUDIO; Alex D58 B). The step 8 lines load the person's user settings,
  and their hooks run as shell commands outside the rights each line gives:
  a reviewer's copy changed, the watcher saw it after the session had
  approved, and the pull request merged on that approval (S 8, O 6, D 6 —
  288, high); author sessions have no such check. *Chosen:* every Claude
  line turns hooks off (*disableAllHooks*), and when a reviewer's copy
  changed the watcher withdraws that session's approval with a later review
  requesting changes on the head, so it no longer counts. *Not taken:* the
  lines only (an approval from a session that changed the work would still
  count, whatever the cause); the watcher only (author sessions stay
  exposed).

- **A review costs what its judgement needs** (2026-12-05, forensics of
  Create_00 pull request #39: $26 of reviewer sessions, $12 of them
  re-approvals after a merge of main, about $2 per approval copying lists by
  hand; S 5, O 9, D 3 — 135, high). *Chosen:* (1) an approval carries over
  when every file changed since the approved head is the framework's
  feedback log (also when the pull request changes it), the pin the pull
  request does not change, or a file now as it is on the default branch,
  reviewed there — also across a release that changes the reviewer's method
  (Alex D151 A); (2) when an approval exists but cannot carry over, the
  watcher's line and the first line of the review's log name the files that
  stopped it (D152 A); (3) the reviewer agent writes only its judgement —
  person, findings, gaps, summary and the test of each expected case not
  kept from the last approval — and *post_review_tool --described* adds the
  watcher's lists (D153 B); (4) the watcher checks the reviewer's
  preconditions once, and the session skips them (D154); (5) the three
  describe sessions run on a small model chosen per product, with a
  worksheet, small portions, a checklist and one re-ask (D155 A). Replayed on
  #39: 3 of 4 re-approval rounds skipped; a small model with the worksheet
  described all 87 tests, listed every criterion's cases without invented
  limits and told every design, for some $0.04 per helper and head. Risks
  kept: a file merged from main that changes what the pull request's code
  calls — S 5, O 2, D 3 — 30; CI runs every gate on the carried head, and the
  file was reviewed on main. A small model misses a sharper point an
  expensive one finds — S 4, O 4, D 4 — 64; the reviewer still reads the
  tests and criteria itself. *Not taken:* carrying over when the CI file
  matches the template (it never does byte for byte; the log line shows if
  it is ever needed); waking a session stopped by the usage limit (rare
  when the limit is watched).
- **Every task's model in one file** (2026-12-05, Alex D156 A, D157 A).
  The models were inside the command lines of two *.env* files, one per
  side, so no team saw in one place which model does what, and a weaker
  reviewer was one edit away for whoever held the file. *Chosen:* the
  product's committed *llm_models_config.yaml*, every task required, each
  command's *{model}* filled from it; a change is a settings change a person
  reviews; the person's side reads it from the default branch. The product's
  settings file is named for what it is, *quality_framework_config.yaml*
  (formerly *qf.yaml*; the old name alone stops with the rename to make).
  *Not taken:* one file in each person's home folder — not in git, empty
  for a new team, different per computer; the commands as they were, with a
  command that prints the combined table — two sources stay two sources.

### A.9 Configuration management stage — stage 10

- **How a release is made** (2026-10-11, D50 option A). *Chosen:* a release
  pull request adds the record; CI tags after the merge. *Not taken:* B — tag
  first and check on the tag push, which publishes a baseline before it is
  checked and leaves the acceptance no pull request.
- **The version number** (2026-10-11, D51 option A). *Chosen:* computed from
  the Conventional Commits. *Not taken:* B — chosen by a person, which lets a
  breaking change ship as a patch unnoticed.

- **The risk analysis behind the stage** (2026-10-15, Alex). The stage serves
  two purposes: **code integrity with a backup**, and **traceability** — when,
  by whom and why a change happened, and the ability to revert it. That every
  change is reviewed and passed the gates is quality assurance (stage 9), not
  this stage. Every scenario that endangers the two purposes is rated 1–10 for
  occurrence (O: 1 practically never … 9 weekly), severity (S: 1 no effect … 9 a
  release or its history lost for good, an audit failed) and detectability in
  time to recover (D: 1 noticed by itself at once … 9 practically never before
  it is needed). Risk = O × S × D; high from 200, or with S ≥ 9 whatever the
  product; medium from 100; low below. The ratings start from plain git and the
  host's defaults, without the framework's measures. Only a high risk gets a
  measure.

  | # | Scenario | O | S | D | Risk | Decision | Residual |
  |---|---|---|---|---|---|---|---|
  | S3 | A release tag is moved or deleted | 3 | 9 | 9 | 243 | A git check on every CI run: each tag *v&lt;x&gt;* points to the commit of the main branch where *releases/&lt;x&gt;.yaml* first appeared | 3·9·2 = 54 |
  | S8 | A change reaches the main branch with no traceable reason | 5 | 6 | 7 | 210 | Every commit that reached the main branch names its reason, *REQ-&lt;n&gt;* or *#&lt;n&gt;*, as every commit of a pull request already does | 1·6·2 = 12 |
  | S1 | Someone force-pushes the main branch — agents push all day, and one whose push is refused may force it | 5 | 7 | 7 | 245 | A CI check on every push to the main branch: the previous main is still in the new history (*git merge-base --is-ancestor*), or the run fails and names the lost commit, which any clone pushes back; and the rulebooks forbid rewriting the main branch, so the agent never force-pushes or resets it | 5·7·2 = 70 |
  | S10 | The framework repository is rewritten or deleted: the pinned framework commit is gone | 3 | 9 | 9 | 243 | Accepted: every developer's clone with the submodule fetched holds the pinned framework commit | 2·7·7 = 98 |
  | S4 | The repository or the account is lost, with no copy | 2 | 10 | 9 | 180 | Accepted: every developer keeps a full clone, the host stores repositories redundantly and restores a deleted one for 90 days; no mirror | 2·7·7 = 98 |
  | S7 | A squash or rebase merge removes intermediate commits | 9 | 3 | 5 | 135 | Medium: no measure | — |
  | S2 | The main branch is deleted | 2 | 7 | 1 | 14 | Low | — |
  | S5 | The host is down for hours or days | 5 | 3 | 1 | 15 | Low | — |
  | S6 | Work never pushed is lost with a laptop | 5 | 3 | 5 | 75 | Low | — |

  *Out of scope:* configuration outside git (S9), rebuilding an old release
  whose dependencies disappeared (S11), and a compromised account pushing
  malicious code (S12). *Not taken for S4:* a mirror in another organisation or
  at another host, written by CI at every release (residual 20) — its setup
  costs every product a second repository, a deploy key and a secret; a mirror
  in the same organisation, which covers only a deleted repository. *Not taken
  for S3:* tag protection on the host, which needs an administrator and a paid
  plan for a private repository; signed tags, which need key management. *Not
  taken for S10:* the organisation's own copy of the framework (residual 54).
  *Not taken for S1:* the host blocking force-pushes (residual 49) — an
  administrator's setting, a paid plan for a private repository, and an
  administrator's token to check it; a pre-push hook, which each person can
  skip.

- **Branch names** (2026-10-15, Alex: option B, FB-10 of wp_publisher).
  *Chosen:* only the names that carry meaning are checked — *arch/slug*, which
  the track rule needs, and *release/v&lt;version&gt;*, which the release needs;
  any other name is free, since every commit already names its *REQ-&lt;n&gt;* or
  *#&lt;n&gt;*, so no traceability is lost. *Not taken:* A — an extra
  *chore/&lt;n&gt;-&lt;slug&gt;* form for work outside the requirements (tooling,
  documentation, a framework bump), one more rule repeating what the commits
  say; the former *feature/* and *bugfix/REQ-&lt;n&gt;-&lt;slug&gt;* forms, which
  left such work without a valid branch. *Changed* (v4.0.0): *checkpoint/&lt;n&gt;*
  replaces *release/v&lt;version&gt;* — the release is checkpoint 5's pull
  request — and *checkpoint/3* carries the stack, so the track rule accepts it
  as an architecture branch.

### A.10 Validation stage — stage 11

- **Seal 5** (2026-10-12, D53 option A). *Chosen:* an approval file. *Not
  taken:* B — a review on the code host, which needs the customer to hold a
  host account and use the pull request page. *Superseded* (2026-10-30,
  FB-69, Alex: every approval is given on the code host): the customer's
  review of the release pull request, copied to the approval file.
  *Superseded again* (2026-10-30, v4.0.0, Alex: no customer GitHub account):
  the architect approves the release pull request on the customer's behalf;
  its merge is the record (A.8).
- **Validation records** (2026-10-12, D54 option B). *Chosen:* one record per
  release, automated results filled in by a tool, hand results by the person.
  *Not taken:* A — automated scenarios only, leaving out the guided demo and
  the trial use VAL.1 BP1 names.
- **Who writes the scenarios** (2026-10-12, D55 option A). *Chosen:* a crew of
  its own that reads only the wishes, diagrams and outside interfaces. *Not
  taken:* B — the bridge tester, which checks the right thing with the eyes
  that checked it was built right; C — the agent, writing the customer's test
  for its own work.
- **When the scenario rules run** (2026-10-12, found while building).
  *Chosen:* on every pull request. *Not taken:* on the release pull request
  only — scenarios written there would make the release record stale.

### A.11 Problem resolution stage — stage 12

- **Where problems live** (2026-10-12, D57 option A). *Chosen:* host issues
  with a YAML block. *Not taken:* B — files in the repository, which make
  whoever finds a crack open a pull request and split the status between the
  file and its fix.
- **When the repair rules are checked** (2026-10-12, D58 option B). *Chosen:*
  on the fixing pull request and at release. *Not taken:* A — at release only,
  which finds a missing "before" after the fix is on the main branch.
- **The SUP.1 release gates** (2026-10-12, D59 option A). *Chosen:* built with
  the problem gates. *Not taken:* B — a round of their own, building the
  issue reader twice.
- **Learning where a defect got through** (2026-11-18, FB-91 of
  wp_publisher, part 2; Alex D18 A, D19 A, D20 A, D21 A, D23 A). A defect
  found late said nothing about the stage that let it through, so neither
  the product nor the framework could close the hole; and someone in
  operation could only report it by writing YAML. *Chosen:* the analysis
  adds *origin* and *escape* (*stage*, *why*), checked with the rest of it;
  the release report counts the problems by the stage they got through; an
  escape that is the framework's weakness becomes a framework feedback
  entry, checked by Review; a problem form any reporter fills in, its
  answers turned into the block at analysis. *Not taken:* only the escape
  (where it came in tells the weak stage too); a gate that reads problems
  for the feedback log (whose weakness an escape is, is a judgement);
  telemetry from the product in operation (every feature already has its
  observability requirement, its events and their watcher —
  MISSING_OBSERVABILITY, UNTESTED_EVENT, UNOBSERVED_REQUIREMENT; where the
  data goes in operation is the product's); the reporter writing the block
  (YAML is a developer's language); free text the team rewrites later (the
  form asks the five questions every record needs).

### A.12 Change request stage — stage 13

- **How a pull request names its change** (2026-10-12, D62 option A).
  *Chosen:* the commit messages name *#n*. *Not taken:* B — a *changed_by*
  field on every wish, diagram element and requirement, which grows three
  contracts, keeps a second copy of the affected-items list and piles up on
  long-lived records.
- **What approves a change** (2026-10-12, D63 option B). *Chosen:*
  */approve-change* on the change request before the first commit. *Not
  taken:* A — the approvals of checkpoints 1 and 2, which cover whole folders
  by hash and cannot say which change they approved.

---

### A.13 Starting a product

- **A person's values** (2026-10-12, D65 option A). *Chosen:* required
  arguments, which the agent asks the person for. *Not taken:* B —
  placeholders in *quality_framework_config.yaml* for the person to edit, which look like real
  approvers until someone notices.
- **The code host's settings** (2026-10-12, D66 option A). *Chosen:* the tool
  prints the steps and the person takes them; the gates check the result.
  *Not taken:* B — the tool sets them through the host's API, which needs an
  administrator's token and acts on the host on the person's behalf.
  *Superseded* by the risk analyses of A.8 and A.9 (2026-10-15): no host
  setting is needed or read, so there are no steps to print.
- **Where the setup runs** (2026-10-12, Alex). *Chosen:* from the product's own
  framework submodule; the framework exists once. *Not taken:* a framework
  clone outside the product that adds the submodule — two copies of the
  framework; deleting the outside clone at the end was also rejected, since the
  tool could delete a clone holding someone's work.
- **A folder git does not trust** (FB-3 of wp_publisher). *Chosen:* the setup
  checks the folder's owner before any change and prints the two ways on; the
  person runs the *git config --global* command. *Not taken:* the tool adding
  the *safe.directory* exception itself after the person's approval — it would
  change the person's global git configuration, outside the product.
- **How the person starts** (2026-10-13, Alex). *Chosen:* P1 and P2 together —
  the person clones the framework into the product folder, then runs the setup
  command (P1) or tells the agent to follow *agent/start_product.md* (P2),
  which runs the same command; the setup runs *git init* and adopts the clone
  as the submodule. *Not taken:* the person
  running *git init* and *git submodule add* first — three more commands
  before the agent can lead; P3, a script fetched with *curl | sh* — no clone,
  and the person must trust a piped script.
- **Python is whatever the machine has** (FB-75 of wp_publisher, Alex). *Chosen:*
  the commands are written `python` and run as `python3` where that is the
  machine's name; the guide checks both names, the session lines allow both,
  and nothing new is installed — where the first Python on the `PATH` lacks
  the runtime and another has it, the person puts that one first on the
  `PATH`. *Not taken:* a virtual environment in the product (v5.0.2) — it
  installs the runtime again where a Python on the machine already has it;
  `python3` everywhere — Windows and the CI name it `python`.
- **The product's toolchain is the product's** (FB-80 of wp_publisher). The
  machine's Python runs the framework; the product's commands need the
  language version and libraries of its stack, which that Python need not
  have, and no one Python on the `PATH` serves both without installing
  something. *Chosen:* the person sets the product's toolchain up as its
  stack says, wherever they like, and names its folders in the product's
  *.env* (*QF_PATH_TO_PRODUCT_TOOLCHAIN*, one per machine, ignored by git);
  the framework puts them first on the `PATH` of the stack's commands and of
  the coder's session only, never of its own tools. Unset, as in CI, the
  `PATH` is left as it is: CI's toolchain step sets it up. *Not taken:* the
  stack's commands naming the toolchain's path (`.venv/bin/python`) — tied to
  one folder layout, and wrong on Windows; the runner turning a command's
  `python` into `python3` — the machine's Python still lacks the product's
  libraries.

- **The first commit passes the gates of its pull request** (2026-11-20,
  FB-1 and FB-2 of TBO-STUDIO; Alex D59 A, D60 A). The rulebook prescribed a
  first commit that named no issue and left the release it pins unrecorded
  in the feedback log: every new product's first pull request failed two
  gates, and a pushed commit had to be rewritten (S 4, O 10, D 2 — 80).
  *Chosen:* before that commit the agent adds the release to the log —
  *No findings for <release> (<commit>)*, or the entry it recorded for a
  weakness met on the way — and the message names the issue that starts the
  product, which the person opens or lets the agent open. *Not taken:*
  exempting the first commit in the commit gate, or a first pin in the
  feedback gate (one special case each); the setup tool writing "No
  findings" itself (false when the setup met a weakness).

## Appendix B — Origin of the practices

How the practices of § 4 were derived from the earlier framework's 56 practices and a greenfield alternative, kept for reference. Practice numbers (#) refer to B.4.

### B.1 The comparison table

Every base practice with our earlier practices, their principles, the greenfield
alternative, the verdict and the decision taken. Practice numbers (#) refer to
B.4.

| ASPICE process | BP | Our practices | Principles | Greenfield | Verdict | Decision | Final&nbsp;version&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | How the gates check it |
|---|---|---|---|---|---|---|---|---|
| SWE.1 | BP1: Specify the software requirements | #5 Unique typed UID<br>#6 Statement + testable AC<br>#9 NFR metric, threshold, method<br>#42 REQs derived from the diagram<br>#56 `NFR-OBS` requirement | Requirements-driven | G1 Requirement schema<br>G2 Trace links | ⚠️ Ours heavier — 5 vs 2 | **Merge #5 + #6 + #9 → requirement schema** (2026-09-30): contract `requirement.v1` + template `REQ-template.md` + one gate `check_requirements_contract_gate`, replacing `check-uid-uniqueness.sh` and `check-nfr-fields.sh` and adding the statement/AC check. #42 and #56 stay separate. **R1 resolved (2026-10-01): #45 folded into the schema** as the `REFINES` field; its checks (parent exists, no self-reference, no cycle) move into `check_requirements_contract_gate`, and `check-relations.sh` is retired. | Requirements are **derived from the approved diagrams, at two levels**:<br>• **System level** — the picture of the system at a glance (an architecture, workflow, dataflow or lifecycle diagram): each node, edge and behavioural invariant produces a system-level requirement.<br>• **Software level** — the feature's sequence diagram, with each step in detail: each participant and behavioural invariant produces a software-level requirement, and each message produces an acceptance criterion.<br>A step is derived once, at the level that details it, so a flow drawn as a picture and as a sequence does not produce its requirements twice.<br><br>Every requirement follows the requirement schema and contains:<br>• **UID** — unique.<br>• **Level, kind and criticality** — as defined in BP2.<br>• **Statement** — one sentence.<br>• **Acceptance criteria** — at least one testable condition that proves the requirement is met, written as **Given** (the starting situation) / **When** (the action or event) / **Then** (the observable result). Example: *Given a user with 4 failed logins, When a 5th login fails, Then the account is locked.* Each criterion becomes at least one test.<br>• **Feasibility** — a short note on its technical feasibility.<br>• **Size** — its relative size on the T-shirt scale S, M, L or XL (see BP3).<br>• **Environment** — its impact on the operating environment, or "none".<br>• **Refines** — for software-level requirements, the UID of the parent system-level requirement.<br><br>A requirement of a non-functional kind also states its **metric**, **threshold** and **measurement method**.<br><br>In addition:<br>• Every requirement names, in its **Derived from** field, the diagram element it comes from.<br>• Every feature with runtime behaviour has a requirement of kind **observability**, stating which events it logs and which alerts or health checks watch it. | **Statement:** Requirement schema complete<br>**Evidence:** The requirement files<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every requirement has a unique UID and all schema fields; a requirement of a non-functional kind also has metric, threshold and measurement method<br>────────────────<br>**Statement:** Derived from an approved diagram<br>**Evidence:** Derived from fields + the approved diagrams<br>**Gate:** verify_requirements_to_diagram_link_gate<br>**What it verifies:** Every requirement names an existing diagram element, and every node, edge, participant and invariant of every diagram has at least one requirement of the diagram's level<br>────────────────<br>**Statement:** Observability specified<br>**Evidence:** Requirements of kind observability + the components of the architecture<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every component with runtime behaviour has at least one requirement of kind observability<br>────────────────<br>**Not checkable:** that each acceptance criterion faithfully reflects its diagram message — the architect confirms it at checkpoint 2 |
|  | BP2: Structure the software requirements | #45 `REFINES` graph valid<br>#46 Requirements overview current | Requirements-driven | G1 Requirement schema | 🟡 Partial | **Add `PRIORITY` to the requirement schema** (2026-09-30): a required field in `requirement.v1` and `REQ-template.md`, checked by `check_requirements_contract_gate`; allowed values to be fixed in the contract. #45 folded into the schema (R1, 2026-10-01). **R2 resolved (2026-10-01): #46 merged with #10 into the generated report (G10).** Closes the 🟡. **Revised 2026-10-01:** structure by **level** (system, function — no module level), expressed by the requirement type, with `REFINES` linking function → system; `PRIORITY` becomes **`CRITICALITY`** (`high` / `medium` / `low`, impact if not met), not a release scope — requirements are inherent to the product. Replaces the earlier `GROUP` / `VARIANTS` proposal. **Classification model decided 2026-10-01:** three independent attributes — **`LEVEL`** (`system` / `software`, the ASPICE levels SYS.2 / SWE.1), **`KIND`** (`functional`, or a non-functional category such as performance, security, usability, observability; plus constraint, interface), **`CRITICALITY`** (`high` / `medium` / `low`). The UID no longer encodes level or kind. Resolves the open point on non-functional levels. | Every requirement states three attributes:<br>• **Level** — system or software.<br>• **Kind** — functional; a non-functional category (performance, security, usability, observability, …); a constraint; or an interface.<br>• **Criticality** — high, medium or low: the impact if the requirement is not met.<br><br>Every software-level requirement has a **Refines** field holding the UID of the system-level requirement it comes from (e.g. *Refines: REQ-0012*). System-level requirements have no **Refines** field: they are the roots of the tree.<br><br>System-level requirements come from the **system-level diagrams** (architecture, workflow, dataflow, lifecycle); software-level requirements come from the **feature's sequence diagram**. A requirement's level is the level of the diagram it is derived from.<br><br>Requirements are presented as a tree — system → software — ordered by criticality. | **Statement:** Level, kind and criticality<br>**Evidence:** The requirement files<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every requirement has a valid level, kind and criticality<br>────────────────<br>**Statement:** Tree system → software<br>**Evidence:** Refines fields<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every software-level requirement refines an existing system-level requirement; no self-reference, no cycle; system-level requirements have no Refines<br>────────────────<br>**Statement:** Level matches the diagram<br>**Evidence:** Level and Derived from fields + the diagram types<br>**Gate:** verify_requirements_to_diagram_link_gate<br>**What it verifies:** A system-level requirement derives from a system-level diagram, a software-level one from a sequence diagram<br>────────────────<br>**Statement:** Presented as a tree<br>**Evidence:** The report of the CI run<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report shows the requirements as a tree, ordered by criticality |
|  | BP3: Analyze the software requirements | #6 Statement + testable AC<br>#8 Glossary: each term defined once<br>#45 `REFINES` graph valid | Requirements-driven | G1 Requirement schema<br>G3 Reviewed merge + tag | 🟡 Partial | **Add a `FEASIBILITY` note to the requirement schema** (2026-09-30): a required field in `requirement.v1` and `REQ-template.md`, checked by `check_requirements_contract_gate`. #6, #8 and #45 stay. Open: the base practice also asks to support project **estimates** — not covered by this decision. **Estimates closed 2026-10-01:** a required **Size** field (T-shirt scale S / M / L / XL) in the requirement schema, as input for project planning. | Every requirement is analysed before it is agreed:<br>• **Diagram critique** — before requirements are derived, the diagram is checked for unlabelled edges, ambiguous flows and missing error paths.<br>• **Correctness** — its acceptance criteria are testable, and it only uses terms defined once in the glossary.<br>• **Technical feasibility** — its **Feasibility** field records whether it can be implemented, and under what conditions.<br>• **Interdependencies** — its relationship with other requirements is explicit through **Refines**.<br>• **Size** — an estimate of its relative size, on the T-shirt scale S, M, L or XL, as input for project planning. | **Statement:** Diagram critique (structural part)<br>**Evidence:** The diagram source, read through its adapter<br>**Gate:** check_diagram_contract_gate<br>**What it verifies:** No unlabelled edge or message, no dangling endpoint, no orphan node<br>────────────────<br>**Statement:** Correctness of terms<br>**Evidence:** The requirements + the glossary<br>**Gate:** check_glossary_gate<br>**What it verifies:** Every domain term used is defined exactly once in the glossary<br>────────────────<br>**Statement:** Feasibility, size, testable criteria<br>**Evidence:** The requirement files<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every requirement has a feasibility note, a size from S, M, L, XL, and acceptance criteria in Given/When/Then form<br>────────────────<br>**Not checkable:** ambiguous flows, missing error paths and the quality of the feasibility analysis — the architect reviews them at checkpoints 1 and 2 |
|  | BP4: Analyze the impact on the operating environment | #48 `ENVIRONMENT` impact field | Requirements-driven | G1 Requirement schema | Equivalent | **Fold #48 into the requirement schema** (2026-09-30): `ENVIRONMENT` becomes a required field of `requirement.v1` and `REQ-template.md`, checked by `check_requirements_contract_gate`; #48 stops being a separate practice. | Every requirement states, in its **Environment** field, its impact on the operating environment:<br>• **Elements affected** — the hardware, operating system, network or neighbouring systems it touches.<br>• **Impact** — what changes for each one (e.g. *opens port 443 towards the payment gateway*, *needs 200 MB of extra memory*).<br>• **None** — if it touches nothing outside the software, the field says "none" explicitly, so it is clear it was analysed and not forgotten. | **Statement:** Environment impact stated<br>**Evidence:** The Environment field of every requirement<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every requirement has an Environment field naming affected elements and their impact, or none<br>────────────────<br>**Not checkable:** that the impact analysis is right — the architect reviews it at checkpoint 2 |
|  | BP5: Ensure consistency and establish bidirectional traceability | #10 Traceability matrix<br>#42 REQs derived from the diagram | Inspectability, Requirements-driven | G2 Trace links<br>G10 Generated report | Equivalent | **Keep #10 and #42** (2026-09-30). **R2 resolved (2026-10-01): #10 and #46 merged into one generated report (G10)** — per requirement and level, coverage and latest pass/fail, regenerated every CI run; #42 stays. | Every software requirement is traceable in both directions:<br>• **To the system requirements** — through its **Refines** field. In the other direction, every system requirement is refined by at least one software requirement.<br>• **To the system architecture** — through its **Derived from** field, which names the diagram element it comes from. In the other direction, every diagram element is covered by at least one requirement.<br>• **Consistency** — no link points to a requirement or element that does not exist.<br><br>A report generated on every CI run shows these links for every requirement, together with the tests and code linked to it and their latest pass/fail. | **Statement:** Requirements ↔ architecture<br>**Evidence:** Derived from fields + the diagram elements<br>**Gate:** verify_requirements_to_diagram_link_gate<br>**What it verifies:** Every requirement names an existing element, and every element is covered by at least one requirement<br>────────────────<br>**Statement:** Software ↔ system requirements<br>**Evidence:** Refines fields<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** Every software requirement refines an existing system requirement, and every system requirement is refined by at least one software requirement<br>────────────────<br>**Statement:** Report generated<br>**Evidence:** The report of the CI run<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report exists for the run and shows every requirement's links, tests, code and latest pass/fail |
|  | BP6: Communicate the agreed software requirements and the impact on the operating environment | #49 REQs agreed via PR + baseline | Requirements-driven | G3 Reviewed merge + tag | Equivalent | **Keep #49** (2026-09-30). **Human checkpoint added 2026-10-01:** the architect approves the derived requirements before design starts. | Requirements are agreed and communicated through the repository:<br>• **Diagram approval** — the diagram is approved by a human before the requirements are derived from it, and that approval is recorded in the repository.<br>• **Approval of the derived requirements** — the architect approves the requirements the agent derived from the diagram, confirming they say what was meant, before any design or code starts. The approval is recorded in the repository.<br>• **What the person reads** — the diagrams are approved on a review page showing their pictures, rules and wish links, the requirements on a review page rendered from the committed files, never written by hand: the requirements as a tree with every field, what changed since the previous approval marked. Each approval covers what the person saw; that of the requirements also the diagrams they are derived from.<br>• **Agreement** — a requirement reaches the main branch only through a pull request approved by a reviewer other than its author. Merged means agreed.<br>• **Communication** — the pull request notifies the reviewers, and the report generated on every CI run (BP5) shows anyone the agreed requirements and their **Environment** impact.<br>• **Baseline** — every release tag records which requirements were agreed at that moment. | **Statement:** Diagram approved before derivation<br>**Evidence:** The recorded diagram approval + the first commit of the derived requirements<br>**Gate:** verify_diagram_approval_gate<br>**What it verifies:** The approval exists and is dated before the requirements were derived, and it covers the diagrams' pictures, each committed with its diagram<br>────────────────<br>**Statement:** Requirements approved before design<br>**Evidence:** The recorded requirements approval + the first design or code commit<br>**Gate:** verify_requirements_approval_gate<br>**What it verifies:** The architect's approval exists and is dated before any design or code commit, and it covers the review page as the requirements render it now and the diagrams they are derived from<br>────────────────<br>**Statement:** Agreed through a reviewed pull request<br>**Evidence:** Branch protection + review records<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** Requirements reach the main branch only through an approved pull request<br>────────────────<br>**Relies on:** SUP.8 BP5 for the release baseline (verify_baseline_gate) — no SWE gate of its own |
| SWE.2 | BP1: Specify the static aspects of the software architecture | #11 Diagram-first design<br>#12 Module boundaries<br>#14 Module interfaces | Documentation, Modularity | G4 Architecture model | ⚠️ Ours heavier — 3 vs 1 | **Merge #11 + #12 + #14 → architecture model** (2026-09-30): contract `architecture.v1` + template (from today's `templates/docs/architecture/README.md` canonical shape) + one gate `check_design_contract_gate`, replacing the section checks of `check-design-review.sh`. Diagram-first stays inside the model: its diagrams remain the source of truth. The merge also applies where #11 and #14 appear in SWE.2 BP2, SWE.3 BP1 and SWE.3 BP2. | The architecture is built **from the approved architecture diagram** (flowchart), and documented in one document that follows the architecture model:<br>• **Components** — each node of the diagram is a software component, with its responsibility.<br>• **Interfaces** — each labelled edge is an interface between components; the edges that cross the system boundary are the external interfaces.<br>• **Relationships** — the edges show how the components depend on and connect to each other.<br>• **Link to the wishes** — every element of the diagram names the wish it comes from (e.g. *wish: W-03*), so every wish can be followed into the architecture and every element can be justified by a wish.<br>• **Diagram as source of truth** — the document never copies or redraws the approved diagram: every component and interface names the diagram element it comes from (e.g. *derived_from: auth-flow#auth-service*), and every node and edge of the diagram is one of them. If prose and diagram disagree, the diagram wins.<br><br>Every component is justified by the software requirements, functional and non-functional, that it serves (see BP4). | **Statement:** Architecture built from the approved diagram<br>**Evidence:** The architecture document + the approved diagram source<br>**Gate:** check_design_contract_gate<br>**What it verifies:** Every diagram node is a documented component with a responsibility, every labelled edge an interface, and the boundary-crossing edges are marked as external<br>────────────────<br>**Statement:** Diagram as source of truth<br>**Evidence:** The derived_from link of every component and interface + the approved diagram source<br>**Gate:** check_design_contract_gate<br>**What it verifies:** Every component and interface comes from an element of the approved diagram, and every node and edge is one of them<br>────────────────<br>**Not checkable:** that the prose agrees with the diagram — the reviewer checks it at the pull request<br>────────────────<br>**Statement:** Linked to the wishes<br>**Evidence:** The wish link of every diagram element + the wishes document<br>**Gate:** verify_diagram_to_wishes_link_gate (new)<br>**What it verifies:** Every diagram element names an existing wish<br>────────────────<br>**Statement:** Components justified by requirements<br>**Evidence:** Derived from fields<br>**Gate:** verify_requirements_to_diagram_link_gate<br>**What it verifies:** Every component serves at least one requirement |
|  | BP2: Specify the dynamic aspects of the software architecture | #11 Diagram-first design<br>#50 Resource budgets + dynamic behaviour | Documentation, Modularity | G4 Architecture model | 🟡 Partial | **Add `MODES` and `CONCURRENCY` to the architecture model** (2026-09-30): two required sections of `architecture.v1` and the architecture template, checked by `check_design_contract_gate`; each may state "not applicable" with a reason, so the gate checks the question was answered. #11 and #50 stay. Closes the 🟡. | The run-time behaviour is described **from the approved behaviour diagrams**:<br>• **Behaviour and interaction** — every relevant flow is an approved sequence diagram. Its participants are the components of the architecture diagram, and its messages show how they interact.<br>• **Software modes** — each component lists its modes and the transitions between them (e.g. *start-up → normal → degraded*).<br>• **Concurrency** — each component states what runs in parallel, which resources are shared and how access to them is coordinated (e.g. *sign-ins run in parallel; the failure counter is updated atomically*).<br><br>The document never copies or redraws the sequence diagrams. Modes and concurrency may be declared "not applicable" with a reason (e.g. *a single-threaded script with one mode*). | **Statement:** Behaviour from approved diagrams<br>**Evidence:** Sequence and state diagrams of the architecture<br>**Gate:** check_design_contract_gate<br>**What it verifies:** Every participant of every approved sequence diagram is a node of the architecture diagram, and so a component<br>────────────────<br>**Statement:** Modes and concurrency stated<br>**Evidence:** The modes and concurrency of every component<br>**Gate:** check_design_contract_gate<br>**What it verifies:** Every component states both, or declares each not applicable with a reason, and every transition goes to one of its own modes<br>────────────────<br>**Not checkable:** that the described behaviour is correct — the architect approves it at checkpoint 1 |
|  | BP3: Analyze the software architecture | #21 Why-comments + ADRs<br>#50 Resource budgets + dynamic behaviour | Documentation, Modularity | G4 Architecture model | Equivalent | **Keep #21 and #50** (2026-09-30). Open, as in SWE.1 BP3: support for project **estimates** is not covered. **R3 resolved (2026-10-01): #50 folded into the architecture document** (resource budget per component); estimates closed with a Size per component. | The architecture is analysed before it is agreed:<br>• **Diagram critique** — the architecture diagram is checked for missing trust boundaries, components with overlapping responsibilities, ambiguous or bidirectional flows, and missing cross-cutting concerns (observability, security).<br>• **Technical aspects** — each component states its **resource budget** (e.g. time, memory, throughput), with value and unit, inside the architecture document.<br>• **Design decisions** — every non-obvious decision is recorded in an ADR with its rationale and the alternatives rejected, and is referenced from the code it affects.<br>• **Tech stack** — the first design decision: language, runtime, frameworks, libraries and data stores with exact versions, one command per verification suite and check, and the scanners, chosen against the alternatives in a decision record and approved by the architect (checkpoint 3) before any component is designed.<br>• **Size** — each component carries a relative size (S, M, L or XL) as input for project planning, as requirements do in SWE.1 BP3. | **Statement:** Diagram critique (structural part)<br>**Evidence:** The diagram source, read through its adapter<br>**Gate:** check_diagram_contract_gate<br>**What it verifies:** No unlabelled edge, no dangling endpoint, no orphan node<br>────────────────<br>**Statement:** Budget and size per component<br>**Evidence:** The architecture document<br>**Gate:** check_design_contract_gate<br>**What it verifies:** Every component has a resource budget with value and unit, and a size from S, M, L, XL<br>────────────────<br>**Statement:** Decisions recorded<br>**Evidence:** ADR files + ADR markers in the code<br>**Gate:** verify_decision_records_gate<br>**What it verifies:** Every ADR marker resolves to an existing ADR file<br>────────────────<br>**Not checkable:** missing trust boundaries, overlapping responsibilities and missing cross-cutting concerns — the architect reviews them at checkpoint 1<br>────────────────<br>**Statement:** Tech stack decided<br>**Evidence:** The stack file + its decision record<br>**Gate:** check_stack_decision_gate<br>**What it verifies:** The stack follows *stack.v1* with exact versions, its decision record exists, and every suite a requirement names has a command<br>────────────────<br>**Statement:** Tech stack approved first<br>**Evidence:** The recorded approval of checkpoint 3 + the first component design<br>**Gate:** verify_stack_approval_gate<br>**What it verifies:** The architect approved the current stack before any component was designed |
|  | BP4: Ensure consistency and establish bidirectional traceability | #17 Design covers every REQ/AC + sign-off<br>#42 REQs derived from the diagram | Code review, Requirements-driven | G2 Trace links | Equivalent | **Keep #17 and #42** (2026-09-30): #42 traces requirements to architecture elements, #17 traces the architecture back to every requirement and acceptance criterion. | The architecture and the software requirements are traceable in both directions through the **Derived from** links described in SWE.1 BP5 (every requirement names the diagram element it comes from, every diagram element is covered by at least one requirement, and no link points to something that does not exist). In addition:<br>• **Acceptance criteria** — the architecture states which component meets each software requirement (*meets: [REQ-0011]*), and with it every acceptance criterion of that requirement; since a requirement holds one behaviour (SWE.1), the requirement is the right grain. It is approved before implementation. | **Statement:** Requirements ↔ architecture<br>**Evidence:** Derived from fields + the diagram elements<br>**Gate:** verify_requirements_to_diagram_link_gate<br>**What it verifies:** As in SWE.1 BP5: both directions, no dangling link<br>────────────────<br>**Statement:** Acceptance criteria assigned<br>**Evidence:** The meets list of every component + the software requirements<br>**Gate:** check_design_contract_gate<br>**What it verifies:** Every software requirement, with its acceptance criteria, is met by a component, and no component meets a requirement that does not exist<br>────────────────<br>**Statement:** Approved before implementation<br>**Evidence:** The recorded diagram approval + the first code commit<br>**Gate:** verify_diagram_approval_gate<br>**What it verifies:** The architecture approval is dated before any implementation commit |
|  | BP5: Communicate the agreed software architecture | #1 Two tracks never share a PR<br>#2 CODEOWNERS approve architecture<br>#43 Human diagram approval | Architecture governance, Requirements-driven | G3 Reviewed merge + tag | ⚠️ Ours heavier — 3 vs 1 | **Keep #1, #2 and #43** (2026-09-30): heavier than ASPICE requires, kept deliberately as the framework's essence (two tracks, diagram-first). Open: #43 must record its approval on disk to be checkable. | The architecture is agreed and communicated through the repository:<br>• **Own track** — a pull request changes either the architecture or a feature, never both; architecture changes go on their own branch and are reviewed on their own.<br>• **Diagram approval** — the architecture diagrams are approved by a human before anything is derived from them, and that approval is recorded in the repository (as in SWE.1 BP6).<br>• **Agreement** — the pull request is approved by the architecture's owners. Merged means agreed.<br>• **Communication** — the merged architecture document, with its diagrams, is the reference every feature builds on.<br>• **Baseline** — every release tag records which architecture was agreed at that moment. | **Statement:** Own track<br>**Evidence:** The paths changed by each pull request + its branch<br>**Gate:** check_track_rule_gate<br>**What it verifies:** No pull request changes both architecture and feature paths; architecture changes come from an architecture branch<br>────────────────<br>**Statement:** Diagrams approved<br>**Evidence:** The recorded diagram approvals<br>**Gate:** verify_diagram_approval_gate<br>**What it verifies:** Every architecture diagram has a recorded human approval before anything is derived from it<br>────────────────<br>**Statement:** Approved by the architecture owners<br>**Evidence:** Review records + code owners of the architecture<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** Every architecture pull request is approved by a person among the architecture's owners<br>────────────────<br>**Relies on:** SUP.8 BP5 for the release baseline (verify_baseline_gate) — no SWE gate of its own |
| SWE.3 | BP1: Specify the static aspects of the detailed design | #13 Processing flow with REQ links<br>#14 Module interfaces | Modularity | G5 Detailed design | 🟡 Partial | **Adopt G5 detailed design with ranges and units** (2026-09-30): per component, its units and their interfaces, each input and output with its **valid value range** and **physical or measurement unit**; a language-agnostic design document in the same format as the architecture model, checked by `check_detailed_design_contract_gate`. Closes the 🟡. #13 is superseded by G5 (see SWE.3 BP2). Open: whether #14 is superseded by G5 or stays at module level inside the architecture model. **R4 resolved (2026-10-01): one detailed design per component**; a feature amends the documents of the components it touches. **#14 superseded (2026-10-01):** component interfaces live in the architecture (SWE.2 BP1), unit interfaces in this detailed design. | Every component has its own detailed-design document, which every feature that changes the component keeps up to date:<br>• **Units** — the software units the component is made of, each with its responsibility.<br>• **Interfaces** — the interfaces of each unit. For every input and output, its type, its **valid range** and its **unit of measure** (e.g. *temperature: number, 0 to 150, °C*).<br>• **Relationships** — how the units depend on and call each other.<br>• **From the diagrams** — every unit appears in its component's design diagram, drawn at this stage and agreed at the pull request (SWE.3 BP5: the reviewer agent; a person only for a question of what is wanted). The document never copies or redraws the diagram: every unit names the node it comes from (e.g. *derived_from: auth-service#check-credentials*), and every node is a unit.<br><br>Inputs and outputs that are not numeric declare range and unit as "not applicable". | **Statement:** Every component has a detailed design<br>**Evidence:** The detailed-design documents + the architecture components<br>**Gate:** check_detailed_design_contract_gate<br>**What it verifies:** Every architecture component has its detailed-design document<br>────────────────<br>**Statement:** Interfaces with range and unit<br>**Evidence:** The unit interfaces<br>**Gate:** check_detailed_design_contract_gate<br>**What it verifies:** Every numeric input and output has type, valid range and unit; non-numeric ones declare not applicable<br>────────────────<br>**Statement:** Units from the design diagram<br>**Evidence:** The derived_from link of every unit + the component's design diagram<br>**Gate:** check_detailed_design_contract_gate<br>**What it verifies:** Every unit comes from a node of its component's design diagram, and every node is a unit |
|  | BP2: Specify the dynamic aspects of the detailed design | #11 Diagram-first design<br>#13 Processing flow with REQ links | Documentation, Modularity | G5 Detailed design | Equivalent | **G5 covers static and dynamic; #13 superseded** (2026-09-30): the detailed design document holds both the units' interfaces (BP1) and their interactions (BP2); #13 stops being a practice. #11 stays inside the architecture model. **R5 resolved (2026-10-01):** no extra field — each sequence-diagram message already produces an acceptance criterion (SWE.1 BP1), so the requirement link of the behaviour is kept. | The detailed design describes how the units of a component interact:<br>• **Interactions** — every relevant interaction between units is a sequence diagram agreed at the pull request (SWE.3 BP5), consistent with the component's behaviour in the architecture (SWE.2 BP2: the architecture shows how components behave and interact in approved sequence diagrams, including their modes and concurrency).<br>• **Link to requirements** — each message in those diagrams corresponds to an acceptance criterion of a requirement (SWE.1 BP1: requirements are derived from approved diagrams, and each message in a sequence diagram produces an acceptance criterion), so every step of the behaviour traces back to a requirement.<br><br>The document never copies or redraws these diagrams; it names them. | **Statement:** Interactions as sequence diagrams<br>**Evidence:** The detailed-design sequence diagrams<br>**Gate:** check_detailed_design_contract_gate<br>**What it verifies:** Every relevant interaction is a sequence diagram that names only declared units, consistent with the architecture's flows<br>────────────────<br>**Not checkable:** that each message corresponds to the right acceptance criterion — the architect confirms requirements at checkpoint 2 |
|  | BP3: Develop the software units | #7 Failing test first<br>#18 Code passes the tests<br>#19 Module-as-directory<br>#22 Structured logging + asserting test<br>#25 Lint + format pass | Logging, Modularity, Static analysis, Testability | G6 Code ↔ design links<br>G7 Coding principles as tools | ⚠️ Ours heavier — 5 vs 2 | **Adopt G6; #19 dropped; screaming architecture encouraged by defaults** (2026-10-01): every source file carries an `@unit[<unit-id>]` marker checked in both directions by `verify_code_to_design_link_gate`; no directory layout is enforced, so `check-module-structure.sh` is retired. The scaffold and the default TDD plugin create and use one folder per module, as a default — not a practice, nothing is checked. **Adopt G7 for #25** (2026-10-01): lint, format and static analysis declared in `stack` with pinned versions, required to pass (`check_stack_commands_gate`). **Move #7, #18, #22** out of this row (2026-10-01): they stay practices, where they already appear — #7 in SWE.4 BP1, #18 in SWE.4 BP3, #22 in SWE.5 BP4 (with #56 in SWE.1). | Every software unit is developed consistently with its detailed design and according to the coding principles:<br>• **Link to the design** — every source file states, with a marker, the unit it implements (e.g. *@unit[parse-csv]*). Every unit in the detailed design is implemented by at least one source file.<br>• **Coding principles** — the lint, format and static-analysis tools the product declares, with pinned versions, pass with zero errors.<br><br>By default, the scaffold creates one folder per component, so the code's structure mirrors the architecture. It is a default, not a rule: nothing checks it. | **Statement:** Code ↔ design units<br>**Evidence:** Unit markers in the source files + the detailed designs<br>**Gate:** verify_code_to_design_link_gate<br>**What it verifies:** Every source file names an existing unit, and every unit is implemented by at least one source file<br>────────────────<br>**Statement:** Coding principles<br>**Evidence:** The lint, format and static-analysis commands declared with pinned versions<br>**Gate:** check_stack_commands_gate<br>**What it verifies:** Each declared command runs with its pinned version and passes with zero errors<br>────────────────<br>**Not checkable:** the default folder layout — a default, not a rule |
|  | BP4: Ensure consistency and establish bidirectional traceability | #20 `@sdoc` markers, no orphans<br>#51 Design ↔ code consistency | Inspectability, Modularity | G6 Code ↔ design links | Equivalent | **Keep #20; #51 superseded by G6** (2026-10-01): #20 links code → requirement, G6 links code → design unit, both checked in both directions by `verify_code_to_design_link_gate`; #51 (modules and ports ↔ code) stops being a practice, as G6 covers the same at unit level. | The detailed design, the code and the requirements are traceable to each other:<br>• **Detailed design ↔ architecture** — every detailed design belongs to a component in the architecture, and every component in the architecture has its detailed design.<br>• **Code ↔ detailed design** — the unit markers in the code (SWE.3 BP3: every source file names its unit, and every unit is implemented) link each unit to its code in both directions.<br>• **Code ↔ requirements** — every source file that implements a requirement carries that requirement's marker (e.g. *@sdoc[REQ-0047]*), and no marker names a requirement that does not exist.<br>• **Detailed design ↔ requirements** — there is no separate link. It comes from combining the other links (unit → code → requirement), which avoids the redundancy ASPICE warns against. | **Statement:** Detailed design ↔ architecture<br>**Evidence:** The detailed-design documents + the architecture components<br>**Gate:** check_detailed_design_contract_gate<br>**What it verifies:** Every detailed design belongs to an existing component, and every component has one<br>────────────────<br>**Statement:** Code ↔ units and requirements<br>**Evidence:** Unit and requirement markers in the source files<br>**Gate:** verify_code_to_design_link_gate<br>**What it verifies:** Every unit is linked to its code in both directions, every requirement-implementing file carries an existing requirement marker, and no marker is orphan |
|  | BP5: Communicate the agreed software detailed design and the developed software units | #30 Four-eyes review + checklist | Code review | G3 Reviewed merge + tag | Equivalent | **Keep #30** (2026-10-01): review by a non-author plus a completed checklist — slightly stricter than G3. **Reviewer revised 2026-10-01 (operating model, option C):** reviewer agent on every pull request + human approval on a deterministic sample. | The detailed design and the code are agreed and communicated through the repository:<br>• **Agreement** — every pull request that changes a detailed design or code is reviewed by a **reviewer agent** that is not its author, with the review checklist completed (correctness, style, traceability, and logging for a change with code). The person is not asked to review the build: they decide what is wanted and whether it was achieved. A **person** answers, on a review in plain words, one answer per question, a question of what is wanted — a gap a story of the design marks that no requirement answers, a weakened test, a finding closed without a change, the reviewer agent's request, a change of the product's settings — and approves every architecture pull request; the results of the build come to them at checkpoint 4 (SWE.6 BP5). Merged means agreed.<br>• **Communication** — the pull request notifies the reviewers, and the merged documents and code are the reference for everyone.<br>• **Baseline** — every release tag records which detailed design and which code were agreed at that moment. | **Statement:** Reviewed by an agent that is not the author<br>**Evidence:** The pull request's review record<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** Every merged pull request has an approving review from a reviewer agent different from its author, with the checklist completed<br>────────────────<br>**Statement:** A person's answer where they can judge<br>**Evidence:** The pull request's files + the review record, its stories and their gaps + the person's answers and approval<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** Every architecture pull request and every one asking a question of what is wanted has a person's approval of its head, with every question answered yes<br>────────────────<br>**Not checkable:** the quality of the review itself — the person's review checks it where it matters |
| SWE.4 | BP1: Specify software unit verification measures | #7 Failing test first<br>#52 Verification strategy | Testability | G8 Verification plan | Equivalent | **Adopt G8 verification plan** (2026-10-01): #52 extended with a section per level — unit, integration, software, validation. **#7 test first, option A** (2026-10-01): CI checks that the test commit comes before the code commit and that the test fails on that commit. | Every software unit has its verification measures specified before its code is written:<br>• **Verification plan** — one plan, with a section per level (unit, integration, software, validation). For unit verification it states the techniques, the pass/fail criteria, the entry and exit criteria, and the infrastructure needed (e.g. *test runner, mocks*).<br>• **From the acceptance criteria** — every unit's tests are derived from the acceptance criteria of the requirements it implements (SWE.1 BP1: each criterion is a Given/When/Then condition, derived from a message in the diagram).<br>• **Test first** — the test is committed before the code it verifies, and it fails on that commit. The code that makes it pass comes in a later commit. CI checks both the order and the failure. | **Statement:** Defined in the plan<br>**Evidence:** The unit section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section exists with techniques, pass/fail criteria, entry and exit criteria and infrastructure<br>────────────────<br>**Statement:** Test first<br>**Evidence:** The commit history of each pull request + the test results per commit<br>**Gate:** verify_test_first_gate (new)<br>**What it verifies:** For every new unit test, the test commit comes before the code commit, and the test fails on its own commit<br>────────────────<br>**Not checkable:** that the tests are derived meaningfully from the acceptance criteria — left to the reviewer |
|  | BP2: Select software unit verification measures | #26 Test evidence + coverage threshold<br>#52 Verification strategy | Testability | G8 Verification plan | Equivalent | **Selection, regression and coverage in the G8 plan** (2026-10-01): the unit section of the verification plan states which tests run, the regression rule and the minimum code coverage (from #26); CI also checks that every unit in the release has at least one selected test. | The unit tests to run are chosen by documented rules:<br>• **Selection criteria** — the verification plan (SWE.4 BP1: one document in the product, with a section per level: unit, integration, software, validation) states which unit tests run and when (e.g. *every unit test on every pull request*).<br>• **Regression** — when code changes, the existing unit tests run again, so a change cannot silently break what already worked. The plan states which ones (e.g. *all of them*, or *those of the changed component*).<br>• **Coverage of the release** — every unit in the release has at least one selected test, and the tests reach the minimum code coverage the plan declares (e.g. *80 % of lines*). CI checks both. | **Statement:** Selection, regression and coverage defined<br>**Evidence:** The unit section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section states the selection, the regression rule and the minimum code coverage<br>────────────────<br>**Statement:** Every unit in the release has a test<br>**Evidence:** Unit markers in the tests + the units of the release<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** Every unit in the release has at least one selected test<br>────────────────<br>**Statement:** Coverage reached<br>**Evidence:** The coverage result of the declared command<br>**Gate:** check_stack_commands_gate<br>**What it verifies:** The measured code coverage meets the minimum declared in the plan<br>────────────────<br>**Statement:** Within the time budget<br>**Evidence:** Each suite's run time + each test's JUnit time<br>**Gate:** check_time_budget_gate<br>**What it verifies:** Every suite and every unit test ran within the plan's budget, or the default; a looser budget gives its reason |
|  | BP3: Verify the software units | #18 Code passes the tests<br>#26 Test evidence + coverage threshold<br>#27 Unit + security tests pass | Testability | G9 Recorded results | ⚠️ Ours heavier — 3 vs 1 | **Adopt G9 recorded results** (2026-10-01): merges #18, #27 and the evidence part of #26; the coverage threshold went to BP2. | Every unit test selected by the verification plan runs on every CI run, and its result is recorded:<br>• **Run** — CI runs the unit tests with the test command the product declares.<br>• **Pass** — every selected test passes, and a failing test blocks the merge. The unit's security tests run with them (e.g. *rejects malformed input*).<br>• **Recorded results** — every run stores a machine-readable result for each test (pass or fail, duration, and which test it belongs to; e.g. *a JUnit XML file*), kept for every release. | **Statement:** Unit tests pass and are recorded<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** The tests ran with the declared command, every selected unit test has a result, and it passed<br>────────────────<br>**Statement:** Results kept per release<br>**Evidence:** Artifacts of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every release has its unit-test results stored |
|  | BP4: Ensure consistency and establish bidirectional traceability | #10 Traceability matrix<br>#20 `@sdoc` markers, no orphans | Inspectability | G9 Recorded results | 🟡 Partial | **Tests carry the unit marker; G9 links results to tests** (2026-10-01): closes the 🟡 (results ↔ measures). | Unit tests, units and results are traceable to each other:<br>• **Tests ↔ units** — every unit test names, with a marker, the unit it verifies (e.g. *@unit[parse-csv]*), and every unit in the detailed design has at least one test.<br>• **Results ↔ tests** — every recorded result names the test that produced it (SWE.4 BP3: every run stores a pass/fail result per test), and every selected test has a result in every run.<br>• **Consistency** — no marker names a unit that does not exist. | **Statement:** Tests ↔ units<br>**Evidence:** Unit markers in the tests + the detailed designs<br>**Gate:** verify_code_to_design_link_gate<br>**What it verifies:** Every unit test names an existing unit, and every unit has at least one test<br>────────────────<br>**Statement:** Results ↔ tests<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** Every result belongs to an existing test, and every selected test has a result |
|  | BP5: Summarize and communicate the results | #10 Traceability matrix<br>#26 Test evidence + coverage threshold | Inspectability, Testability | G10 Generated report | Equivalent | **Unit summary in the generated report (G10)** (2026-10-01): no new practice. | The results of unit verification are summarised and communicated on every CI run:<br>• **Summary** — the report generated on every CI run (SWE.1 BP5: one report showing, for every requirement, its links, tests and code, with the latest pass/fail) includes, per unit, how many tests passed and failed and the code coverage reached.<br>• **Communication** — the summary appears in the pull request's CI run, where the author and reviewers see it, and is kept as an artifact for every release. | **Statement:** Unit summary generated<br>**Evidence:** The report of the CI run<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report contains, per unit, the passed and failed tests and the coverage reached<br>────────────────<br>**Statement:** Kept for every release<br>**Evidence:** Artifacts of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every release tag has its report stored |
| SWE.5 | BP1: Specify software integration verification measures | #28 Integration test per interaction<br>#52 Verification strategy | Testability | G8 Verification plan | Equivalent | **Integration section of the G8 plan + #28, derived from the architecture diagrams** (2026-10-01). | Integration tests are specified before components are integrated:<br>• **Integration order** — the integration section of the verification plan (SWE.4 BP1: one document with a section per level) states the order in which components are integrated, and what must be true before each step (e.g. *storage before api; database migrated*).<br>• **From the architecture** — every interface between components, and every approved sequence diagram in the architecture (SWE.2 BP1–BP2: components, interfaces and behaviour diagrams), has at least one integration test.<br>• **Criteria and infrastructure** — each integration test states its technique, its pass/fail criteria, its entry and exit criteria, and the infrastructure it needs (e.g. *test database in a container*). | **Statement:** Defined in the plan<br>**Evidence:** The integration section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section states the integration order with preconditions, techniques, criteria, entry and exit criteria and infrastructure; the order names existing components<br>────────────────<br>**Statement:** Every interface and flow has an integration test<br>**Evidence:** Flow markers in the integration tests + the interfaces and sequence diagrams of the architecture<br>**Gate:** verify_tests_to_flows_link_gate<br>**What it verifies:** Every interface between components and every approved sequence diagram has at least one integration test |
|  | BP2: Specify verification measures for verifying the software component behavior | #28 Integration test per interaction<br>#44 Test at the paired V level | Inspectability, Testability | G8 Verification plan | Equivalent | **Component tests in the integration section of the G8 plan** (2026-10-01), marked with the component they verify; gates: verify_tests_to_components_link_gate, check_verification_plan_gate, verify_tests_to_requirements_link_gate. **#44 moved to SWE.6** (software requirements are verified there). | Every component is verified on its own, against what the architecture says it does:<br>• **Component tests** — each component has tests that exercise it through its own interfaces, as a black box (SWE.2 BP1–BP2: each component's responsibility, interfaces and behaviour diagrams). Every component test names its component with a marker (e.g. *@component[billing]*).<br>• **In the plan** — the integration section of the verification plan (SWE.4 BP1) states, for these tests, their technique, their pass/fail criteria, their entry and exit criteria, and the infrastructure they need (e.g. *a stub for the external payment service*). | **Statement:** Component tests exist<br>**Evidence:** Markers *@component[...]* in the tests + the component list in the architecture<br>**Gate:** verify_tests_to_components_link_gate<br>**What it verifies:** Every component in the architecture has ≥ 1 test with its marker, and no marker names a component that does not exist<br>────────────────<br>**Statement:** Defined in the plan<br>**Evidence:** The integration section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section exists, with technique, criteria, entry/exit and infrastructure filled in<br>────────────────<br>**Not checkable:** that the test is really black-box — left to the reviewer (SWE.3 BP5 checklist) |
|  | BP3: Select verification measures | #52 Verification strategy | Testability | G8 Verification plan | Equivalent | **Selection per integration step in the G8 plan** (2026-10-01): selection, regression and release coverage for integration and component tests. | The integration and component tests to run are chosen by documented rules:<br>• **Selection per step** — for each step of the integration order (SWE.5 BP1: the order in which components are integrated), the integration section of the verification plan states which integration tests run (e.g. *after integrating storage: every storage–api test*).<br>• **Regression** — when a component changes, the integration and component tests involving it run again. The plan states which ones (e.g. *every test of the changed component and its neighbours*).<br>• **Coverage of the release** — every integration step and every component in the release has at least one selected test. | **Statement:** Selection per step and regression<br>**Evidence:** The integration section of the plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** Every step of the integration order has its selection, and the regression rule exists<br>────────────────<br>**Statement:** Coverage of the release<br>**Evidence:** Markers *@component[...]* + integration order + the run's results<br>**Gate:** verify_tests_to_components_link_gate<br>**What it verifies:** Every step and every component has ≥ 1 test, and it ran<br>────────────────<br>**Not checkable:** whether the selection is good — left to the reviewer |
|  | BP4: Integrate the software elements and perform the integration verification | #18 Code passes the tests<br>#22 Structured logging + asserting test<br>#28 Integration test per interaction | Logging, Testability | G9 Recorded results | ⚠️ Ours heavier — 3 vs 1 | **Adopt G9 for integration results; keep #22 as the verification of observability requirements** (2026-10-01): #18 and #28 merge into G9. | The software is integrated step by step and verified at each step:<br>• **Integration** — components are integrated in the order and with the preconditions the verification plan states (SWE.5 BP1: integration order and preconditions per step), through the interfaces the architecture defines.<br>• **Integration tests** — after each step, the selected integration tests run (SWE.5 BP3: selection per step) and must pass. A failing test blocks the merge.<br>• **Logging verified** — for every requirement of kind observability (SWE.1 BP1), an integration test checks that the expected log events are emitted with their required fields (e.g. *start, end and error events carrying the requirement UID*).<br>• **Recorded results** — every run stores a pass/fail result for each integration test, linked to its test (SWE.4 BP3: one machine-readable result per test). | **Statement:** Every integration step verified<br>**Evidence:** The plan's integration order and selections + the integration suite's result file<br>**Gate:** verify_tests_to_components_link_gate<br>**What it verifies:** Every step of the order has at least one passing test among its selection<br>────────────────<br>**Statement:** Integration tests pass and are recorded<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_flows_link_gate<br>**What it verifies:** The integration suite wrote its results, and every integration test in them passed<br>────────────────<br>**Statement:** Logging verified<br>**Evidence:** Observability requirements + their tests (event names and required fields)<br>**Gate:** verify_log_events_gate<br>**What it verifies:** Every observability requirement has a passing integration test carrying its *@sdoc* marker and naming each of its events<br>────────────────<br>**Not checkable:** that the test checks the content of the logs meaningfully, beyond their presence — left to the reviewer |
|  | BP5: Perform the software component verification | #26 Test evidence + coverage threshold<br>#27 Unit + security tests pass<br>#28 Integration test per interaction | Testability | G9 Recorded results | ⚠️ Ours heavier — 3 vs 1 | **Adopt G9 for component results** (2026-10-01): merges the execution part of #26, #27, #28. "Executed" removed from BP2 to avoid duplication. | The component tests run, and their results are recorded:<br>• **Run** — on every CI run, the component tests selected for the release (SWE.5 BP3: selection per integration step) run and must pass. A failing test blocks the merge.<br>• **Recorded results** — each component test's pass/fail result is stored, linked to its test and to its component (SWE.5 BP2: every component test names its component with a marker). | **Statement:** Component tests pass<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_components_link_gate<br>**What it verifies:** Every component has a passing component test, and every integration result passed (verify_tests_to_flows_link_gate)<br>────────────────<br>**Statement:** Results linked to the component<br>**Evidence:** The result file + the *@component[...]* markers<br>**Gate:** verify_tests_to_components_link_gate<br>**What it verifies:** Every result belongs to a test marked with an existing component |
|  | BP6: Ensure consistency and establish bidirectional traceability | #20 `@sdoc` markers, no orphans<br>#42 REQs derived from the diagram<br>#44 Test at the paired V level | Inspectability, Requirements-driven | G9 Recorded results | 🟡 Partial | **Component and flow markers in tests; unit markers for unit interactions; G9 links results to tests** (2026-10-01): adds the *@flow[...]* marker and verify_tests_to_flows_link_gate; closes the 🟡. | Integration and component tests are traceable to the architecture, the detailed design and their results:<br>• **Tests ↔ architecture** — every component test names its component (SWE.5 BP2: marker *@component[...]*), and every integration test names, with a marker, the flow it verifies (e.g. *@flow[checkout]*, where *checkout* is an approved sequence diagram). Every component and every approved sequence diagram has at least one test.<br>• **Tests ↔ detailed design** — tests that exercise interactions between units name those units (SWE.4 BP4: marker *@unit[...]*).<br>• **Results ↔ tests** — every recorded result names the test that produced it (SWE.4 BP3: one result per test).<br>• **Consistency** — no marker names a component, flow or unit that does not exist. | **Statement:** Every component and flow has a test<br>**Evidence:** *@component[...]* and *@flow[...]* markers + the components and sequence diagrams of the architecture<br>**Gate:** verify_tests_to_components_link_gate (components) · verify_tests_to_flows_link_gate (flows, new)<br>**What it verifies:** Every component and every approved sequence diagram has ≥ 1 test, and no marker names one that does not exist<br>────────────────<br>**Statement:** Tests linked to units<br>**Evidence:** *@unit[...]* markers in the tests<br>**Gate:** verify_code_to_design_link_gate<br>**What it verifies:** No marker names a unit that does not exist<br>────────────────<br>**Statement:** Results linked to tests<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** Every result belongs to an existing test, and every selected test has a result |
|  | BP7: Summarize and communicate the results | #10 Traceability matrix<br>#26 Test evidence + coverage threshold | Inspectability, Testability | G10 Generated report | Equivalent | **Component and integration summary in the generated report (G10), as in SWE.4 BP5** (2026-10-01): no new practice. | The results of component and integration verification are summarised and communicated **the same way as unit results** (SWE.4 BP5: a summary in the report generated on every CI run, shown in the pull request and kept for every release), extended to these levels:<br>• **Summary** — the generated report includes how many tests passed and failed **per component, per integration step and per flow**.<br>• **Communication** — as in SWE.4 BP5, the summary appears in the pull request's CI run and is kept as an artifact for every release. | **Statement:** Summary generated<br>**Evidence:** The report of the CI run<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report exists for the run, generated from the current results, with the component, integration-step and flow sections<br>────────────────<br>**Statement:** Kept for every release<br>**Evidence:** Artifacts of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every release tag has its report stored |
| SWE.6 | BP1: Specify verification measures for the software verification | #34 Performance benchmarks<br>#35 NFR thresholds pass<br>#44 Test at the paired V level<br>#52 Verification strategy | Inspectability, Performance, Testability | G8 Verification plan | ⚠️ Ours heavier — 4 vs 1 | **Software section of the G8 plan; #34, #35, #44 as its pieces** (2026-10-01): functional requirements verified through their acceptance criteria, non-functional ones through their measurement method and threshold. Extended 2026-10-02 to system-level requirements (§ 2, *Scope decision*). | The integrated software is verified against every requirement of both levels (SWE.1 BP2: **Level** — system or software), because the software is the whole product. Tests are specified in advance:<br>• **Functional requirements** — every requirement has at least one software-level test that checks its acceptance criteria (SWE.1 BP1: Given/When/Then conditions), and the test names it with its marker (e.g. *@sdoc[REQ-0047]*).<br>• **Non-functional requirements** — every requirement of a non-functional kind is checked by the instrument its **measurement method** names (e.g. *a performance benchmark*), against its **threshold**.<br>• **System-level requirements** — verified by tests of the whole product from the outside (e.g. *an end-to-end test that places an order and checks that the invoice arrives within one minute*). A product without system-level requirements needs no such tests.<br>• **In the plan** — the software section of the verification plan (SWE.4 BP1: one document with a section per level) states the techniques, the pass/fail criteria, the entry and exit criteria, the order in which tests run, and the environment needed (e.g. *the software deployed in a test environment with sample data*). | **Statement:** Every requirement has its software-level test<br>**Evidence:** *@sdoc[...]* markers in the software-level tests (level declared by folder or file name)<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** Every requirement, system or software level, has ≥ 1 software-level test with its marker, and no marker names a requirement that does not exist<br>────────────────<br>**Statement:** Non-functional requirements have their instrument<br>**Evidence:** The measurement method in the requirement + the named test or benchmark<br>**Gate:** check_requirements_contract_gate<br>**What it verifies:** The instrument named in each measurement method exists<br>────────────────<br>**Statement:** Defined in the plan<br>**Evidence:** The software section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section exists, with techniques, criteria, entry/exit, order and environment filled in<br>────────────────<br>**Not checkable:** that the test really covers every acceptance criterion of the requirement — left to the reviewer |
|  | BP2: Select verification measures | #52 Verification strategy | Testability | G8 Verification plan | Equivalent | **Selection, regression and release coverage in the software section of the G8 plan, as in SWE.4 BP2** (2026-10-01). | The software-level tests to run are chosen **the same way as unit tests** (SWE.4 BP2: selection criteria, regression and release coverage, documented in the verification plan), applied to this level:<br>• **Selection and regression** — the software section of the verification plan states which software-level tests run and when, and which ones run again after a change (e.g. *all of them before every release*).<br>• **Coverage of the release** — every requirement in the release, system or software level, has at least one selected software-level test. | **Statement:** Selection and regression defined<br>**Evidence:** The software section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section states the selection and the regression rule<br>────────────────<br>**Statement:** Coverage of the release<br>**Evidence:** *@sdoc[...]* markers in the software-level tests + the requirements of the release<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** Every requirement in the release has ≥ 1 selected software-level test<br>────────────────<br>**Not checkable:** whether the selection is good — left to the reviewer |
|  | BP3: Verify the integrated software | #35 NFR thresholds pass<br>#44 Test at the paired V level | Inspectability, Performance | G9 Recorded results | Equivalent | **Adopt G9 for software-level results, as in SWE.4 BP3; #35 records the measured value of each non-functional requirement** (2026-10-01). | The software-level tests run, and their results are recorded **the same way as unit tests** (SWE.4 BP3: they run in CI, must pass, and every run stores a pass/fail result per test), applied to the integrated software:<br>• **Functional requirements** — the selected software-level tests run and must pass. A failing test blocks the release.<br>• **Non-functional requirements** — the measured value is recorded next to its threshold (e.g. *p95 latency 180 ms, threshold ≤ 200 ms*). If it does not meet the threshold, the test fails. | **Statement:** Software-level tests pass and are recorded<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** Every selected software-level test has a result, and it passed<br>────────────────<br>**Statement:** Thresholds met<br>**Evidence:** The measured value in the result + the threshold in the requirement<br>**Gate:** verify_nfr_thresholds_gate<br>**What it verifies:** Every non-functional requirement has a measured value, and it meets its threshold |
|  | BP4: Ensure consistency and establish bidirectional traceability | #10 Traceability matrix<br>#44 Test at the paired V level | Inspectability | G9 Recorded results | 🟡 Partial | **Requirement markers in software-level tests; G9 links results to tests, as in SWE.4 BP4** (2026-10-01): closes the 🟡. | Software-level tests, requirements and results are traceable to each other **the same way as unit tests** (SWE.4 BP4: tests name what they verify with a marker, and results name their test), applied to requirements:<br>• **Tests ↔ requirements** — every software-level test names the requirement it verifies (e.g. *@sdoc[REQ-0047]*), and every requirement, system or software level, has at least one (SWE.6 BP1).<br>• **Results ↔ tests** — every recorded result names the test that produced it.<br>• **Consistency** — no marker names a requirement that does not exist. | **Statement:** Tests linked to requirements in both directions<br>**Evidence:** *@sdoc[...]* markers in the software-level tests + the requirements<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** Every requirement has ≥ 1 software-level test, and no marker names a requirement that does not exist<br>────────────────<br>**Statement:** Results linked to tests<br>**Evidence:** The run's result file<br>**Gate:** verify_tests_to_requirements_link_gate<br>**What it verifies:** Every result belongs to an existing test, and every selected test has a result |
|  | BP5: Summarize and communicate the results | #10 Traceability matrix<br>#35 NFR thresholds pass | Inspectability, Performance | G10 Generated report | Equivalent | **Software-level summary in the generated report (G10), as in SWE.4 BP5** (2026-10-01): no new practice. | The results of software verification are summarised and communicated **the same way as unit results** (SWE.4 BP5: a summary in the report generated on every CI run, shown in the pull request and kept for every release), extended to this level:<br>• **Summary** — the generated report includes, **per requirement** (system and software level), its software-level tests and their latest pass/fail, and for non-functional ones, the measured value next to its threshold.<br>• **Communication** — as in SWE.4 BP5, the summary appears in the CI run and is kept as an artifact for every release.<br>• **Approval of the results** — checkpoint 4: on the pull request that brings the results, CI posts them in plain words and a person approves them requirement by requirement — every requirement of criticality high or of kind security it proves, and every one that did not pass, with its software-level tests described from the test alone, the measured value next to its threshold and the result, answered *achieved* or *not achieved*; the other requirements only counted. | **Statement:** Summary generated<br>**Evidence:** The report of the CI run<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report exists for the run, with the per-requirement section and the measured values<br>────────────────<br>**Statement:** Kept for every release<br>**Evidence:** Artifacts of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every release tag has its report stored<br>────────────────<br>**Statement:** The results approved by a person<br>**Evidence:** The verification report of the head + CI's checkpoint-4 review + the person's answers and approval<br>**Gate:** verify_delivery_reviewed_gate<br>**What it verifies:** The pull request that brings the results has a person's approval of its head, with every requirement asked answered *achieved*<br>────────────────<br>**Not checkable:** that the person read each line — the page asks only where judgement matters |
| VAL.1 | BP1: Specify validation measures for the product validation | #33 E2E per AC on staging<br>#36 PO acceptance recorded | Acceptance | G8 Verification plan<br>G11 Validation run | 🟡 Partial | **Validation specified from the wishes document (the stakeholder requirements), in the validation section of the G8 plan** (2026-10-01): wishes carry identifiers; scenarios carry *@wish[...]*; adds verify_acceptance_to_wishes_link_gate. Closes the 🟡. | Validation is specified in advance, from the customer's wishes:<br>• **From the wishes** — every wish in the wishes document (the stakeholder requirements) has at least one validation scenario showing, in the customer's terms, that the product serves its intended use. For example, wish *W-03 "cross with loaded carts"* → scenario *"a 1-tonne cart crosses on market day"*. Each scenario names its wish with a marker (e.g. *@wish[W-03]*).<br>• **In the plan** — the validation section of the verification plan (SWE.4 BP1: one document with a section per level) states, for each scenario, the technique (e.g. *guided demo, acceptance test, trial use*), the pass/fail criteria, the entry criteria, the order, and the environment: the product running in conditions close to the customer's (e.g. *staging with realistic data*). | **Statement:** Every wish has its validation scenario<br>**Evidence:** *@wish[...]* markers in the scenarios + the identifiers in the wishes document<br>**Gate:** verify_acceptance_to_wishes_link_gate (new)<br>**What it verifies:** Every wish has ≥ 1 scenario, and no marker names a wish that does not exist<br>────────────────<br>**Statement:** Defined in the plan<br>**Evidence:** The validation section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section exists, with technique, criteria, entry criteria, order and environment for every scenario<br>────────────────<br>**Not checkable:** whether the scenario truly reflects the customer's intended use — the customer decides that at acceptance (checkpoint 5) |
|  | BP2: Select validation measures | #52 Verification strategy | Testability | G8 Verification plan | 🟡 Partial | **Selection, regression and release coverage in the validation section of the G8 plan, as in SWE.4 BP2** (2026-10-01): coverage measured against the wishes. Closes the 🟡. | The validation scenarios to run are chosen **the same way as unit tests** (SWE.4 BP2: selection criteria, regression and release coverage, documented in the verification plan), applied to validation:<br>• **Selection and regression** — the validation section of the verification plan states which scenarios run before each release, and which ones run again after a change (e.g. *every scenario of a wish touched by the release*).<br>• **Coverage of the release** — every wish affected by the release has at least one selected scenario. | **Statement:** Selection and regression defined<br>**Evidence:** The validation section of the verification plan<br>**Gate:** check_verification_plan_gate<br>**What it verifies:** The section states the selection and the regression rule<br>────────────────<br>**Statement:** Coverage of the release<br>**Evidence:** *@wish[...]* markers + the wishes affected by the release<br>**Gate:** verify_acceptance_to_wishes_link_gate<br>**What it verifies:** Every wish affected by the release has ≥ 1 selected scenario<br>────────────────<br>**Not checkable:** whether the selection is good — left to the reviewer |
|  | BP3: Perform the validation and evaluate the results | #32 Staging deploy<br>#33 E2E per AC on staging<br>#36 PO acceptance recorded | Acceptance | G11 Validation run | ⚠️ Ours heavier — 3 vs 1 | **Adopt G11 validation run** (2026-10-01): merges #32, #33, #36 — deploy, run the scenarios, customer's decision (checkpoint 5). | Before every release, the customer validates the product in conditions close to real use:<br>• **Deployment** — the release candidate is deployed to a staging environment that resembles the customer's (e.g. *realistic data, the same integrations*).<br>• **Run and record** — the selected validation scenarios (VAL.1 BP2: chosen by wish) run against that deployment, and every result, pass or fail, is recorded next to its scenario and its wish.<br>• **Customer's decision** — the customer evaluates the results and records their decision, **accept** or **reject** with a reason (checkpoint 5). A rejection goes back as a new or amended wish. | **Statement:** Deployed and run<br>**Evidence:** The staging deployment record + the results of the scenarios<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** The release candidate was deployed, and every selected scenario has a recorded result<br>────────────────<br>**Statement:** Customer's decision recorded<br>**Evidence:** The acceptance file of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** The release has a decision from the customer, and it is accept<br>────────────────<br>**Not checkable:** the customer's judgement itself — that is what the decision is for |
|  | BP4: Ensure consistency and establish bidirectional traceability | #10 Traceability matrix<br>#36 PO acceptance recorded | Acceptance, Inspectability | G11 Validation run | 🟡 Partial | **Wish markers in scenarios; results named by scenario, as in SWE.4 BP4** (2026-10-01). Closes the 🟡. | Validation scenarios, wishes and results are traceable to each other **the same way as unit tests** (SWE.4 BP4: what is verified is named with a marker, and results name their test), applied to the wishes:<br>• **Scenarios ↔ wishes** — every scenario names its wish (VAL.1 BP1: marker *@wish[W-03]*), and every wish has at least one scenario.<br>• **Results ↔ scenarios** — every recorded result names the scenario that produced it (VAL.1 BP3: results recorded next to their scenario).<br>• **Consistency** — no marker names a wish that does not exist. | **Statement:** Scenarios linked to wishes in both directions<br>**Evidence:** *@wish[...]* markers + the identifiers in the wishes document<br>**Gate:** verify_acceptance_to_wishes_link_gate<br>**What it verifies:** Every wish has ≥ 1 scenario, and no marker names a wish that does not exist<br>────────────────<br>**Statement:** Results linked to scenarios<br>**Evidence:** The validation results of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every result belongs to an existing scenario, and every selected scenario has a result |
|  | BP5: Summarize and communicate the results | #10 Traceability matrix<br>#36 PO acceptance recorded | Acceptance, Inspectability | G10 Generated report | Equivalent | **Validation summary in the generated report (G10), as in SWE.4 BP5** (2026-10-01): delivered to the customer with the decision request. | The validation results are summarised and communicated **the same way as unit results** (SWE.4 BP5: a summary in the generated report, shown and kept for every release), extended to validation:<br>• **Summary** — the release report includes, **per wish**, its scenarios and their pass/fail, and the customer's decision.<br>• **Communication** — the summary is delivered to the customer together with the decision request (checkpoint 5), and kept as an artifact of the release. | **Statement:** Summary generated<br>**Evidence:** The release report<br>**Gate:** check_verification_report_gate<br>**What it verifies:** The report exists for the release, with the per-wish section and the customer's decision<br>────────────────<br>**Statement:** Kept for every release<br>**Evidence:** Artifacts of the release<br>**Gate:** verify_release_evidence_gate<br>**What it verifies:** Every release tag has its validation report stored |
| SUP.1 | BP1: Ensure independence of quality assurance | #30 Four-eyes review + checklist<br>#31 Protected merge | Code review, Version control | G14 CI gates + independent review | Equivalent | **SUP.1 pragmatic approach** (2026-10-01): gate integrity, required checks and human approval on CI changes; review independence from the operating model (option C). | Quality assurance is independent of whoever does the work:<br>• **Gates, not agents** — the rules are checked by deterministic scripts that no agent can influence.<br>• **Gates cannot be touched** — they live in the framework, a pinned, read-only submodule; a product can only change the framework version through its own pull request.<br>• **Gates cannot be switched off** — every gate is a required check of the main branch, and any change to the product's CI file needs a person's approval.<br>• **Independent review** — every pull request is reviewed by an agent that is not its author; a person answers the questions of what is wanted and approves the results (checkpoint 4). | **Statement:** Gates intact<br>**Evidence:** The framework submodule's SHA and its working tree<br>**Gate:** verify_framework_integrity_gate<br>**What it verifies:** The framework matches the pinned SHA, with no local changes<br>────────────────<br>**Statement:** Gates cannot be switched off<br>**Evidence:** Branch protection + the code owners of the CI file<br>**Gate:** verify_required_checks_gate<br>**What it verifies:** Every product gate is a required check, and the CI file requires a person's approval to change<br>────────────────<br>**Not checkable:** conflicts of interest between people — left to the organisation |
|  | BP2: Define the criteria for quality assurance | — | — | G14 CI gates + independent review | 🟡 Partial | **SUP.1 pragmatic approach** (2026-10-01): the rulebook's completeness is a framework test, not a product gate. | The quality criteria are written down, complete and published:<br>• **The rulebook** — every practice, its evidence and its gate are published in the framework's practice table, versioned with the framework.<br>• **Complete** — every practice has a gate, and every gate belongs to a practice. The framework checks this before every framework release.<br>• **Known to the product** — a product uses exactly the rulebook of the framework version it pins. | **Statement:** Rulebook complete<br>**Evidence:** The practice table + the gate scripts in the framework<br>**Gate:** Framework test (rulebook completeness) — runs in the framework's CI, not the product's<br>**What it verifies:** Every practice names an existing gate, and every gate script belongs to a practice<br>────────────────<br>**Statement:** Product uses a known rulebook<br>**Evidence:** The pinned framework SHA<br>**Gate:** verify_framework_integrity_gate<br>**What it verifies:** The product runs the rulebook of a released framework version |
|  | BP3: Assure quality of the work products | #17 Design covers every REQ/AC + sign-off<br>#30 Four-eyes review + checklist | Code review | G14 CI gates + independent review | Equivalent | **SUP.1 pragmatic approach** (2026-10-01): reference only — the work products are checked by the SWE and VAL gates. | Every work product is checked against its criteria by the gates defined for it in the engineering and validation processes (SWE.1–SWE.6, VAL.1: requirements, architecture, detailed design, code, tests and validation results). SUP.1 adds no check of its own here; it relies on those gates being intact and required (BP1). | **No gate of its own:** relies on the SWE and VAL gates, kept intact and required by BP1 |
|  | BP4: Assure quality of the process activities | #1 Two tracks never share a PR<br>#7 Failing test first<br>#24 Conventional Commits + REQ | Architecture governance, Testability, Version control | G14 CI gates + independent review | 🟡 Partial | **SUP.1 pragmatic approach** (2026-10-01): reference only — the process steps are checked by the SWE and VAL gates. | Every process step that matters is checked by the gates defined for it in the engineering and validation processes — for example, the diagram approved before requirements are derived (SWE.1 BP6), the test committed before the code (SWE.4 BP1), the customer's decision before a release (VAL.1 BP3). SUP.1 adds no check of its own here. | **No gate of its own:** relies on the SWE and VAL gates, kept intact and required by BP1 |
|  | BP5: Summarize and communicate quality assurance activities and results | #10 Traceability matrix | Inspectability | G13 Trend report | 🟡 Partial | **SUP.1 pragmatic approach** (2026-10-01): summary per run and quality trends in the release report — no scheduled jobs. | The results of quality assurance are summarised and communicated:<br>• **Per run** — every CI run shows which gates passed and which failed.<br>• **Trends per release** — the release report counts the faults opened and closed since the previous release, by gate and by type (e.g. *4 failures of the requirement gate, 1 escalated fault*), so repeated weaknesses become visible. | **Statement:** Trends in the release report<br>**Evidence:** The fault issues opened and closed since the previous release<br>**Gate:** report_quality_trends_gate<br>**What it verifies:** The release report contains the trend section, generated from the tracker<br>────────────────<br>**Not checkable:** whether anyone acts on the trends — left to the organisation |
|  | BP6: Ensure the resolution of non-conformances | #31 Protected merge<br>#54 Problem tracked to closure | Feedback loop, Version control | G12 Issue workflow<br>G14 CI gates + independent review | Equivalent | **SUP.1 pragmatic approach** (2026-10-01): a failing gate blocks; faults found outside a gate are tracked as labelled issues. | Every fault found by quality assurance is fixed:<br>• **Found by a gate** — a failing gate blocks the merge until the fault is fixed.<br>• **Found outside a gate** — a fault found by the reviewer or a person is recorded as an issue labelled *non-conformance*, and is closed only with a link to the pull request that fixes it. | **Statement:** Failing gates block<br>**Evidence:** Branch protection<br>**Gate:** verify_required_checks_gate<br>**What it verifies:** Every gate is a required check, so no merge happens with a red gate<br>────────────────<br>**Statement:** Faults outside gates closed with their fix<br>**Evidence:** Non-conformance issues + their links<br>**Gate:** check_nonconformances_gate<br>**What it verifies:** At release, every closed non-conformance issue links the pull request that fixed it, or, for a delivery that was right, carries its acceptance |
|  | BP7: Escalate non-conformances | — | — | G15 Escalation rule | ❌ Gap | **SUP.1 pragmatic approach** (2026-10-01): escalation checked at release — no daily job. | No fault is forgotten:<br>• **Limit** — the product declares how long a non-conformance may stay open (e.g. *30 days*).<br>• **Escalation** — a non-conformance older than the limit must be escalated: labelled *escalated* and assigned to a person who can decide.<br>• **Checked at release** — a release cannot go out while an over-age non-conformance is not escalated. | **Statement:** Over-age faults escalated<br>**Evidence:** Non-conformance issues: age, label, owner<br>**Gate:** check_escalations_gate<br>**What it verifies:** At release, every non-conformance older than the limit is labelled escalated and has an owner<br>────────────────<br>**Not checkable:** that the escalation leads to a decision — left to the organisation |
| SUP.8 | BP1: Identify the configuration items | #53 Release baseline tag | Version control | G16 Configuration plan | 🟡 Partial | **SUP.8 pragmatic approach** (2026-10-01): the framework declares the default list of configuration items; the product may extend it. | The work products under configuration management are declared:<br>• **The list** — the framework declares which work products are configuration items: the wishes, the diagrams, the requirements, the architecture and detailed designs, the verification plan, the code, the tests, the product configuration, the plugin lockfile and the framework version.<br>• **Extensions** — a product may add its own items to the list, never remove the framework's. | **Statement:** Every declared item is under version control<br>**Evidence:** The list of configuration items + the repository<br>**Gate:** check_config_items_gate<br>**What it verifies:** Every declared item exists and is tracked by git — none is missing, untracked or ignored |
|  | BP2: Define the configuration item properties | — | — | G16 Configuration plan | ❌ Gap | **SUP.8 pragmatic approach** (2026-10-01): the status of an item is derived from where it is in git — no extra field. | Every configuration item has a status, given by where it is:<br>• **In work** — it exists only on a branch.<br>• **Agreed** — it has been merged into the main branch (after the approvals of SWE.1 BP6 and SWE.2 BP5, where they apply).<br>• **Released** — it is contained in a release tag.<br>• **Superseded** — a later version replaced it; git keeps the history. | **No gate of its own:** the status is derived from git, which records exactly where every item is |
|  | BP3: Establish the configuration management | #3 One open architecture PR<br>#24 Conventional Commits + REQ<br>#31 Protected merge | Architecture governance, Version control | G3 Reviewed merge + tag | ⚠️ Ours heavier — 3 vs 1 | **SUP.8 pragmatic approach** (2026-10-01): git with branches and pull requests is the configuration management system. | Configuration management uses git:<br>• **Repository** — every configuration item lives in the product's git repository.<br>• **Parallel work** — every change is made on its own branch; conflicts between parallel changes are resolved when merging, and architecture changes travel on their own branch (SWE.2 BP5).<br>• **Main branch** — the main branch is the only source of what is agreed. | **Statement:** The main branch is protected<br>**Evidence:** The host's branch-protection settings<br>**Gate:** verify_history_kept_gate<br>**What it verifies:** The main branch accepts changes only through pull requests |
|  | BP4: Control the modifications | #31 Protected merge<br>#55 PR records change analysis | Version control | G3 Reviewed merge + tag | Equivalent | **SUP.8 pragmatic approach** (2026-10-01): modifications only through reviewed pull requests; no force-push, no deletion. **Commit conventions added 2026-10-01:** reuses check-commit-message, check-commit-range and check-branch-name as check_commit_conventions_gate. | No configuration item changes without control:<br>• **Through a pull request** — every change reaches the main branch only through a reviewed pull request; nobody pushes to it directly.<br>• **History cannot be rewritten** — force-pushing to the main branch and deleting it are forbidden, so every past state stays recoverable.<br>• **Conventional commits** — every commit message follows Conventional Commits and names the requirement or issue it serves (e.g. *feat(parser): reject empty files REQ-0047*), and every feature branch is named after its requirement (e.g. *feature/REQ-0047-empty-files*); architecture branches are *arch/slug*. | **Statement:** Changes are controlled<br>**Evidence:** The host's branch-protection settings<br>**Gate:** verify_history_kept_gate<br>**What it verifies:** Pull requests and reviews are required, force-push and deletion are disabled on the main branch<br>────────────────<br>**Statement:** Commit and branch conventions<br>**Evidence:** Commit messages of the pull request + its branch name<br>**Gate:** check_commit_conventions_gate<br>**What it verifies:** Every non-merge commit is a Conventional Commit naming a requirement or issue, and the branch follows the naming convention |
|  | BP5: Establish baselines | #49 REQs agreed via PR + baseline<br>#53 Release baseline tag | Requirements-driven, Version control | G3 Reviewed merge + tag | Equivalent | **SUP.8 pragmatic approach** (2026-10-01): every release is an annotated tag on the main branch. | Baselines are recorded as git tags:<br>• **Release baseline** — every release is an annotated tag on the main branch (e.g. *v1.4.0*), recording what was delivered.<br>• **Internal baseline** — every merge into the main branch is an agreed state that can be referenced. | **Statement:** Every release has its baseline<br>**Evidence:** Release tags<br>**Gate:** verify_baseline_gate<br>**What it verifies:** Every release is an annotated tag that points to a commit on the main branch |
|  | BP6: Summarize and communicate the configuration status | #10 Traceability matrix<br>#46 Requirements overview current | Inspectability, Requirements-driven | G10 Generated report<br>G16 Configuration plan | 🟡 Partial | **SUP.8 pragmatic approach** (2026-10-01): the release report states what changed and which versions are pinned. | The configuration status is communicated with every release:<br>• **What changed** — the release report lists the configuration items changed since the previous release.<br>• **What is pinned** — it states the framework version and the plugin versions the release was built with. | **Statement:** Status in the release report<br>**Evidence:** The release report<br>**Gate:** verify_baseline_gate<br>**What it verifies:** The release report contains the list of changed items and the pinned framework and plugin versions |
|  | BP7: Ensure completeness and consistency | #53 Release baseline tag | Version control | G16 Configuration plan | Equivalent | **SUP.8 pragmatic approach** (2026-10-01): a release tag must contain every declared configuration item. | Every baseline is complete and consistent:<br>• **Complete** — the release tag contains every declared configuration item (BP1).<br>• **Consistent** — the framework version and the plugin versions are pinned in the tag (the framework commit and the plugin lockfile), so the release can be rebuilt exactly. | **Statement:** The baseline is complete<br>**Evidence:** The release tag + the list of configuration items<br>**Gate:** verify_baseline_gate<br>**What it verifies:** Every declared item is present in the tag, and the framework commit and the plugin lockfile are pinned |
|  | BP8: Verify the availability of backup and recovery mechanisms | — | — | G16 Configuration plan | ❌ Gap | **SUP.8 pragmatic approach** (2026-10-01): a declared mirror repository; the release gate checks the release reached it. | The configuration is backed up and recoverable:<br>• **The clones are the copy** — every developer keeps a full clone of the product with the framework submodule fetched, and the host stores repositories redundantly and restores a deleted one for 90 days; losing the repository or the framework repository is an accepted risk (Appendix A.9).<br>• **Released baselines stay put** — a release tag never moves, so a released state can always be fetched again. | **Statement:** Released baselines unchanged<br>**Evidence:** The release tags + the main branch's history<br>**Gate:** verify_baseline_gate<br>**What it verifies:** Every release tag points to the commit where its release record first appeared on the main branch<br>────────────────<br>**Not checkable:** that every developer keeps an up-to-date clone — left to the team |
| SUP.9 | BP1: Identify and record the problems | #40 Prod feedback → `origin:prod`<br>#54 Problem tracked to closure | Feedback loop | G12 Issue workflow | Equivalent | **SUP.9 pragmatic approach** (2026-10-01): problems are issues labelled *problem*, written from a template; checked at release. | Every problem in the product is recorded:<br>• **One issue per problem** — labelled *problem*, distinct from the *non-conformance* issues of SUP.1, which are about rules not followed.<br>• **Template** — the issue states what happens, where, and how to reproduce it (e.g. *steps, input, expected and actual result*).<br>• **Status** — every problem carries a status: open, under analysis, fixed or closed. | **Statement:** Problems recorded completely<br>**Evidence:** Issues labelled problem<br>**Gate:** check_problem_record_gate<br>**What it verifies:** At release, every problem has the template fields filled in and a status |
|  | BP2: Determine the causes and the impacts of the problems | #54 Problem tracked to closure | Feedback loop | G12 Issue workflow | 🟡 Partial | **SUP.9 pragmatic approach** (2026-10-01): cause, impact and severity are fields of the problem issue. | Every problem is analysed before it is fixed:<br>• **Cause** — why it happened (e.g. *a missing range check in the parser*).<br>• **Impact** — which requirements and components it affects, by their identifiers.<br>• **Severity** — low, medium, high or critical. | **Statement:** Problems analysed<br>**Evidence:** Issues labelled problem<br>**Gate:** check_problem_record_gate<br>**What it verifies:** At release, every problem past the open status states its cause, the requirements and components it affects, and a severity |
|  | BP3: Authorize urgent resolution actions | — | — | G15 Escalation rule | ❌ Gap | **SUP.9 pragmatic approach** (2026-10-01): a critical problem's urgent fix needs a recorded authorization. | Urgent fixes are authorized:<br>• **When** — a problem of severity critical may be fixed outside the normal pace.<br>• **Authorization** — a person the product declares as authorized approves the urgent action on the problem issue before the fix is merged. | **Statement:** Urgent fixes authorized<br>**Evidence:** Critical problem issues + their fixing pull requests<br>**Gate:** check_urgent_fix_gate<br>**What it verifies:** Every merged fix of a critical problem has an approval recorded on the issue by a declared authorized person, before the merge |
|  | BP4: Raise alert notifications | #37 Alerts | Observability | G15 Escalation rule | 🟡 Partial | **SUP.9 pragmatic approach** (2026-10-01): high and critical problems name the affected parties and record that they were notified. | Problems that affect others are announced:<br>• **Affected parties** — a problem of severity high or critical names who else is affected (e.g. *the customer, the teams using this component*).<br>• **Notification** — the issue records that they were notified. | **Statement:** Affected parties notified<br>**Evidence:** Issues labelled problem with severity high or critical<br>**Gate:** check_problem_record_gate<br>**What it verifies:** At release, every such problem names its affected parties and records their notification<br>────────────────<br>**Not checkable:** that the notification reached the right people — left to the organisation |
|  | BP5: Initiate problem resolution | #54 Problem tracked to closure | Feedback loop | G12 Issue workflow | Equivalent | **SUP.9 pragmatic approach** (2026-10-01): a problem is resolved by a pull request with a test that proves the fix, or by a change request. | Every problem is resolved for good:<br>• **Fix with proof** — the fixing pull request includes a test that reproduces the problem and now passes; the test names the problem with a marker (e.g. *@problem[123]*), so the same failure cannot come back unnoticed.<br>• **Or a change** — if fixing it needs a change of requirements or design, the problem links the change request that will carry it (SUP.10). | **Statement:** Fixed with a test, or handed to a change<br>**Evidence:** Problem issues + fixing pull requests + *@problem[...]* markers<br>**Gate:** verify_problem_closure_gate<br>**What it verifies:** Every fixed problem has a merged pull request with a test that names it, or a linked change request |
|  | BP6: Track the problems to closure | #54 Problem tracked to closure | Feedback loop | G12 Issue workflow | Equivalent | **SUP.9 pragmatic approach** (2026-10-01): a problem is closed only with its fix, its test and the reporter's confirmation; checked at release. | Every problem is tracked to closure:<br>• **Closed with evidence** — a problem is closed only when its fix and its test are linked (BP5).<br>• **Confirmed** — the person who reported it, or the customer, confirms on the issue that it is solved.<br>• **Checked at release** — a release cannot go out with a problem closed without that evidence. | **Statement:** Closed with evidence and confirmation<br>**Evidence:** Closed problem issues<br>**Gate:** verify_problem_closure_gate<br>**What it verifies:** At release, every closed problem links its fix and test and has the reporter's confirmation |
|  | BP7: Report the status of problem resolution activities | — | — | G13 Trend report | ❌ Gap | **SUP.9 pragmatic approach** (2026-10-01): problem trends in the release report — no scheduled jobs. | Problem resolution is reported with every release:<br>• **Status** — the release report lists the problems opened, fixed and still open since the previous release.<br>• **Trends** — counted by severity and by component (e.g. *3 problems in the parser, 2 of them high*), so a recurring weak spot becomes visible. | **Statement:** Trends in the release report<br>**Evidence:** Problem issues since the previous release<br>**Gate:** report_problem_trends_gate<br>**What it verifies:** The release report contains the problem section, generated from the tracker<br>────────────────<br>**Not checkable:** whether anyone acts on the trends — left to the organisation |
| SUP.10 | BP1: Identify and record the change requests | #24 Conventional Commits + REQ<br>#55 PR records change analysis | Version control | G12 Issue workflow | Equivalent | **SUP.10 pragmatic approach** (2026-10-01): change requests are issues labelled *change request*, written from a template; checked at release. | Every change request is recorded:<br>• **Scope** — a change request asks for something different from what was agreed: a new or amended wish, diagram or requirement. A defect is not a change request; it is a problem (SUP.9).<br>• **One issue per change** — labelled *change request*, stating what is asked, who asks for it (the initiator) and why.<br>• **Status** — every change request carries a status: requested, analysed, approved, implemented or closed. | **Statement:** Change requests recorded completely<br>**Evidence:** Issues labelled change request<br>**Gate:** check_change_record_gate<br>**What it verifies:** At release, every change request has what, initiator, reason and a status |
|  | BP2: Analyze and assess the change requests | #55 PR records change analysis | Version control | G12 Issue workflow | Equivalent | **SUP.10 pragmatic approach** (2026-10-01): affected items, dependencies and size are fields of the change request. | Every change request is analysed before it is approved:<br>• **Affected items** — the wishes, diagram elements and requirements it changes, by their identifiers.<br>• **Dependencies** — the other change requests it depends on, if any.<br>• **Size** — its relative size on the T-shirt scale S, M, L or XL, as for requirements (SWE.1 BP3). | **Statement:** Change requests analysed<br>**Evidence:** Issues labelled change request<br>**Gate:** check_change_record_gate<br>**What it verifies:** At release, every change request past the requested status lists its affected items and its size, and every dependency names an existing change request |
|  | BP3: Approve the change requests before implementation | #43 Human diagram approval<br>#49 REQs agreed via PR + baseline | Requirements-driven | G12 Issue workflow | 🟡 Partial | **SUP.10 pragmatic approach** (2026-10-01): approval before implementation comes from checkpoints 1 and 2. | No change is built before it is approved:<br>• **Through the normal route** — a change enters as a new or amended wish and follows the same path as everything else: the architect approves the amended diagram (checkpoint 1) and the derived requirements (checkpoint 2). Those two approvals are the approval of the change.<br>• **Before the code** — every pull request that implements a change request links it, and the approvals are recorded before that pull request's first commit. | **Statement:** Approved before implementation<br>**Evidence:** Change requests + the approvals of checkpoints 1 and 2 + the implementing pull requests<br>**Gate:** verify_change_approval_gate<br>**What it verifies:** Every merged pull request that implements a change request links it, and the change's approvals are dated before the pull request's first commit |
|  | BP4: Establish bidirectional traceability | #54 Problem tracked to closure<br>#55 PR records change analysis | Feedback loop, Version control | G12 Issue workflow | Equivalent | **SUP.10 pragmatic approach** (2026-10-01): links between the change request, its affected items, its pull requests and its originating problem. | Every change request is traceable in both directions:<br>• **To what it changes** — it lists the affected wishes, diagram elements and requirements (BP2), and every one of them exists.<br>• **To its implementation** — every pull request that implements it links it.<br>• **To its origin** — if it came from a problem (SUP.9 BP5: a problem whose fix needs a change), the change request and the problem link each other. | **Statement:** Change requests linked in both directions<br>**Evidence:** Change requests + the implementing pull requests + problem issues<br>**Gate:** verify_change_trace_gate<br>**What it verifies:** Every affected item named exists, every implementing pull request links the change request, and problem and change request link each other where one caused the other |
|  | BP5: Confirm the implementation of the change requests | #30 Four-eyes review + checklist<br>#31 Protected merge | Code review, Version control | G14 CI gates + independent review | Equivalent | **SUP.10 pragmatic approach** (2026-10-01): the initiator confirms the implementation before closure. | Every change is confirmed before it is closed:<br>• **Confirmation** — the initiator, or the customer, confirms on the change request that the change was implemented as requested.<br>• **With evidence** — the implementing pull requests are merged and linked. | **Statement:** Confirmed before closure<br>**Evidence:** Closed change requests<br>**Gate:** verify_change_closure_gate<br>**What it verifies:** At release, every closed change request has its merged pull requests linked and the initiator's confirmation |
|  | BP6: Track the change requests to closure | #55 PR records change analysis | Version control | G12 Issue workflow | Equivalent | **SUP.10 pragmatic approach** (2026-10-01): status kept on the issue and reported with every release. | Every change request is tracked to closure:<br>• **Status kept** — its status is kept up to date on the issue, from requested to closed.<br>• **Reported** — the release report lists the change requests implemented in the release and those still open.<br>• **Checked at release** — a release cannot go out with a change request closed before it was built (BP5). | **Statement:** Tracked and reported<br>**Evidence:** Change requests + the release report<br>**Gate:** verify_change_closure_gate<br>**What it verifies:** The release report contains the change-request section, and no change request is closed without a commit on the main branch |

#### Summary

| Verdict | Base practices |
|---|---|
| Equivalent | 33 |
| Ours heavier | 10 |
| Partial | 18 |
| Gap | 5 |

| **Total** | **66** |

#### Review of earlier decisions against the precise definitions

On 2026-09-30 the greenfield practices were first written as one-line
definitions, and 13 decisions were taken against them. Once they were defined
precisely (rule, evidence, gate), each decision was re-checked. Rows affected
carry **⟲ Review Rn** in the Decision column; the decision itself is not changed
until it is re-taken.

| # | Decisions affected | What the precise definition revealed | To decide |
|---|---|---|---|
| R1 ✅ | SWE.1 BP1 (merge into schema) · SWE.1 BP2 (keep #45) | G1 includes a `PARENT` field, which is what #45's `REFINES` graph checks. BP2 kept #45 as a separate practice. **Resolved 2026-10-01:** #45 folded into the schema; the field keeps the name `REFINES`. | Resolved |
| R2 ✅ | SWE.1 BP2 (keep #46) · SWE.1 BP5 (keep #10) | G10 merges the traceability matrix (#10) and the requirements overview (#46) into one generated report. Both were kept as separate practices. | **Resolved 2026-10-01:** #10 + #46 merged into one generated report (G10). |
| R3 ✅ | SWE.2 BP3 (keep #50) | SWE.2 BP1 put the architecture into one model (G4), and G4 contains the resource budgets. #50 (budgets + dynamic behaviour) was kept as a separate practice — as #48 was before it was folded into the requirement schema. | **Resolved 2026-10-01:** #50 folded into the architecture document. |
| R4 ✅ | SWE.3 BP1 (adopt G5) | G5 is organised **per component**. Today's design documents are **per feature** (the feature track writes `docs/design/<feature>.md`). Adopting G5 changes what the feature track produces. | **Resolved 2026-10-01:** per component; a feature amends the documents of the components it touches. |
| R5 ✅ | SWE.3 BP2 (#13 superseded) | #13 linked **every flow step to a requirement**. G5's unit interactions carry no requirement link, and G2 links requirements only to architecture elements. Superseding #13 loses the requirement traceability of the dynamic behaviour. | **Resolved 2026-10-01:** no extra field — each message produces an acceptance criterion (SWE.1 BP1), which keeps the link. |
| — ✅ | SWE.3 BP1 (open #14) | Unchanged: whether #14 is superseded by G5 or stays at module level inside the architecture model. | **Resolved 2026-10-01:** #14 superseded — component interfaces in the architecture, unit interfaces in the detailed design. |

**Still valid after the review:** SWE.1 BP3 (`FEASIBILITY`), SWE.1 BP4 (fold
#48), SWE.1 BP6 (keep #49), SWE.2 BP1 (architecture model), SWE.2 BP2
(`MODES`, `CONCURRENCY`), SWE.2 BP4 (keep #17 and #42), SWE.2 BP5 (keep #1, #2,
#43). SWE.1 BP1 and BP2 stay valid in substance; only their overlap (R1, R2)
needs settling.

#### Reading the comparison

- **Size.** Greenfield covers all 66 base practices with **16** practices. Ours
  uses **47** practices on them (plus 9 justified only by principles) and still
  leaves 23 base practices partial or uncovered.
- **"Ours heavier" is mostly granularity, not extra work.** In most of the 10
  rows we split what greenfield treats as one artifact into several practices:
  the requirement schema (#5, #6, #9, #56 ≈ G1), the architecture model (#11,
  #12, #14 ≈ G4), the recorded test results (#18, #26, #27, #28 ≈ G9). These
  are merge candidates.
- **Real ceremony beyond ASPICE.** A few practices demand more than ASPICE asks:
  diagram approval tokens (#43), one open architecture PR at a time (#3),
  test-first as a process rule (#7), a dedicated `NFR-OBS` type (#56, where an
  ordinary NFR would satisfy ASPICE). Each needs a decision. The diagram-first
  chain (#42, #43) is not ASPICE-driven but is the framework's essence — keep it
  deliberately, not by default.
- **Where greenfield is richer.** Our weight sits on the left leg of the V
  (requirements, diagrams, architecture). Greenfield puts it on what we lack:
  recorded results linked to tests (G9), validation in the verification plan
  (G8), an issue workflow for problems and change requests (G12), trends
  (G13), escalation (G15) and a configuration plan (G16).


### B.2 Greenfield practices


**Question.** If the framework were designed from scratch against the same 66
base practices, what would it need? Comparing that minimal *greenfield* set
with our practices shows where ours is heavier than ASPICE requires, and where
greenfield needs something we lack.

**The greenfield set** — 16 practices, designed by Claude on 2026-09-30
against the ASPICE 4.1 text only, ignoring § 3.1. Each is defined as a practice
(rule + evidence + gate, § 1 "What a practice is"). The **Relationship** line
says how it compares with our practices; it is an analysis, not a decision.

##### G1 Requirement schema

*Serves:* SWE.1 BP1–BP4

| | |
|---|---|
| **Rule** | Every requirement is one block in a requirement file following the contract `requirement.v1`, with: `UID` (typed, unique), `STATEMENT` (one sentence), `ACCEPTANCE_CRITERIA` (at least one Given/When/Then), `PRIORITY` (from a fixed value set), `FEASIBILITY` (note), `ENVIRONMENT` (impact, or "none"), optional `REFINES` (parent requirements); NFR types add `METRIC`, `THRESHOLD`, `MEASUREMENT_METHOD` (`INSTRUMENT`, `WINDOW`, `SAMPLE`). |
| **Evidence** | The requirement files; the contract file. |
| **Gate** | `check_requirements_contract_gate`: reads every block; fails on a missing required field, a malformed value (UID pattern, threshold pattern, priority outside the set), a duplicate UID, a `REFINES` parent that does not exist, a self-reference, a cycle; fails closed on an unreadable corpus. |
| **Relationship to ours** | Replaces #5, #6, #9, #48 and #45 (`REFINES` graph, folded in by R1). Does not include #8 (glossary). |

##### G2 Trace links

*Serves:* SWE.1 BP5, SWE.2 BP4

| | |
|---|---|
| **Rule** | Every requirement names the architecture element(s) it derives from (`DERIVED_FROM: <element-id>`); every architecture element lists the requirements that cover it. |
| **Evidence** | Fields in the requirement files and in the architecture model. |
| **Gate** | `verify_trace_links_gate`: both directions — every requirement points to an existing element; every element is covered by at least one requirement; the two sides agree (element A lists R exactly when R names A). |
| **Relationship to ours** | Equals #42 (requirement → diagram element) plus the requirement side of #17 (design covers every requirement). #17 also demands acceptance-criterion coverage and sign-off, which G2 does not. |

##### G3 Reviewed merge + tag

*Serves:* SWE.1 BP3, BP6 · SWE.2 BP5 · SWE.3 BP5 · SUP.8 BP3–BP5

| | |
|---|---|
| **Rule** | `main` is protected; every change reaches it through a pull request approved by someone other than its author; every release is an annotated tag on `main`. |
| **Evidence** | Host branch-protection settings; pull-request approval records; tags. |
| **Gate** | `verify_delivery_reviewed_gate`: protection is active with required review and CI (host API); every commit merged in the range comes from a pull request approved by a non-author; every release has a tag. |
| **Relationship to ours** | Covers #31 and #49; covers #30 minus its checklist; weaker than #53 (a tag only, not a tag that pins framework and plugins). #1, #2, #43 add rules on top of it. |

##### G4 Architecture model

*Serves:* SWE.2 BP1–BP3

| | |
|---|---|
| **Rule** | One architecture document per concern following `architecture.v1`: components (id, responsibility); interfaces, external and between components; relationships; dynamic behaviour (sequence or state diagrams, `MODES`, `CONCURRENCY`); a resource budget per component (value + unit); design decisions with rationale (ADR references). |
| **Evidence** | The architecture documents, their diagram sources, the ADR files. |
| **Gate** | `check_design_contract_gate` (architecture scope): every required section present and non-empty, or "not applicable" with a reason; every component appears in a diagram; every ADR reference resolves; every budget has a number and a unit. |
| **Relationship to ours** | Replaces #11, #12, #14 and #50. Uses #21 for rationale. |

##### G5 Detailed design

*Serves:* SWE.3 BP1–BP2

| | |
|---|---|
| **Rule** | One detailed-design document **per component** following `design.v1`: its units (id, responsibility); each unit interface with every input and output's type, valid value range and physical or measurement unit; the interactions between units (a sequence diagram per relevant interaction). |
| **Evidence** | The detailed-design documents. |
| **Gate** | `check_detailed_design_contract_gate`: every architecture component has a detailed design; every unit belongs to a declared component; every numeric input and output has type, range and unit (non-numeric: "not applicable" with a reason); interaction diagrams name only declared units. |
| **Relationship to ours** | Replaces #13. At unit level, where #14 is at module level. **Organised per component — today's design documents are per feature.** |

##### G6 Code ↔ design links

*Serves:* SWE.3 BP3–BP4

| | |
|---|---|
| **Rule** | Every source file declares the design unit it implements with a marker, e.g. `@unit[<unit-id>]`, alongside the requirement marker `@sdoc[<UID>]`. |
| **Evidence** | The markers in the source files. |
| **Gate** | `verify_code_to_design_link_gate`: both directions — every unit in the detailed design has at least one source file carrying its marker; every non-test source file carries a marker naming an existing unit; orphan markers fail. **No directory layout is required.** |
| **Relationship to ours** | Coexists with #20 (requirement markers). Extends #51 (modules and ports) down to units. **Does not include #19**: module-as-directory is a separate layout rule. |

##### G7 Coding principles as tools

*Serves:* SWE.3 BP3 (and static verification in SWE.4)

| | |
|---|---|
| **Rule** | The product declares in `stack` its lint, format and static-analysis commands, with pinned tool versions; each must pass with zero errors. |
| **Evidence** | The `stack` entries in `quality_framework_config.yaml`; the pinned versions; the CI log. |
| **Gate** | `check_stack_commands_gate`: runs each declared command and requires exit 0; fails on a missing declaration or an unpinned version. |
| **Relationship to ours** | Equals #25, plus static analysis. |

##### G8 Verification plan

*Serves:* SWE.4 BP1–BP2 · SWE.5 BP1–BP3 · SWE.6 BP1–BP2 · VAL.1 BP1–BP2

| | |
|---|---|
| **Rule** | One verification plan following `verification-plan.v1`, with a section per level — unit, integration, software, validation — each stating techniques, pass/fail criteria, entry/exit criteria, infrastructure and regression-selection criteria; the integration section adds the integration sequence and its preconditions. |
| **Evidence** | The plan file. |
| **Gate** | `check_verification_plan_gate`: all four sections present and filled; each level maps to a declared test level; the integration sequence names existing components. |
| **Relationship to ours** | Equals #52 extended to validation. |

##### G9 Recorded results

*Serves:* SWE.4 BP3–BP4 · SWE.5 BP4–BP6 · SWE.6 BP3–BP4

| | |
|---|---|
| **Rule** | Every test carries `@sdoc[<UID>]` and sits at a declared test level; every CI run stores machine-readable results (e.g. JUnit XML) for every test, retained per release; each result is linked to the test that produced it. |
| **Evidence** | The result files per run; the markers. |
| **Gate** | `verify_tests_to_requirements_link_gate`: runs the level commands from `stack`; every requirement has at least one **passing** test at its paired level; the run's result file exists and lists every marked test with pass/fail. |
| **Relationship to ours** | Covers #18, #27, #44, the evidence part of #26 and part of #28. Adds results ↔ tests traceability (the 🟡 of SWE.4–6 BP4). |

##### G10 Generated report

*Serves:* SWE.1 BP5 · SWE.4 BP5 · SWE.5 BP7 · SWE.6 BP5 · VAL.1 BP5 · SUP.8 BP6

| | |
|---|---|
| **Rule** | Every CI run generates one report from the requirements, the trace links and the results: per requirement and level, coverage and latest pass/fail; published as the run summary and as an artifact. |
| **Evidence** | The report artifact of the run. |
| **Gate** | `check_verification_report_gate`: the report exists for the run and was generated from the current corpus (it is derived, so its content needs no further check). |
| **Relationship to ours** | Merges #10 (matrix) and #46 (overview); adds pass/fail per level. |

##### G11 Validation run

*Serves:* VAL.1 BP1, BP3, BP4

| | |
|---|---|
| **Rule** | Before a release, the acceptance tests run against a deployed staging system, and the Product Owner's decision (accept or reject, with reason) is recorded in a file per release. |
| **Evidence** | The acceptance results against staging; the decision file per release. |
| **Gate** | `verify_release_evidence_gate`: for the release tag, a staging deployment record exists, the acceptance results exist and pass, and the recorded decision is "accept". |
| **Relationship to ours** | Merges #32, #33, #36. #35 (NFR thresholds) sits with G9 at acceptance level. |

##### G12 Issue workflow

*Serves:* SUP.1 BP6 · SUP.9 BP1, BP2, BP5, BP6 · SUP.10 BP1–BP4, BP6

| | |
|---|---|
| **Rule** | Problem and change-request templates with required fields (id, status, category, cause for problems, impacted requirements and work products, initiator, reason); a status model; a change request is "approved" before the pull request implementing it is merged; every pull request links its issue; a closed problem links its fixing pull request and the test that proves the fix. |
| **Evidence** | Issues and their fields in the tracker; pull-request links. |
| **Gate** | `verify_issue_workflow_gate` (tracker API): every merged pull request in the range links an issue; its change request was approved before the pull request's first commit; closed problems link a fix and a test; required fields are present. |
| **Relationship to ours** | Merges #40, #54, #55. Adds approval before implementation (SUP.10 BP3) and categorization (SUP.9 BP2). |

##### G13 Trend report

*Serves:* SUP.1 BP5 · SUP.9 BP7

| | |
|---|---|
| **Rule** | A scheduled job produces a report per period: gate failures per gate, open and closed problems and change requests by category and age. |
| **Evidence** | One report file per period. |
| **Gate** | `report_trends_gate`: the latest report is not older than the declared period. |
| **Relationship to ours** | New — nothing in ours. |

##### G14 CI gates + independent review

*Serves:* SUP.1 BP1–BP4, BP6 · SUP.10 BP5

| | |
|---|---|
| **Rule** | The quality criteria are published and versioned (the practice table and the contracts); CI runs every gate on every pull request; a failing gate blocks the merge; a reviewer who is not the author completes a review checklist. |
| **Evidence** | The practice table and contracts; the CI configuration; pull-request records. |
| **Gate** | `verify_delivery_reviewed_gate` plus a framework self-test: every gate named in the practice table is a required check; the review checklist is completed. |
| **Relationship to ours** | Covers #30, #31 and the rule "every practice has its gate" itself. Closes SUP.1 BP2 (criteria published). |

##### G15 Escalation rule

*Serves:* SUP.1 BP7 · SUP.9 BP3, BP4

| | |
|---|---|
| **Rule** | Declared thresholds (age, severity) after which an open non-conformance or problem is escalated: it gets an `escalated` label and a named owner is notified; an urgent fix outside the normal flow needs a recorded authorization. |
| **Evidence** | Labels and comments in the tracker. |
| **Gate** | `verify_issue_workflow_gate`: every open item past its threshold carries `escalated`; every urgent fix has an authorization record. |
| **Relationship to ours** | New — nothing in ours. |

##### G16 Configuration plan

*Serves:* SUP.8 BP1, BP2, BP6–BP8

| | |
|---|---|
| **Rule** | One configuration plan listing the configuration items (by path pattern), their status model, what a baseline contains, and the backup/recovery mechanism with how it is verified. |
| **Evidence** | The plan; the release tags; the backup-verification record. |
| **Gate** | `check_config_plan_gate`: the plan exists and is complete; every release tag contains every declared item (including the framework SHA and the plugin lockfile); the last backup verification is within the declared period. |
| **Relationship to ours** | Extends #53 (release baseline); otherwise new. |

**Verdict** is computed per base practice: *Gap* / *Partial* follow the
coverage of § 4.1; *Ours heavier* means our practices outnumber the greenfield
ones by two or more; otherwise *Equivalent*.


Legend: ⚠️ ours heavier · 🟡 partial · ❌ gap. Practice and greenfield names are short labels; the full text is in § 3.1 and in the greenfield list above. The **Decision** column is filled row by row.


### B.3 Final check — do the practices cover every principle?

Every principle has at least one practice. The table also shows which of its
practices are justified by ASPICE and which exist **only because of the
principle** — they stay, because the Philosophy is the source of truth, but they
are the framework's own additions to ASPICE.

| Principle | Practices that serve an ASPICE base practice | Practices justified only by the principle |
|---|---|---|
| Architecture governance | #1, #2, #3 | #4 |
| Requirements-driven | #5, #6, #8, #9, #42, #43, #45, #46, #48, #49, #56 | — |
| Testability | #7, #18, #26, #27, #28, #52 | #15, #23 |
| Inspectability | #10, #20, #44 | — |
| Documentation | #11, #21 | — |
| Modularity | #12, #13, #14, #19, #50, #51 | — |
| Security | — | #16, #29 |
| Code review | #17, #30 | — |
| Logging | #22 | — |
| Version control | #24, #31, #53, #55 | — |
| Static analysis | #25 | — |
| Acceptance | #32, #33, #36 | — |
| Performance | #34, #35 | — |
| Observability | #37 | #38, #39 |
| Feedback loop | #40, #54 | #41 |
| Framework improvement | — | #47 |

Practices serving no base practice in scope: #4, #15, #16, #23, #29, #38, #39, #41, #47.
Security (#16, #29) belongs to the separate ASPICE cybersecurity model; framework
improvement (#47) to PIM.3; both are outside the chosen scope.


### B.4 Original practice inventory

The 56 practices identified from the Philosophy before ASPICE became the backbone,
with their source quotes. Superseded by § 4; kept so every row of B.1 can be
traced back to its source.


Legend for **Today on `main`**: ✅ a script checks it · 🟡 a script checks part
of it · ❌ no script checks it (prose or unread config only).

Plugins marked *(new)* and gates marked *(new)* do not exist yet. `qf-*` plugins
are the framework's default plugins; each can be swapped per product.

The **Source** column is authoritative. It quotes the Philosophy exactly —
`DOCUMENTATION_Quality-framework_Gentle.ai.md` on `main` (9f0eb96), by section
and activity number — or states the decision that added the row. The
**Practice** column is Claude's condensation of that source: where the two
differ, the quote wins and the practice is reworded to match it.

Row numbers are stable IDs, not an ordering: a practice keeps its number when
rows are added, so rows 42–47 appear inside the stage they belong to.

#### Phase-agnostic — the framework itself

| # | Principle | Practice | Authored → verified | Artifact · contract | Writes (plugin) | Checks (gate) | Today on `main` | Source |
|---|---|---|---|---|---|---|---|---|
| 47 | Framework improvement *(proposed)* | Framework defects found while building are logged in `FRAMEWORK_FEEDBACK.md`, never silently worked around; every framework version bump is accounted for | all stages | `FRAMEWORK_FEEDBACK.md` | framework-feedback (fixed skill) | `check_framework_feedback_gate` | 🟡 `check-framework-feedback.sh` checks entry structure and version-bump accounting; "never worked around" is not checkable | **Added by decision** — 2026-09-30, Alex: the check existed on `main` with no practice behind it (§ 3.3). No Philosophy text yet; to be written during migration |

#### Guard — two-track model (Philosophy § 0)

| # | Principle | Practice | Authored → verified | Artifact · contract | Writes (plugin) | Checks (gate) | Today on `main` | Source |
|---|---|---|---|---|---|---|---|---|
| 1 | Architecture governance *(proposed)* | Architecture and feature changes never share a PR; a feature branch may not touch architecture artifacts | G | changeset | — | `check_track_rule_gate` | 🟡 CI asserts an `arch/*` branch carries no `src/`/`tests/`; the reverse (feature touching `docs/architecture/`) is prose only (`architecture-protection` skill) | Philosophy § 0: "Every change in the repository belongs to exactly one of two tracks, and the two never share a PR" · Philosophy § 0 Enforcement: "Hard-gates the workflow if the changeset touches `docs/architecture/**`, any `REQ-ARCH-*` REQ, or introduces a new module / port not declared in the current architecture." |
| 2 | Architecture governance *(proposed)* | Architecture changes need CODEOWNERS approval | G | host protection settings | — | `verify_history_kept_gate` | 🟡 `check-branch-protection.sh` verifies protection exists, not CODEOWNERS | Philosophy § 0 Enforcement: "**CODEOWNERS on `docs/architecture/`** — GitHub-native gate; only architecture owners can approve architecture PRs." |
| 3 | Architecture governance *(proposed)* | Only one open architecture PR at a time | G | open PRs on the host | — | `check_architecture_concurrency_gate` *(new)* | ❌ workflow prose only | Philosophy § 0 Enforcement: "**Concurrency rule on `/sdd-architecture`** — only one open architecture PR at a time; the workflow hard-gates on detection of a concurrent PR labeled `architecture`." |
| 55 | Version control discipline | Every change request records its analysis: the pull request lists the affected requirements and their impact, and is approved before merge *(ASPICE SUP.10)* | G | pull request body · `change-record.v1` *(new)* | PR template | `check_change_record_gate` *(new)* | ❌ Conventional Commits carry a REQ UID; nothing checks the PR records affected requirements or impact | **Proposed by Claude, pending review** — 2026-09-30, to close an ASPICE SUP.10 level-1 gap (base practices quoted from memory). Wording is Claude's, not Alex's |
| 4 | Architecture governance *(proposed)* | Architecture-only verification runs a reduced, labelled gate set chosen by the branch | 6 | gate report | — | `check_track_rule_gate` | ✅ wrapper + `check-traceability.sh --architecture-only` | Philosophy § 0 Enforcement: "during `/sdd-architecture` the verification suite runs only the suites named in `build-pipeline.yaml § architecture_suites`" · Philosophy § 0: "CI selects the mode from the `arch/<slug>` branch prefix, not from anything the PR author sets." |

#### Stage 1 — Requirements (Philosophy § 3.1)

| # | Principle | Practice | Authored → verified | Artifact · contract | Writes (plugin) | Checks (gate) | Today on `main` | Source |
|---|---|---|---|---|---|---|---|---|
| 5 | Requirements-driven development | Every requirement has a unique typed UID `REQ-<TYPE>-NNN` | 1 → 7 | `REQ-*.md` · `requirement.v1` | qf-requirements | `check_requirements_contract_gate` | ✅ `check-uid-uniqueness.sh` | Philosophy § 3.1.A #1: "UID follows naming convention (`REQ-<TYPE>-NNN`) and is unique across all `.sdoc` files." |
| 6 | Requirements-driven development | Every requirement has a statement and testable acceptance criteria | 1 → 7 | `REQ-*.md` · `requirement.v1` | qf-requirements | `check_requirements_contract_gate` | ❌ skill prose only | Philosophy § 3.1.A #2: "All mandatory fields populated; statement is unambiguous; acceptance criteria are testable (measurable)." |
| 7 | Testability · tests first (TDD) | A failing acceptance test with an `@sdoc` marker exists before code | 1 → 7 | tests · `markers.v1` | qf-tdd | `verify_tests_to_requirements_link_gate` | 🟡 marker existence at the paired level; "failing first" is not checked | Philosophy § 3.1.A #3: "Test file exists at expected path and references the correct `@sdoc[UID]`; every `@sdoc` marker resolves to an existing REQ UID with no orphan markers; tests fail on assertion (not syntax/runtime); assertions describe expected behavior from acceptance criteria." |
| 8 | Requirements-driven development | Every domain term used in a requirement is defined exactly once in the glossary | 1 | `glossary.md` | qf-requirements | `check_glossary_gate` | 🟡 duplicates and unused entries only; undefined terms are not detected | Philosophy § 3.1.B #1: "Every distinct domain term that appears in a REQ statement is defined exactly once in the glossary; no synonyms or aliases for the same concept." |
| 9 | Requirements-driven development | Every NFR declares METRIC, THRESHOLD, MEASUREMENT_METHOD | 1 → 7 | `REQ-NFR-*` · `requirement.v1` | qf-requirements | `check_requirements_contract_gate` | ✅ `check-nfr-fields.sh` | Philosophy § 3.1.B #2: "Every REQ with type `NFR-*` declares a metric (e.g., "p95 response time"), a threshold (e.g., "≤ 500ms"), and a measurement method" |
| 10 | Inspectability | Traceability matrix REQ ↔ test ↔ code, no orphans, published per release | 1 → 5 | report · `markers.v1` | — | `verify_tests_to_code_link_gate` + report | 🟡 gate ✅; the report is uploaded by CI but not retained per release | Philosophy § 3.1.C #1: "Every REQ UID appears in the matrix with at least one linked test; every REQ UID traces to both test and implementation; no orphan REQs, tests, or code items; no gaps reported." · Philosophy § 3.1.C #1 Control: "Publish matrix to GitHub Pages after each merge and archive per release" |
| 42 | Requirements-driven development | Requirements are derived from the approved diagram: every diagram element has a requirement (`DERIVED_FROM` names it), and every `REQ-ARCH` names an element that exists | 1 → 7 | `REQ-*.md` + diagram · `requirement.v1`, `diagram.v1` | qf-requirements | `verify_requirements_to_diagram_link_gate` *(new)* | ❌ `mermaid-intake` skill prose; the overview report infers `DERIVED_FROM` but gates nothing | **Added by decision** — 2026-09-30, Alex: the check existed on `main` with no practice behind it (§ 3.3). No Philosophy text yet; to be written during migration |
| 43 | Requirements-driven development | Diagrams are approved by a human before requirements are derived from them | 1 | approval record on disk *(new)* — e.g. a commit trailer or approval file, because an approval typed in chat cannot be checked | human + diagram plugin | `verify_diagram_approval_gate` *(new)* | ❌ `APPROVE FLOWCHART` / `APPROVE SEQUENCE` tokens exist only in chat | **Added by decision** — 2026-09-30, Alex: the check existed on `main` with no practice behind it (§ 3.3). No Philosophy text yet; to be written during migration |
| 44 | Inspectability | Every requirement is tested at least at the V level paired with its type (e.g. `ARCH` → system, `NFR-PERF` → acceptance) | 1 → 5/6/7 | tests · `quality_framework_config.yaml` paired levels | qf-tdd | `verify_tests_to_requirements_link_gate` | ✅ `check-traceability.sh` paired-level coverage | **Added by decision** — 2026-09-30, Alex: the check existed on `main` with no practice behind it (§ 3.3). No Philosophy text yet; to be written during migration |
| 45 | Requirements-driven development | The `REFINES` decomposition graph is valid: every parent exists, nothing refines itself, no cycles | 1 | `REQ-*.md` · `requirement.v1` | qf-requirements | `check_requirements_contract_gate` | ✅ `check-relations.sh` | **Added by decision** — 2026-09-30, Alex: the check existed on `main` with no practice behind it (§ 3.3). No Philosophy text yet; to be written during migration |
| 46 | Requirements-driven development | A generated requirements overview exists and matches the corpus | 1 | `requirements-overview.md` | qf-requirements | `check_requirements_overview_gate` | ✅ `check-traceability.sh --report --overview --check` | **Added by decision** — 2026-09-30, Alex: the check existed on `main` with no practice behind it (§ 3.3). No Philosophy text yet; to be written during migration |
| 48 | Requirements-driven development | Every requirement states its impact on the operating environment — the hardware, OS, network or neighbouring systems it touches, or "none" *(ASPICE SWE.1)* | 1 → 7 | `REQ-*.md` field `ENVIRONMENT:` · `requirement.v1` | qf-requirements | `check_requirements_contract_gate` | ❌ | **Proposed by Claude, pending review** — 2026-09-30, to close an ASPICE SWE.1 level-1 gap (base practices quoted from memory). Wording is Claude's, not Alex's |
| 49 | Requirements-driven development | Requirements are agreed and communicated: they reach `main` only through a reviewed pull request, and each release tags them as a baseline *(ASPICE SWE.1)* | 1 | pull request + release tag | — | `verify_delivery_reviewed_gate` + `verify_release_baseline_gate` | 🟡 branch protection can require a review; no check ties the review to requirement files | **Proposed by Claude, pending review** — 2026-09-30, to close an ASPICE SWE.1 level-1 gap (base practices quoted from memory). Wording is Claude's, not Alex's |
| 56 | Requirements-driven development | Every feature that emits runtime behaviour has an `NFR-OBS` requirement stating which log events it emits and which alerts or health checks watch it; its `MEASUREMENT_METHOD` points at the logging test or the alert file *(serves the Logging and Observability principles; ASPICE SWE.1)* | 1 → 5 / O | `REQ-NFR-OBS-*` · `requirement.v1` | qf-requirements | `check_requirements_contract_gate` + `verify_log_events_gate` + `check_observability_gate` | ❌ `NFR-OBS` is not a declared type; nothing requires logging or observability to be specified as a requirement | **Added by decision** — 2026-09-30, Alex: approved Claude's proposal to make logging and observability traceable requirements. Wording is Claude's |

#### Stages 2–3 — System architecture and module design (Philosophy § 2.2, § 3.2)

| # | Principle | Practice | Authored → verified | Artifact · contract | Writes (plugin) | Checks (gate) | Today on `main` | Source |
|---|---|---|---|---|---|---|---|---|
| 11 | Documentation and code comments | Diagram-first: every design carries diagrams; diagrams are the source of truth; every module and port in prose appears in a diagram | 2/3 → 6/5 | diagram · `diagram.v1` | Archify | `diagram-contract` + `check_design_contract_gate` | 🟡 `check-design-review.sh` checks the section and prose ⊆ diagram names (Mermaid only) | Philosophy § 2.2: "every architecture and feature design file MUST include Mermaid diagrams in a dedicated `DIAGRAMS` section" · Philosophy § 2.2: "**Diagrams are the source of truth** — when prose and a diagram disagree, reviewers trust the diagram." |
| 12 | Modularity | Module boundaries and separation of concerns are defined | 2 → 6 | architecture doc · `design.v1` *(new)* | qf-design *(new)* | `check_design_contract_gate` | 🟡 `MODULES` section existence only | Philosophy § 3.2.A #1: "Diagram shows separation of concerns for each module; each module's function is clearly defined and not overlapping with others." |
| 13 | Modularity | Processing flow: every step has module, input, output and a REQ link | 3 → 5 | design doc · `design.v1` | qf-design | `check_design_contract_gate` | 🟡 `DATA_FLOW` section existence only | Philosophy § 3.2.A #2: "Every flow step has module, input, output populated and links to at least one REQ UID; flow is complete end-to-end." |
| 14 | Modularity | Every module declares its public interfaces and data contracts | 3 → 5 | interface file per module | qf-design | `check_interfaces_gate` *(new)* | ❌ | Philosophy § 3.2.A #3: "All public module contracts exported from `types.ts`; no `any` types; interfaces match the flow table contracts." |
| 15 | Testability · reusable test suite | Testability: modules depend only on ports; one composition root; unit tests mock external dependencies | 3 → 5 | design doc + code | qf-design / qf-tdd | `check_testability_gate` *(new)* | ❌ skill prose only | Philosophy § 3.2.B #1: "Each module exposes a clear interface through `types.ts`; unit tests mock all external dependencies; no direct external imports in core logic." |
| 16 | Security · reusable test templates | Reusable security test templates; one security test per feature that imports them | 3 → 5 | templates + `*.security.test.*` | qf-tdd | `verify_security_tests_gate` *(new)* | 🟡 `SECURITY_TEST_PLAN` section existence; the templates themselves do not exist | Philosophy § 3.2.B #2: "Templates cover standard attack vectors and OWASP-relevant categories (authn, authz, injection, input validation); every `.security.test.ts` imports at least one template." · Philosophy § 3.2.B #2 Control: "require one per feature" |
| 17 | Code review (four-eyes) | Every REQ and acceptance criterion is addressed by a design decision; human sign-off before implementation | 3 → 5 | design doc | qf-design | `verify_design_coverage_gate` *(new)* + PR review | 🟡 UIDs in `REQS_COVERED` must exist; AC coverage and sign-off are not checked | Philosophy § 3.2.C #1: "Every in-scope REQ and AC is referenced by at least one design decision in the doc" · Philosophy § 3.2.C #1 Control: "Design doc requires explicit sign-off from dev lead, reviewer, and PO before Phase 3 starts" |
| 50 | Modularity | The architecture declares a resource budget per module (e.g. time, memory, throughput) and its dynamic behaviour as sequence or state diagrams *(ASPICE SWE.2)* | 2 → 6 | architecture doc section `RESOURCES` + diagrams · `design.v1` | qf-design | `check_design_contract_gate` | ❌ | **Proposed by Claude, pending review** — 2026-09-30, to close an ASPICE SWE.2 level-1 gap (base practices quoted from memory). Wording is Claude's, not Alex's |

#### Stage 4 — Implementation, the TDD vertex (Philosophy § 3.3)

| # | Principle | Practice | Authored → verified | Artifact · contract | Writes (plugin) | Checks (gate) | Today on `main` | Source |
|---|---|---|---|---|---|---|---|---|
| 18 | Testability · tests first (TDD) | Production code makes the stage-1 tests pass | 4 → 5 | tests + code | qf-tdd | `verify_tests_to_requirements_link_gate` (runs the tests) | ❌ the product's tests are never run by the framework | Philosophy § 3.3.A #1: "Files located in expected directory; naming follows convention; all Phase 1 tests now pass." |
| 19 | Modularity | Module-as-directory: every module maps to `src/<module>/` with co-located tests | 4 | source tree | qf-tdd | `check_module_structure_gate` | ✅ `check-module-structure.sh` | Philosophy § 3.3.A #1 Control: "Enforce module structure via path-based lint rules." — the `src/<module>/tests/` layout itself comes from `AGENTS.md § Standing rules`, not from the Philosophy |
| 20 | Inspectability | Every REQ-implementing file carries an `@sdoc` marker; no orphan or missing markers | 4 → 5 | code · `markers.v1` | qf-tdd | `verify_tests_to_code_link_gate` | ✅ `check-traceability.sh --phase verify` | Philosophy § 3.3.B #1: "Every REQ-implementing file has a matching `@sdoc[UID]`; no orphan markers and no missing markers." |
| 21 | Documentation and code comments | Why-comments for routine rationale; an ADR for every non-obvious decision; every `@adr` resolves | 4 | `docs/adr/` + code | qf-tdd | `verify_decision_records_gate` *(new)* | 🟡 `@adr` resolved in design docs only, not in code | Philosophy § 3.3.B #2: "Routine rationale captured as `// why:` comments in code; non-obvious design decisions captured in an ADR following template (context / decision / consequences); every `@adr` marker resolves to an existing ADR file." |
| 22 | Logging | Structured logging: start/end/error events with required fields; an integration test asserts them | 4 → 5 | code + integration test | qf-tdd | `verify_log_events_gate` | ✅ `check-traceability.sh --check-logging` (token-level) | Philosophy § 3.3.B #3: "Key log events (start / end / error) are emitted by the feature; at least one integration test asserts on these log events per feature." |
| 23 | Testability · across environments and configurations | Environment/config awareness: every variable in `.env.example`; fail-fast validation tested | 4 → 5 | `.env.example` + config test | qf-tdd | `check_env_config_gate` *(new)* | ❌ skill prose only | Philosophy § 3.3.B #4: "`.env.example` lists every required env var; config tests assert fail-fast on missing/invalid vars." |
| 24 | Version control discipline | Conventional Commits carrying a REQ UID; one feature branch per REQ | 4 | commits, branch names | — | `check_commit_conventions_gate` (git hooks + CI) | ✅ `check-commit-message.sh`, `check-commit-range.sh`, `check-branch-name.sh` | Philosophy § 3.3.C #1: "All commits follow Conventional Commits; each commit references issue/REQ UID; no WIP commits on `main`." · Philosophy § 3.3: "Each feature branch maps to a requirement UID for traceability" |
| 25 | Static analysis | Linter and formatter pass with zero errors, configured once | 4 | `stack.lint` in `quality_framework_config.yaml` | — | `check_lint_gate` *(new)* | ❌ declared in `build-pipeline.yaml`, never executed | Philosophy § 3.3.C #2: "Config files present at repo root with rules matching team standard and versions pinned in lockfile; CI log shows zero lint errors and zero format diffs on the PR commit." |
| 26 | Testability · reusable test suite | Test evidence (JUnit + coverage) produced every run and retained per release; coverage ≥ threshold | 4 → 5 | reports | — | `verify_test_evidence_gate` *(new)* | ❌ | Philosophy § 3.3.C #3: "Coverage meets or exceeds the defined threshold (e.g., 80%); JUnit + coverage reports are generated for every CI run and retained per release for traceability." |
| 51 | Modularity | Design and code are consistent: every module and port declared in the design exists in the code, and the code declares none the design lacks *(ASPICE SWE.3)* | 4 → 5 | design doc + code | qf-tdd | `verify_code_to_design_link_gate` *(new)* | 🟡 `check-module-structure.sh` covers modules ↔ directories; ports are not checked | **Proposed by Claude, pending review** — 2026-09-30, to close an ASPICE SWE.3 level-1 gap (base practices quoted from memory). Wording is Claude's, not Alex's |

#### Stage 5–6 — Integration and system testing (Philosophy § 3.4)

| # | Principle | Practice | Authored → verified | Artifact · contract | Writes (plugin) | Checks (gate) | Today on `main` | Source |
|---|---|---|---|---|---|---|---|---|
| 27 | Testability · reusable test suite | Unit and security tests pass; minimum number of security tests per feature | 5 | tests | qf-tdd | `verify_tests_to_requirements_link_gate` + `verify_security_tests_gate` | ❌ | Philosophy § 3.4.A #1: "100% pass rate; coverage ≥ defined threshold (e.g., 80%); no skipped tests; all security template assertions pass per feature; minimum number of security tests met." |
| 28 | Testability · reusable test suite | Every module-to-module interaction is covered by an integration test | 5 | integration tests | qf-tdd | `verify_tests_to_requirements_link_gate` (paired level) | 🟡 a test at the paired level must exist; interaction coverage is not checked | Philosophy § 3.4.A #2: "All module-to-module interactions covered by at least one integration test; all pass." |
| 29 | Security · automated scanning | Automated security scanning of secrets and dependencies; zero critical and high findings | 5 | scan report (SARIF) | — | `scan_security_gate` *(new)* | ❌ declared, never executed | Philosophy § 3.4.A #3: "Zero critical and zero high findings; scan covers dependencies and secrets." |
| 30 | Code review (four-eyes) | Code review by a second person (four-eyes) with a completed checklist | 5/6 | pull request | — | `verify_history_kept_gate` + `verify_review_gate` *(new)* | 🟡 only indirectly, when branch protection requires a review | Philosophy § 3.4.C #1: "At least one CODEOWNERS approval; PR checklist fully completed (correctness / style / traceability / logging)." |
| 31 | Version control discipline | Protected merge: CI green, no force-push, required reviews | 5/6 | host protection settings | — | `verify_history_kept_gate` | ✅ `check-branch-protection.sh` (honest "degraded" state allowed) | Philosophy § 3.4.C #2: "Merge commit on protected `main`; all CI checks green at merge time; branch protection rules enforced." · Philosophy § 3.4.C #2 Control: "Protect `main`: no force-push, require review + CI green" |
| 52 | Testability · reusable test suite | One verification strategy covers unit, integration and qualification testing: per level, what is tested, how, the entry and exit criteria, the integration order, and the regression approach *(ASPICE SWE.4, SWE.5, SWE.6)* | 3 → 4/5/6 | `docs/verification-strategy.md` · `verification-strategy.v1` *(new)* | qf-design | `check_strategy_contract_gate` *(new)* | ❌ | **Proposed by Claude, pending review** — 2026-09-30, to close an ASPICE SWE.4, SWE.5, SWE.6 level-1 gap (base practices quoted from memory). Wording is Claude's, not Alex's |

#### Stage 7 — Acceptance (Philosophy § 3.5)

| # | Principle | Practice | Authored → verified | Artifact · contract | Writes (plugin) | Checks (gate) | Today on `main` | Source |
|---|---|---|---|---|---|---|---|---|
| 32 | Acceptance *(proposed)* | The release is deployed to staging, tagged, and its health endpoint answers | 7 | deploy record | qf-release *(new)* | `verify_staging_gate` *(new)* | ❌ skill prose only | Philosophy § 3.5.A #1: "Build succeeded; staging URL responds 200 on health endpoint; deployment tagged with release version." |
| 33 | Acceptance *(proposed)* | Every acceptance criterion is covered by an end-to-end test that passes against staging | 7 | E2E tests | qf-tdd | `verify_tests_to_requirements_link_gate` (acceptance level) + `verify_end_to_end_tests_gate` *(new)* | 🟡 an acceptance-level test must exist for some REQ types; not run against staging | Philosophy § 3.5.A #2: "Every REQ acceptance criterion covered by at least one E2E test; all pass." |
| 34 | Performance testing | Performance benchmarks: response time, query count, memory; no regression against baseline | 6/7 | benchmark report | qf-tdd | `verify_performance_gate` *(new)* | ❌ | Philosophy § 3.5.A #3: "Response times for each critical endpoint within NFR threshold with no regression vs baseline; query count per operation within NFR threshold with no N+1 patterns detected; memory usage under load within threshold with no upward trend across repeated runs (no leak)." |
| 35 | Performance testing | Every NFR passes its declared threshold before release | 7 | NFR report | — | `verify_nfr_thresholds_gate` *(new)* | ❌ | Philosophy § 3.5.C #1: "Every NFR has explicit pass/fail; all NFRs pass for the release to proceed." |
| 36 | Acceptance *(proposed)* | Product Owner acceptance is recorded; rejections become backlog items | 7 | acceptance export | — | `verify_po_acceptance_gate` *(new)* | 🟡 the traceability report reads the acceptance export ("Accepted" column); nothing gates on it | Philosophy § 3.5.C #2: "Explicit approval recorded from PO; rejection feedback captured as backlog items." |
| 53 | Version control discipline | Every release is a baseline: a tag that pins code, requirements, diagrams, the framework SHA and the plugin lockfile *(ASPICE SUP.8)* | 7 | release tag + `skills-lock.json` + submodule SHA | — | `verify_release_baseline_gate` *(new)* | 🟡 tags are read by the traceability report ("Released" column); nothing checks a release pins everything | **Proposed by Claude, pending review** — 2026-09-30, to close an ASPICE SUP.8 level-1 gap (base practices quoted from memory). Wording is Claude's, not Alex's |

#### Operation (Philosophy § 3.6)

| # | Principle | Practice | Authored → verified | Artifact · contract | Writes (plugin) | Checks (gate) | Today on `main` | Source |
|---|---|---|---|---|---|---|---|---|
| 37 | Observability | Alerts cover every critical path and security signal (e.g. failed-auth bursts); tested in staging | O | `runtime-observability/alerts/` | qf-ops *(new)* | `check_observability_gate` *(new)* | ❌ skill prose only | Philosophy § 3.6.A #1: "Alerts cover every critical path defined in NFR requirements; security alert fires after N failed authentication attempts within a time window; all alerts tested in staging before production." |
| 38 | Observability | Structured logs aggregated centrally; a dashboard covers every module | O | `runtime-observability/dashboards/` | qf-ops | `check_observability_gate` | ❌ | Philosophy § 3.6.A #2: "Dashboard queries cover every feature module; accessible to on-call team." |
| 39 | Observability | Health checks and uptime monitoring meet the SLA | O | `runtime-observability/health-checks/` | qf-ops | `check_observability_gate` | ❌ | Philosophy § 3.6.A #3: "Health endpoint returns status per NFR; measured uptime meets SLA for the period." |
| 40 | Feedback loop *(proposed)* | Production feedback becomes backlog items labelled `origin:prod`, linked to the incident | O → 1 | issues | — | `check_production_feedback_gate` *(new)* | ❌ | Philosophy § 3.6.C #1: "Production-derived issues labeled `origin:prod` and linked to incident ID or log reference." |
| 41 | Feedback loop *(proposed)* | Retrospective action items have an owner and a due date and are tracked to closure | O → 1 | issues | — | `check_retro_actions_gate` *(new)* | ❌ | Philosophy § 3.6.C #2: "Each action item has owner and due date; items tracked to closure via linked GitHub Issues." |
| 54 | Feedback loop *(proposed)* | Every problem is tracked to closure: its issue links the affected requirement, the fixing pull request and the test that proves the fix, and is closed only then *(ASPICE SUP.9)* | O → 1 | issues | — | `check_problem_tracking_gate` *(new)* | ❌ | **Proposed by Claude, pending review** — 2026-09-30, to close an ASPICE SUP.9 level-1 gap (base practices quoted from memory). Wording is Claude's, not Alex's |

### B.5 What became of the earlier framework's skills and scripts

**Framework skills** (earlier names → current names): requirements-authoring →
write_requirements_skill · domain-glossary → define_glossary_terms_skill ·
nfr-measurability → specify_nfr_measurement_skill · design-artifacts →
write_design_skill · testability-discipline → ensure_testability_skill ·
security-test-templates → create_security_tests_skill · adr-discipline →
record_decisions_skill · tdd-cycle-enforcement → enforce_test_first_skill ·
(new, 2026-10-10) construct_units_skill ·
structured-logging → emit_log_events_skill · env-config-awareness →
validate_env_config_skill · verification-suite-execution →
run_verification_suites_skill · production-observability →
configure_observability_skill · code-review-gate → review_code_skill ·
system-acceptance-gate → prepare_acceptance_skill · framework-feedback →
report_framework_feedback_skill.

**Scripts of the earlier framework.**

| Script | Fate |
|---|---|
| check-commit-message, check-commit-range, check-branch-name | Kept — one gate, check_commit_conventions_gate (SUP.8 BP4) |
| check-framework-feedback | Kept — check_framework_feedback_gate (principle-only) |
| check-sdd-chain | Reshaped into a **pipeline precondition**: every plugin declared in the product configuration exists and targets the right contract version |
| check-integration-consistency | Reshaped into a **pipeline precondition**: the product configuration is valid and complete; deprecations.yaml is dropped |
| check-module-structure | Dropped 2026-10-01 with practice 19; revived 2026-10-10 as a flexible rule of verify_code_to_design_link_gate (UNIT_OUTSIDE_COMPONENT): only the component segment of the path is fixed |
| check-architecture-exists | Dropped — a feature cannot pass verify_requirements_to_diagram_link_gate or check_design_contract_gate without an architecture to link to |
