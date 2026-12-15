# Backlog assurance — cross-tool qualification addendum

**Status:** proposed, NOT_RUN, no runtime or release claim. Baseline: PBD v0.9.0. Adapt the public [FTD hardening roadmap](https://github.com/Soturine/functional-test-designer/pull/5) to backlog design, not test execution. All examples below are independently constructed fictional library scenarios.

## Existing contracts and scope

PBD owns requirements, Epics, Features, Stories, acceptance criteria, Tasks, dependencies, readiness and planning. FTD owns test design; FTE owns execution and evidence. The current [README](../README.md) declares 18 gates, local packages, mock-only tracker apply/read-back, and exact-ID FTD sidecar mapping. No live tracker transport is implemented. Preserve these boundaries and the agent-first/source-first protocol.

Reconcile with [PR #1](https://github.com/Soturine/product-backlog-designer/pull/1), [PR #2](https://github.com/Soturine/product-backlog-designer/pull/2), [PR #3](https://github.com/Soturine/product-backlog-designer/pull/3) and the [qualification ledger](../benchmarks/qualification-ledger.json). This addendum extends existing work; it is not a competing roadmap. Reuse the existing gate IDs, CQ cases and tests when overlapping. Proposed priorities describe engineering risk, not confirmed current bugs.

| ID | Priority | Candidate | Existing owners / related CQ |
| --- | --- | --- | --- |
| XL-01 | P0 | Root-bound immutable baseline and evolution | G01/G11/G15/G16; CQ-01/02/04 |
| XL-02 | P0 | Last active obligation witness, identity and trace repair | G02/G03/G04/G09/G15; CQ-01/03/06/07 |
| XL-03 | P1 | Observable acceptance, navigation and supported variants | G05/G06/G07/G09/G13; CQ-06/08 |
| XL-04 | P1 | Source-first Questions/Findings and scoped readiness | G08/G09/G13; CQ-03/07/08/13 |
| XL-05 | P1 | Priority rationale, risk and task completeness | G05/G07/G10; CQ-09/16 |
| XL-06 | P1 | Cross-tool trace and feedback after successive revisions | G04/G06/G11/G15; CQ-01/06/13/17 |
| XL-07 | P1 | Complete effective and selective export | G03/G11/G12/G15/G17; CQ-01/10 |
| XL-08 | P1 | Recovery, idempotence and read-back | G12/G15/G16/G17/G18; CQ-10/13 |
| XL-09 | P1 | Self-contained localized tracker context | G04/G08/G11/G17/G18; CQ-01/08/10 |
| XL-10 | P1 | Bounded review, checkpoints and gate fidelity | G01/G11/G13/G15; CQ-05/11/15/17 |

## XL-01 — Isolate all writers

Inspect run resolution, current pointers, snapshots, refine/evolve, approval, reports and export. A copied run with stale absolute metadata must never write to the old root. Explicit destination, containment checks (relative paths, traversal, symlinks, hard links, Windows junctions), verified lineage and digest-bound approval are required. Do not silently rewrite finalized history. Qualify compatibility and large-tree cost.

Regression: copy a validated fictional library backlog from A to B with stale pointers; inventory and hash A; exercise report, rejection, approved evolution, resume and export in B. Every write must remain in B or fail before mutation. Verify no additional files in A. Repeat on actual Windows/Linux and use valid relocation as positive control.

## XL-02 — Preserve semantic coverage, not just links

Use independent source obligations as denominator. Refine/split/merge/supersede may remove the final active criterion witnessing an obligation. Distinguish active, replaced, unresolved, withdrawn and out-of-scope claims; require authority, source locators and explicit dispositions. Keep stable work-item and criterion IDs, human edits and lineage. A repair of an incomplete trace is not necessarily a new product decision. Do not manufacture requirements to satisfy a schema. Unresolved cases remain visible without artificial coverage credit; no automatic deletion.

Regression: one criterion witnesses an approved rule; revision moves the outcome, another revision changes a different story. Test missing witness, valid transfer, authorized withdrawal/restoration, unchanged items, stale dependency/FTD maps, rejected transition atomicity and effective coverage after two revisions. A retired or non-observing criterion cannot satisfy the current obligation.

## XL-03 — User-visible acceptance and necessary work

Extend [acceptance engineering](acceptance-engineering.md) and [work items](work-items.md). Distinguish API/page existence, reachability from required entry surface, role authorization, persistence and actual outcome. Discover supported interfaces and configurations from sources and approved decisions. Direct URL or API access is not equivalent to navigating through a required menu. Avoid a Cartesian explosion of Stories/criteria and arbitrary UI constraints.

Synthetic scenario: a library service explicitly requires opening Reservations from the member menu in Classic and Compact shells. Candidate A implements both pages and the endpoint but omits Compact's menu entry; B exposes both authorized entries. A cannot receive full functional acceptance from direct endpoint tests. Controls: unauthorized user, only Classic in scope, a requirement for access with no prescribed entry surface. Do not invent variants, exact URL, wording or SLA. Scope accessibility, responsive layouts and localization by authority and risk.

Criteria assert actor, state, trigger and observable outcome. Tasks cover relevant layers (entry point, authorization, applicable UI, integration and regression) based on real architecture. Consider persistence, rollback, concurrency, duplicate actions, delayed response and data scope when justified. Do not turn every technical probe into a normative product requirement. Negative controls must reach the intended guard; positive controls prove prerequisites. Preserve concise valid criteria.

## XL-04 — Answer from authority before interrupting humans

Use exact source locators, roles, versions and explicitly approved supersession. First resolve questions using selected requirements, acceptance criteria and decisions. Technical evidence clarifies feasibility, not authority to change product behavior. An unspecified harmless detail need not become a blocker. Separate answered, partial, unresolved, obsolete and deferred using compatible typed contracts. Findings distinguish confirmed defect, divergence, missing evidence, documentation issue, risk, optional improvement and external dependency.

Escalate only when sources are insufficient and the choice materially changes scope, operation or risk. Keep unaffected work moving. Reconcile stale blocked_by/independent_of links and reviewer disputes under G08. Never close a real conflict merely to improve metrics.

Regression: answer in another appendix, approved later clarification, real contradiction, harmless unspecified label, unavailable integration contract, independent spike and actual UI defect against a clear rule. Measure false closure, missed material ambiguity, unnecessary human-question rate and correct scoped readiness against blind gold.

## XL-05 — Priority and delivery scope

Separate business priority, risk/severity, urgency, effort, dependency order and readiness. Blocked high-risk work stays high priority. Each inferred priority needs rationale and provenance; preserve confirmed human choices and target scale. Do not invent weights, capacity, assignments, estimates or dates. Qualify coverage of relevant rollout, migration, recovery, monitoring, training and handover only when sourced or explicitly proposed.

Regression: contrast optional formatting, unauthorized access, data corruption and a missing release prerequisite. Verify priority rationale and consistent local/remote mapping; priority must not be conflated with status or sprint scheduling. Preserve an explicit human priority even if the agent recommends a different value.

## XL-06 — Trace and feedback contract

Use the existing [handoff contracts](commands.md#ftd-handoff-and-traceability-map) and exact canonical IDs, not titles. Version optional exchange of obligation/criterion/item identity, source digest, accepted decision, test key and revision, variant, test point, execution verdict and evidence reference. Distinguish designed, mapped, executed, passed, blocked and unverified. Keep questions/decisions scoped, stale maps visible after evolution, and many-to-many relations honest. A failed test can be a product defect, test-definition issue, harness/environment issue or a missing criterion. Route by evidence; never automatically rewrite requirements, close work items or treat a green runner as acceptance.

Regression: prior test maps to a changed criterion, new test covers a replacement, one unchanged criterion remains valid, and a direct-URL execution misses a required menu. Detect stale bindings and missing witness; preserve unaffected mappings and separate exact revision and configuration. No mandatory installation of other skills.

## XL-07 — Export effective scope and topology

Distinguish canonical baseline, latest delta and full current effective backlog. Two successive revisions can leave earlier additions/corrections untouched in the latest delta. Preserve them in first full export. Allow explicitly selected levels/items without automatically creating unrelated parents, hierarchies, links, areas, iterations or assignments. Resolve required dependencies against existing verified targets or fail closed; do not flatten incompatible hierarchy or silently include dependencies. Preview exact writes and field loss. No automatic deletion.

Synthetic A,B,C -> edit A/add D -> edit B: first full package includes A', B', C, D, with stable keys. Selective export of Tasks must either use approved existing parents or report a missing parent; no implicit work-item creation. Grouping/display is distinct from publication scope.

## XL-08 — Publication safety and fidelity

Extend the existing [Azure mock protocol](azure.md), including its journal and lost-response reconciliation; do not introduce a second publisher. Qualify prepare/approval/apply/read-back for stable ownership, exact destination, revision preconditions, partial writes, interruption, resume, duplicate keys, conflicting edits, stale plans and retry bounds. Never create a duplicate on unknown remote outcome; no automatic delete or fake rollback. Compare every managed field and relation after apply, not only counts or samples. Preserve human changes. Explicitly separate optional link writes and metadata-only synchronization from new creates.

PBD remains mock/local-only in this proposal. Test mock Azure REST faults and existing CSV fidelity first. A future authorized disposable live adapter may reuse Azure CLI/Identity; it must be separately reviewed and qualified. No live login, read or write in development tests.

## XL-09 — Work items readable without local reports

Extend native-field preview and [field policy](work-items.md). Render human-readable context in the chosen language: priority reason, current readiness and precise blocker, relevant questions/findings with disposition, evidence, applicable source, dependencies and next action. Keep acceptance criteria in the proper field. Distinguish provenance, proposal, confirmed behavior and execution evidence. Use stable machine metadata for interchange but not as the only explanation. Include optional consolidated decision register in local outputs; future tracker documentation export requires separate authorization and explicit target. Do not create a Work Item per question/finding automatically. Only confirmed product defects are candidates for reviewed bug proposals.

Regression: ready/partial/blocked Stories with resolved and open questions, high-priority blocker, finding needing no code, and a real defect candidate. Mock round-trip preserves readable localized HTML, Unicode, native criteria, IDs, metadata, current dispositions and sanitized notes. No secret, local path or internal raw evidence. Updating descriptions must not replace human edits or execution records.

## XL-10 — Bounded and resumable qualification

Inventory project-native lint, formatting, typing, build, migration and regression gates when auditing delivery Tasks; distinguish proposed/required/executed/passed/failed/blocked/skipped and bind evidence to exact commit/configuration/environment. A green subset or in-progress suite does not qualify a release. Compare actual built/deployed artifact and intended revision. Do not require a full suite for every harmless change if project policy permits justified evidence reuse; never bypass an applicable blocking gate.

Use source-first agent review, stable batches, hashes and completed/remaining IDs. Resume after interruption without regenerating approved artifacts or repeating identical-digest work. Aggregate independent validation errors, preflight unsupported combinations early, and retain concise actionable diagnostics. Distinguish same-model second pass from verified independence. Avoid mandatory fixed counts or brittle keyword-based semantics.

## Qualification and integration sequence

1. Reconcile each XL with CQ and ledger entries, inspect actual implementation, reproduce on synthetic fixtures, mark existing behavior as positive controls. Do not claim an analogous FTD defect proves a PBD defect.
2. Protect baseline/coverage invariants first; then acceptance and question/readiness, cross-tool trace, priority and reporting; then effective/selective mock export and read-back.
3. Use unit/property/metamorphic tests for mechanics and blind source-first agent evaluations for semantics. Include false-green and valid concise controls, two successive revisions, partial execution and unsupported scope.
4. Verify all native gates, installed-artifact smoke, Windows/Linux and canonical/export compatibility; record exact commands, revisions, actual statuses, denominators and limitations. No unnecessary remote CI; no unqualified release/version bump.
5. Update the canonical roadmap, qualification ledger, schemas/migration notes and relevant existing owner docs during implementation rather than duplicating policies.

Definition of done: no unauthorized baseline writes, no unaccounted last-witness loss, no false claim of readiness or publication, no stale trace presented as coverage, actionable localized context, valid controls accepted, actual qualification clearly distinguished from proposals. Preserve local-first and optional interoperability. No external private material, copied logs or identities.

## Adaptive product/requirements engineering (2026-12-15)

Retrospective: v0.9.0 README, XL-01–10 and #1–3 proposals preserve source-first semantic reasoning and deterministic graph/identity checks, so retain them. Do not introduce compulsory Epics/Features/Story counts, INVEST lexical checker, fixed Given/When/Then wording or story decomposition from implementation alone. Extend XL source/coverage/readiness and planning controls; reconcile API #5 and existing CQ/QL ledger. 18 gates do not prove semantic completeness or real tracker readiness.

For greenfield or unclear product intent use discovery, domain modeling (DDD when complexity warrants), stakeholder examples/BDD/ATDD, prototypes and acceptance discussion. For existing requirements use characterization, source authority, decision trace and incremental spec/ADR, not forced re-generation. For schema/graph/ID/export/persistence use contract-first, selective TDD, property/state-model/fault injection; for requirement interpretation, decomposition and value use agent-led evidence/eval-driven review. Research current relevant product, planning and evaluation practices when a material choice arises; compare alternatives and constraints, re-evaluate during scope/authority changes. No static methodology classifier or mandatory external tool.

Controls (NOT_RUN): two valid decompositions of one invented service policy with different story counts, both covering the same obligations; a beautiful INVEST-formatted story with no actual acceptance evidence; a clear criterion not in Gherkin; conflicting sources and a withdrawn requirement; dependency cycle; sprint proposal with absent capacity; ambiguous authority must remain a Question; effective export retains human edits. Qualify independent source review before backlog inspection, native document reading, holdout domain/locale, exact-ID graph/incremental reconciliation, mock-only publication and cost. Compare candidate, released and bare agent with matched contexts. Avoid shaping the semantic grader to one authored story. References: [Agile Alliance ATDD](https://agilealliance.org/glossary/atdd/), [OpenAI skill evals](https://developers.openai.com/blog/eval-skills), [Anthropic agent evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents). No runtime change.

## Worked source-first qualification and incremental delivery (2026-12-15)

Keep XL-01–10 and existing CQ/QL ledger; reconcile API #5 and earlier PRs before adding any gate. Stage source authority and coverage first, then acceptance/dependencies, then export/maintenance and cross-tool handoff. Do not require a fixed story hierarchy or number of artifacts.

Fictional source: library users may reserve available copies; only a librarian may cancel another user's reservation; no copy may be reserved twice; after a cancellation the copy becomes available. An appendix clarifies that expired reservations are removed by a scheduled process, but says nothing about timing. Independently enumerate obligations before viewing outputs. Decomposition A: separate Reserve, Cancel, Expire stories. B: one reservation lifecycle feature with granular criteria and separate authorization story. Both may pass if every obligation has a meaningful witness, distinct role and state, and timing uncertainty retained as Question. C omits authorization or invents 24-hour timeout; reject the gap, not story count or lack of Gherkin. D repeats source text but provides no observable acceptance; diagnose incomplete witness.

Evidence: source locator/authority, obligation-to-story-to-criterion mapping, actual graph and dependencies, questions, reviewer judgment and unknowns. Mock export then authorized update with stable keys, manual fields and human ordering protected; read back effective artifact and reject stale revision. Compare no-skill/released/candidate in matched contexts and new domains, locale and conflicting/superseding sources; independent reviewer blinded to decomposition identity where possible. Score missing obligations, inventions, actionable criteria, unsupported priorities and rework separately; avoid one aggregate that hides lost obligation. Calibrate with alternative-valid and meaningful negative controls; no forced INVEST keyword scoring. For exact graph/IDs use property/contract/fault tests; for decomposition use evidence-led evals and stakeholder acceptance when feasible. Reassess current methods when context warrants. [Agile Alliance ATDD](https://agilealliance.org/glossary/atdd/), [OpenAI skill evals](https://developers.openai.com/blog/eval-skills). NOT_RUN; no actual tracker write or release.

## Source-level retrospective: compiler gates versus source-first judgment (2026-12-15)

STATIC_PARTIAL / NOT_RUN. Inspected `main@0e8f38809805b962c87ffbfbab1caa2694d877e0`; tree contains 705 files, not all read. Existing PBD has real safeguards; do not replace them wholesale with another methodology.

| Source | Verified mechanism | Disposition |
| --- | --- | --- |
| [design.py:332–374](https://github.com/Soturine/product-backlog-designer/blob/0e8f38809805b962c87ffbfbab1caa2694d877e0/src/pbd/pipeline/design.py#L332-L374) | Rejects free-text visible criterion IDs and references to other design keys. _templated masks digits and normalized text and flags >=3 identical entries. | ID referential clarity is legitimate; investigate if text guard incorrectly rejects source-derived repeated business conditions. Do not automatically weaken. |
| [design.py:690–765](https://github.com/Soturine/product-backlog-designer/blob/0e8f38809805b962c87ffbfbab1caa2694d877e0/src/pbd/pipeline/design.py#L690-L765) | compile_design calls _visible_id_refs and _templated on item descriptions/criteria, returns errors before building backlog. | Hard compile gate, not advisory. Candidate for benign/fault calibration and source-driven alternatives. |
| [review.py:1–125](https://github.com/Soturine/product-backlog-designer/blob/0e8f38809805b962c87ffbfbab1caa2694d877e0/src/pbd/pipeline/review.py#L1-L125) | Reviewer identity/model and separate_agent vs sequential_role validated; reread list and own transcription; independent obligation inventory requires locator/quote, known keys, rationale. | Keep source-first review and exact trace. Inventory/quote validity is not proof complete reading or semantic entailment. Separate operational evidence and declared independence. |
| [gates_engine.py:34–125](https://github.com/Soturine/product-backlog-designer/blob/0e8f38809805b962c87ffbfbab1caa2694d877e0/src/pbd/pipeline/gates_engine.py#L34-L125) | G01 records coverage breakdown, independent inventory digest and reading completeness. G02 uses independent reviewer obligations and fails partial/missing or blocks incomplete. | Reuse denominator. A small internally consistent reviewer inventory can still miss source obligations; independent semantic qualification remains needed. |

### PBD-S1 — repeated language may be a true rule, not boilerplate

Synthetic approved source defines three distinct role-specific limits: Gold customer limit 10, Silver 5, Basic 2, all with same behavior. Three criteria may legitimately differ only by numeric boundary if the source explicitly defines them and each has separate role/witness. Current digit-masking filter may group such wording. This is a testable hypothesis, not a reproduced compile failure; first run a valid full fixture using actual contract. Controls: three vague generic criteria pasted across unrelated stories; three true parameterized rules with evidence; repeated boilerplate that loses different exceptions; source-approved common acceptance clause reused by separate obligations. Compare retain guard, scope to actual evidence/duplication, agent review/advisory with justified disposition, or structured parameterization when supported. Do not force extra synonyms to evade the gate or collapse distinct story/criterion IDs. Do not prescribe count or prose style.

### PBD-S2 — coverage denominator and independent authority

Use a document with explicit reserve/cancel rule, exception in appendix, contradictory version and unknown timer. Independently enumerate obligations before examining generated backlog; compare two valid decompositions, each covering distinct role, transition and ambiguity. A review quoting only the main rule with valid IDs and claiming 100% is insufficient; check source completeness and rationale. A partial/unreadable appendix stays BLOCKED/Question, not invented requirement. Separate source completeness, claim support, coverage witness, INVEST quality, acceptance and actual tracker export. Independence is more than different agent names; qualify on host and record visibility. Do not force subagents where unavailable; record sequential review limitation.

### Qualification and incremental owner changes

1. Inspect current tests and quality owner docs in skill_assets, graph schema, review/audit and existing CQ/QL ledger before new tests. Map XL items to actual mechanism and any prior fixes.
2. Characterize compile gate and generate the benign/fault pair. If no false refusal, retain; if reproduced, compare minimal improvement with equivalent/stronger semantic protection. Preserve all approved claims, questions and stable IDs. No wording bypass.
3. Test reviewer/evaluator by missing obligation, valid alternative decompositions, wrong quote/locator, copied claim disguised as source-first review, unresolved assumption and empty/partial source. Holdout from unseen domain and locale; evaluate actual host activation and artifacts.
4. Maintain exact graph/identity, publication and effective-state contracts; compare plan/read-back using synthetic provider only until authorized. No new universal method or tracker side effect. Report per-obligation outcomes, false refusals/accepts, uncertain source, cost and rework; no aggregate hiding missing rule.

Research: [Agile Alliance ATDD](https://agilealliance.org/glossary/atdd/), [Google behavior tests](https://testing.googleblog.com/2013/08/testing-on-toilet-test-behavior-not.html), [OpenAI skill evals](https://developers.openai.com/blog/eval-skills). Current-source research informs techniques, not unapproved product requirements. No runtime change, tests or claims of completed implementation.
