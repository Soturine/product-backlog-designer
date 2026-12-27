# Changelog

## [0.10.0] — 2026-12-27

Audits that keep the backlog they audit, coverage and planning that follow the work, and a report that opens with the answer. Still 0.x with conditional qualification, and still no live tracker access. [Evidence](docs/evidence/v0.10.0.md).

**Compatibility.** The backlog schema stays 1.2.0 and the FTD handoff becomes 1.2 (additions only). Gate IDs did not change, but some gates are stricter: coverage needs active work, confirmed high findings fail the gate they name, and a doubt recorded by a reader must be handled. A backlog that passed in 0.9.0 can fail now. The FTD instructions file is now `instructions.md` (it was `ftd-instructions.md`), and the items table of CSV and XLSX has a new last column, `in_scope`.

**Known limits.** No new independent agent round. Open in the [ledger](benchmarks/qualification-ledger.json): QL-011, QL-015, QL-017, QL-020 and QL-022.

- Upstream maintenance policy: `docs/upstream-maintenance.md`, linked from `SKILL.md` and packaged with the skill assets, says how a defect of PBD found during real use is reproduced, fixed and integrated. It grants no authority by itself. Documentation only.
- The privacy scan no longer reports a pinned version such as `tool@v8.30.0` as an e-mail address. The last part of an address is alphabetic (or punycode), as every top-level domain is; addresses are still found.
- The privacy scan accepts any address in a domain reserved for tests and documentation, such as `owner@shop.test`: before, only the bare `test` and `invalid` passed. Real domains that merely resemble them are still found.
- **Privacy scan coverage** (PBD-DF-01/02). Text is recognized by content instead of a list of extensions: the same secret in `.ts`, `.sql`, `.env` or `.go` was silently ignored while the file counted as scanned. The result now separates selected, examined, skipped and unreadable files, and `complete` says whether anything was left out. A path outside the root, a missing path and a link are refused with exit 3 instead of a traceback or a clean result. New signals: credentials inside a URL and unquoted assignments in configuration files; a psql variable in a SQL file is no longer reported.
- **Planning follows the work, not only the links.** With hours on tasks, a task now waits for the predecessor of its story, tasks of blocked or deferred work are no longer placed in a sprint (unless they declare their own readiness), and an epic or feature named as a predecessor stands for all of its work. Before, the three cases produced a sprint plan in an impossible order.
- **Malformed payloads are explained, not crashed on** (CQ-05). A value of the wrong kind in a ledger, claims, design, review or refinement file is reported with its path, together with every other one. Before, it ended in a Python traceback, and `"blocking": "false"` counted as blocking.
- **Nothing a reader doubted is lost.** Ambiguities and exclusions recorded by readers must end in a claim, a decision, a question (with the reader's evidence) or a stated dismissal (`reader_notes`). Before, they stayed in the reader ledger and nobody saw them. In audit and compare runs a doubt kept as a question enters the backlog directly.
- **Coverage needs active work.** A claim is no longer COVERED when every criterion that covers it is superseded or out of scope, or belongs to a replaced item. `split_item` and `merge_items` move active criteria and tasks to the new items (IDs stay) and coverage follows them; a criterion that fits no part must be assigned. New operation `set_disposition`; `update_criterion` also sets exceptions and verification approach.
- **Gates listen to the reviewer.** A confirmed high or critical finding fails the gate it names, and a failed epic, feature, enabler, spike, bug or task counts (only stories did). Minor confirmed findings are counted in the gate reason.
- **Any UTF-8 text is a source**, whatever its suffix. A format the runtime cannot extract keeps its original for native reading instead of being lost. A member that changes during intake is refused.
- **Tool folders and credential files inside a selected folder or archive are left out and reported** (`excluded by policy`). They no longer block G01, and `.env` or private keys are not copied into the run unless selected by name.
- Reviewers can cite a figure or scanned page of a readable document through their own transcription; claims located only by page, section or table no longer crash.
- Source comparison keeps numbers intact (`1.5%` is not `15%`, `-5` is not `5`), says `not_comparable` when it could not read a format, and ignores links and tool folders.
- Criteria that share an outcome but have different conditions or triggers are no longer refused as templated text.
- `pbd clarify` shows the alternatives of each question and only unresolved findings.
- **Audits keep the backlog they audit.** A PBD baseline enters with its own IDs, structured criteria (condition, trigger, outcomes, exceptions), questions, relations, decisions, readiness and field states; before, it was flattened to text with new IDs. What cannot be carried is listed with a count and the reason (`not_carried` and the run limitations), for every format.
- **More baselines open:** local Azure DevOps exports (REST pages and snapshots, with parent and predecessor links), query CSVs with one title column per level, CSV with semicolon or tab, and Excel encodings. A row with more cells than columns and a WIQL result with only IDs are refused with the way to fix them.
- Text around a list or table in acceptance HTML is no longer dropped, and `<` / `>` in plain text are not mistaken for HTML.
- **FTD handoff 1.2 (additive):** each criterion carries its exceptions and verification approach, each item its readiness and any reviewer dispute, and a seed holds the whole rule (text, condition, trigger, outcomes and exceptions) instead of only its text. The IDs of each seed moved to `seed_links`, because FTD refused the draft request when a seed carried them. The instructions file is now called `instructions.md`, the only name FTD opens.
- **The tracker text explains itself.** In the local Azure DevOps package, work that cannot start says so in the language of the backlog: blocked, partial, deferred or disputed, why, and which open question holds it.
- **A decision that changes a rule keeps its trace.** `pbd evolve` could retire the old rule but had no way to state the new one, so the updated criterion had nothing to trace. The new operation `add_claim` states a rule from an approved decision or a new source, later changes in the same proposal trace it, and the proposal must say what covers it.
- **A test result finds its story.** `pbd handoff ftd-impact` reads execution observations and lists the criteria and work items each one reaches, by exact ID, and whether the result was verified. It never changes the backlog.
- **A story waiting for an answer needs no criteria yet.** G06 failed a story that was correctly blocked by an open question, which pushed towards inventing a result. Such stories are now named in the reason of the gate; a story declared ready still needs criteria.
- **Replaced work is not sent as new.** After a decision replaced a story, the Azure package still carried it, with its criteria. It now stays out and is listed, so it can be closed by hand if it was already published. The items table of CSV and XLSX has a new last column, `in_scope`.
- **A drawing beside text is noticed.** A PDF page with a flowchart made of lines and curves was treated as fully read because it had no image. It is now a gap that the reader must look at; table borders are not.
- `pbd run status` shows a timeline: when each stage ended, the time since the previous event and how many submissions were refused. Token cost stays unknown.
- Guidance for sources that describe an API, a service or an event, and for delivery work (migration, rollback, monitoring, training). It applies only when a source mentions them.
- Internal: the gate engine has one function per gate, with identical results.
- **The report opens with the answer.** The first screen says in plain words what was produced and how much of it can be built now, draws the whole backlog as a map of clickable blocks (goals on top, work below, coloured by readiness) and shows what waits for a decision. Gates, metrics and charts stay in a folded "Quality checks" section with their result visible. New palette, larger text, the same offline single file.
- **Site:** a bilingual page (English and Portuguese, light and dark) with a live example report, published from `main` on every change; `AGENTS.md` says when to update it.

## [0.9.0] — 2026-11-26

Initial release (0.x): usable for local backlog work, with conditional qualification. No live tracker access exists; tracker work is a local package and an in-memory mock.

### Highlights
- Agent-led generation, audit, comparison, refinement, planning and evolution of product backlogs from selected sources, checked by a deterministic runtime with 18 quality gates.
- "Ready to build" as a first-class, typed fact: blocking questions linked to the work they block, reviewer disputes keep work out of sprints until resolved.
- An offline report that works as a review tool: readiness, explained gates, sortable table, Generic / Azure DevOps / Jira appearance, PT/EN/ES interface, accessible (automated scan).
- Team sprint plans with story owners, task assignees and per-person capacity; local Azure DevOps package and mock round trip; FTD handoff with a traceability map back to PBD IDs.

### Added
- Backlog schema 1.2.0 (additive): item readiness with `blocked_by` / `independent_of`; reviewer `readiness_check`.
- Evolution operations `answer_question`, `set_readiness`, `resolve_finding`; `pbd azure package`; `pbd handoff ftd-map` and `ftd-instructions.md` (handoff 1.1).
- Team planning input (team, sprints, responsibility modes, proposal, actual snapshot, user-stated estimates, assessments) with a plan-level G10.
- Gate explanations and glossary, appearance selector with original pictograms, dense sortable table, readiness views; mobile drawer access to appearance and theme.
- `tools/linux_check.sh` (Linux run without pip or sudo); axe-core browser test (`PBD_AXE_JS`); Apache-2.0 LICENSE and NOTICE.

### Changed
- Reviewer readiness disputes become confirmed G08 findings in the canonical backlog; disputed items are shown, exported and planned as not cleared for build.
- Normalized Azure snapshots are re-validated before use (a digest proves integrity, not authenticity).
- Report markup is smaller (6.57 MB → 6.32 MB on the 1,060-item fixture).
- READMEs rewritten; SKILL.md routes all modes and no longer points to a bundled source tree.

### Fixed
- D1–D9 found by the agent-led corrective runs (partial blockers, native PDF reading, closing questions, unknown refine fields, blocked tasks in sprints, team plan in summaries, package from existing backlogs, normalized snapshots) — see the corrective entry below.
- Accessibility issues found by axe-core (contrast, link distinction, focusable scroll regions, target size); PDF tests now declare their optional `pypdf` dependency.

### Compatibility
- Backlogs written with schema 1.1.x stay valid; items without readiness show as not assessed. Handoff 1.0 files are still read; seeds from them cannot be mapped to PBD IDs (reported as unresolved). Gate IDs and semantics unchanged except the documented G08 readiness extension.

### Known limitations
- QL-020 generator variance in classifying blocking questions; QL-017 DOCX/XLSX originals not natively readable on the Claude Code host; QL-015 automatic discovery on Codex unproven; QL-011 no manual screen-reader review; QL-021 FTD stores no PBD IDs natively (sidecar map only); QL-022 refactoring candidates. No live Azure DevOps or Jira; no new multi-agent qualification in this release.

### Evidence
- [v0.9.0](docs/evidence/v0.9.0.md), [corrective round](docs/evidence/corrective-round.md), [final qualification](docs/evidence/final-qualification.md), [ledger](benchmarks/qualification-ledger.json).

## Development history (before 0.9.0)

## Unreleased — corrective round: readiness, report review tool, team planning
- Backlog schema 1.2.0 (additive): agent-judged item readiness with typed `blocked_by`/`independent_of` links; runtime rejects readiness contradictions; reviewer `readiness_check`; G08 reflects readiness; planning never schedules blocked work (QL-019). Pre-1.2.0 artifacts stay valid and show as not assessed.
- Reviewer prose may cite design keys (rendered as links) but not per-story visible criterion IDs (QL-004 residual); the designer procedure no longer suggests citing criterion keys in text; the orchestrator procedure routes audit/compare/refine/plan/evolve/mock publish.
- Report: development readiness on the overview and per item, readiness filter, per-gate purpose/why/evidence type/status meaning/affected work/next step and a glossary, plain G02/G08 counts, presentation-only Generic/Azure DevOps/Jira appearance with original pictograms, sortable table with column visibility.
- Fixes from the agent-led corrective qualification: partial items may cite their blocker (D1); text-less PDFs are read natively as visual members (D3); evolution can `answer_question` with an approved decision and `set_readiness` (D4); unknown refine fields refused (D5); blocked tasks never follow their story into a sprint (D6); team plan in plan summary/Markdown (D7); `pbd azure package` for existing backlogs (D8); normalized snapshots accepted by `prepare` (D9).
- Accessibility: axe-core scan (local tooling) found 82 violation groups, all fixed; repeatable `tests/e2e/test_report_axe.py` when `PBD_AXE_JS` is set.
- Evidence: docs/evidence/corrective-round.md (R1-R8, bare-agent comparison, Assertiva and Derivanta Engine runs, performance); ledger updated (QL-004, QL-009, QL-013, QL-016, QL-018, QL-019 closed; QL-020-QL-022 added).
- `pbd plan` team plans: user-supplied team and capacity per person and unit, responsibility modes, agent-proposed placement/owners/assignees checked by the runtime, actual snapshot kept separate, plan-level G10; parent and child estimates never added. Plan report with sprint goals, owner/assignee board, load by person, story → tasks, unassigned/unallocated work and build order vs backlog position.

## Unreleased — M3–M6: mock Azure workflow, planning, evolution, FTD handoff
- M3: local Azure snapshots and discovered profiles; prepare/preview/approve/apply/verify against an in-memory mock only, with journal, idempotency, reconciliation, bounded retries and read-back; publication report. No live transport exists.
- M4: `pbd plan` — dependency order, MoSCoW/RICE/WSJF only with complete inputs, sprints only with known capacity, dates only from a user calendar, scenarios, checks, staleness; plan report.
- M5: `pbd evolve` — source diffs (formatting-only vs content), decisions superseding claims, retrace, supersede, split/merge lineage, human-edit protection, no deletion, stale-artifact detection; evolution report.
- M6: `pbd handoff ftd`; integrated flow test across every mode; wheel and sdist qualified in clean environments; install, hosts, troubleshooting and roadmap status tables; evidence in docs/evidence/M3-M6.md.

## Unreleased — M2: M1 fixes, audit and comparison modes, premium report
- M1 dogfood fixes: confirmed criteria/fields cannot trace only ambiguous, conflicting or unknown claims; container-only obligations are signalled; visible criterion IDs in text are rejected; source-stated field values are data obligations; skill assets ship in the wheel. One qualification ledger tracks open items.
- Import of existing backlogs (PBD JSON, `pbd.import` JSON, CSV) with fail-closed type mapping; `audit` and `compare` modes over local baselines; `refine` (plan, diff, approve keys, apply; no deletion); `check`, `clarify`, `profile show|infer|execution`; execution profiles economical/balanced/rigorous.
- Report rebuilt: sidebar and mobile drawer, routing and deep links, executive overview with readiness by concern and metrics with denominators, master/detail backlog explorer, requirements, findings, gates with evidence, sources, integration preview, comparison views; offline pt-BR/en/es interface; reduced-motion support; CSP by hash for style and script; core content without JavaScript; budgets at 1,060 items.
- Examples, re-renders of the recorded M1 runs (labelled), 15 screenshots and an animated demo; evidence in docs/evidence/M2.md. Semantic requalification deferred to the final integrated qualification.

## Unreleased — M0 corrective round and M1 agent-led generation
- Gate evidence is verified against artifact hashes, run and stage; coverage denominators carry hash-bound inventories and disposition breakdowns; G13 requires deterministic evidence of complete, independent review.
- Agent-led pipeline: `pbd start`, verified reader ledgers (one reader per declared source, quotes checked against cited lines and pages), claims reconciliation, design, independent review, `pbd finalize`; work orders describe each next stage.
- Sources: UTF-8/UTF-16/cp1252 text, DOCX (headers, footers, notes, comments), XLSX, PDF text layer (optional pypdf), images as visual members; gaps can never be certified as read without a vision transcription.
- Outputs: two-layer offline report.html (Assertiva design tokens), canonical JSON and projections, Markdown, CSV, XLSX, Mermaid, local Azure package; process profiles for generic, Azure Agile, Scrum, Basic and CMMI.
- Skill: procedures for orchestrator, readers, designer and reviewer; `pbd skill install`; discovery verified in a fresh Claude Code session.
- Dogfood: 12 synthetic cases with pre-registered gold, separate reader, generator, reviewer and evaluator agents; 90 gold obligations, 0 missed, 80/81 critical; two thresholds missed and reported. Eleven defects found and fixed with regressions.

## Unreleased — M0 runtime foundation
- Add `pbd` Python package (3.11+, sole runtime dependency `jsonschema`) and offline CLI: `doctor`, `schema`, `validate`, `inventory`, `id`, `run`, `privacy-scan`.
- Add strict versioned v1 JSON Schemas: backlog (sources, claims, items, criteria, relations, questions, decisions, findings, field provenance, temporal supersession, typed evidence), run manifest, gate report (G01–G18), publication plan (no DELETE) and receipt (mock never live-verified).
- Add opaque stable identity, canonical JSON digests, referential invariants (duplicates, dangling refs, parents, cycles, stale locators, namespace mixing), gate evidence rules, atomic state with hash-chained journal and checkpoint invalidation.
- Add source allowlist with traversal/symlink/junction rejection and in-place archive inspection limits; in-process zero-network guard; privacy scanner; default-deny remote-write authorization.
- Add unit, property, contract, security and docs-link tests with synthetic fixtures; ADR-0001, threat model, install guide, upstream pins and M0 evidence. No generation, rendering, tracker access or release.

## Unreleased — design baseline
- Define single agent-first skill, architecture, quality gates and source-first methodology.
- Specify native rich text, field provenance, profiles and Azure export/publication contracts.
- Document market references, benchmarks, synthetic fixture and implementation roadmap.
- No runtime, remote adapter, benchmark results or release claimed.

- Expand story and acceptance engineering, task planning, research bibliography and evaluation scenarios; specify mode-specific agent procedures.

- Expand bilingual README, single-entrypoint interaction contract, output/report design, Azure CLI bundle, targeted upstream implementation and license audit, reuse decisions and synthetic dashboard example. No upstream code vendored or runtime qualified.

- Specify source-only default, agent-led execution boundaries, evidence/temporal health, native table acceptance, offline calibration and implementation directive; extend quality gates without renumbering. No runtime or live integration executed.

- Require per-checkpoint commits, pushes, remote verification and authorized Git identity; prohibit AI authorship trailers and unnecessary CI, preserve required attribution and branch protections.
