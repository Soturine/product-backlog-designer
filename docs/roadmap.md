# Roadmap

Status per milestone (owner policy for M2–M6: main agent only, deterministic qualification per milestone, semantic requalification once at the end). Documentation does not count as runtime completion.

| Milestone | implementation_status | deterministic_qualification | semantic_qualification | Evidence |
|---|---|---|---|---|
| M0 Foundation | implemented | pass | not_applicable | [M0](evidence/M0.md) |
| M1 Generation | implemented | pass | M1: 2 thresholds missed; final qualification: c04 and c06 met | [M1](evidence/M1.md), [final](evidence/final-qualification.md) |
| M2 Audit, compare, report | implemented | pass | audit: pass (F3); compare and refine: agent-led runs met (corrective R3, R4b) | [M2](evidence/M2.md), [corrective](evidence/corrective-round.md) |
| M3 Azure (mock only) | implemented (mock) | pass | not_applicable; live NOT_RUN | [M3–M6](evidence/M3-M6.md) |
| M4 Planning | implemented (+ team plans) | pass | agent-led team plan run (corrective R4) | [M3–M6](evidence/M3-M6.md), [corrective](evidence/corrective-round.md) |
| M5 Evolution | implemented | pass | agent-led evolution with a decision answering a question (corrective R4b) | [M3–M6](evidence/M3-M6.md), [corrective](evidence/corrective-round.md) |
| M6 Ecosystem | implemented (FTD handoff and map, packaging, docs); GitHub/Jira adapters not implemented | pass | F1 one-request run; real FTD consumption (R7, designed only); Codex explicit use (R8); automatic discovery unproven | [M3–M6](evidence/M3-M6.md), [corrective](evidence/corrective-round.md) |

Open items live in one [qualification ledger](../benchmarks/qualification-ledger.json). Release **v0.9.0** (initial 0.x release, conditional qualification): [v0.9.0 evidence](evidence/v0.9.0.md). No new milestone is opened by this release.

## After v0.9.0: the open proposals, item by item

Pull requests [#1](https://github.com/Soturine/product-backlog-designer/pull/1) to [#5](https://github.com/Soturine/product-backlog-designer/pull/5) and the branch `docs/adaptive-assurance-research-20261207` proposed the work below. Their texts stay there; this table is the status. **Implemented** means code or procedure plus an automated test. No item was requalified with new agent runs in this round, so nothing here claims better backlogs, only fixed mechanics.

| Item | Status | Where it lives, and what is missing |
|---|---|---|
| CQ-01, CQ-10, CQ-X03 (faithful import) | implemented | `importer.py`; `test_import_fidelity.py`, `test_importer.py`. Losses are listed, not hidden |
| CQ-02, CQ-12, CQ-X06 (source intake, text by content) | implemented | `extract.py`, `privacy.py`; `test_source_intake.py`, `test_privacy_scope.py` |
| CQ-03, CQ-07, XL-02, PBD-S2 (nothing doubted is lost, last active witness, findings fail gates) | implemented | `design.py`, `invariants.py`, `gates_engine.py`; `test_assurance.py`. A reviewer with a poor inventory can still miss an obligation: that needs agent runs |
| CQ-04, XL-01 (isolated copies, long paths) | implemented | `test_isolation.py`, on Windows; links and junctions in `test_scope.py` |
| CQ-05 (all errors at once) | implemented | `shapes.py`; `test_shapes.py` |
| CQ-08, PBD-E01 (testable acceptance, readiness, disputes) | implemented in v0.9.0 | `test_readiness.py`, `test_disputed_readiness.py`; variance in QL-020 |
| CQ-09, PBD-E07, PB-03 (planning) | implemented | `planning.py`; `test_planning.py`, `test_team_planning.py`. RICE and WSJF only with the user's numbers |
| CQ-13, CQ-X08 (what each gate proves) | implemented | reviewer identity is declared as self-reported (G13); readiness, coverage and publication are separate |
| CQ-14, PBD-E02 (drawings and scans) | implemented | a vector drawing beside text is a gap, like an image; `test_formats.py`. DOCX and XLSX need a host that opens them (QL-017) |
| CQ-15, CQ-X09 (times, retries, resume) | implemented | `pbd run status` shows when each stage ended, the waiting time and the refused submissions. Token cost is unknown to the runtime |
| CQ-16, XL-05 (delivery work, priority) | procedure only | [delivery work](acceptance-engineering.md#delivery-work); no agent run |
| CQ-17 (one place per rule) | implemented | this table replaces the separate plans |
| CQ-06, CQ-X07, CQ-X11, XL-03, XL-04 (authority, reachability, answering from the sources) | procedure only | designer, reviewer and [acceptance engineering](acceptance-engineering.md); no agent run |
| CQ-11 (very large sources) | partial | reading ranges are verified line by line; several agents sharing one source was not tried |
| CQ-X01 (clean installation) | partial | wheel and skill installation are tested; host discovery is QL-015 |
| CQ-X02 (excluded obligations stay traceable) | implemented | `set_disposition` and `reader_notes` |
| CQ-X04 (offline target profile) | partial | a snapshot reveals the fields; G17 stays BLOCKED without a real target |
| CQ-X05 (reuse a reading) | deferred | unchanged stages are reused inside a run; across runs the reader's contract would have to be compared |
| CQ-X10 (projections) | implemented | axe in the browser tests; screen reader is QL-011 |
| XL-06, PBD-E04, PBD-API-04, PB-05 (hand-off to test design) | implemented | handoff 1.2 with the whole rule, exact IDs and revision; `test_handoff.py`, `test_ftd_map.py`. Run for real once with FTD and FTE on a synthetic project: 10 of 10 seeds linked, and a test result came back to its criterion (`ftd-impact`) |
| XL-07, PBD-E05, PB-04 (effective export after several revisions) | implemented | replaced work is no longer sent as new; `test_tracker_context.py`. Choosing single items to export is not supported: choose levels |
| XL-08, PBD-E09 (safe publication) | implemented against the mock | `test_azure_mock.py`; live publication is out of scope |
| XL-09 (readable without the local report) | implemented | waiting work says why, and which question holds it, in the tracker text; `test_tracker_context.py` |
| XL-10, PBD-E03, PB-01 (independent bounded review) | implemented in v0.9.0 | reviewer reads the sources first; independence is declared, not proven |
| PBD-S1 (repeated wording can be a real rule) | implemented | criteria with different conditions are not boilerplate; `test_assurance.py` |
| PBD-API-01, 02, 03, 06 (services, effects, tasks) | procedure only | [the API section](acceptance-engineering.md#when-the-sources-describe-an-api-a-service-or-an-event), used only when a source speaks of one; questions Q1 to Q6 not run |
| PBD-API-05 (contract evolution) | partial | `pbd evolve` keeps IDs and human edits, and `add_claim` gives a changed rule its new source; there is no contract-specific comparison |
| PBD-E06 (product discovery) | rejected for now | PBD starts from sources; inventing interviews or demand is what it refuses |
| PBD-E08 (activation in other hosts) | open | QL-015 |
| PBD-E10, PB-02 (evaluate the evaluators, granularity) | partial | mutant catalogue and gold cases; new blind runs cost agent budget and wait for the owner |

**Next, in order:** a blind agent run on a source with an API and an unstated rule (covers the "procedure only" rows), QL-020 with the same source, then a manual screen-reader pass (QL-011).

| Milestone | Deliverables | Exit evidence |
|---|---|---|
| M0 Foundation | constitution, canonical schemas, source allowlist, stable identity, state, CLI scaffold, profiles, gold fixtures | schema/identity/security tests, documented install, baseline manifest |
| M1 Generation | agent readers, claims, Epic/Feature/Story/AC/Task, dependencies, rich text, HTML/MD/JSON/CSV/XLSX, selective modes | real agent run on synthetic multi-source case, source recall and individual traceability review |
| M2 Audit & compare | independent review, INVEST, reverse coverage, gaps, conflicts, questions, profile learning, full report | mutation detection, blind comparison, per-item and per-criterion findings |
| M3 Azure | schema discovery, export, mapping, preview, approved apply, recovery, read-back | offline contract mocks, mock round-trip, idempotency and concurrent edit tests; separately authorized disposable live qualification remains NOT_RUN |
| M4 Planning | estimates, priorities, risk, capacity, iteration plans | missing-capacity refusal, dependency/capacity consistency, human review |
| M5 Evolution | ADR/diff, stable identity, lineage, reconciled updates | version-change fixture, no duplicate or destructive sync, stale approval rejected |
| M6 Ecosystem | FTD handoff, optional GitHub/Jira, agent portability, benchmark qualification | real independent agent evaluations, supported-adapter evidence, release review |

Prioritize M0–M3 for usable workflow. No release or maturity claim without exit evidence. Work in checkpoints with baseline, implementation, tests, evidence, review and explicit residual risks. Use Derivanta and Assertiva where compatible, recording actual executions; QE Engineering for strategy. CI budget policy: local qualification first, avoid unnecessary remote runs. No automatic public release or tag.

## Cross-cutting acceptance
All milestones maintain privacy, backward-compatible contracts or migration notes, documentation hyperlinks, changelog, test evidence and no fake metrics. Scope expansion requires explicit decisions. See [benchmark protocol](../benchmarks/README.md).

## Reuse and user experience checkpoints
M0: pinned upstream adoption decisions and license review, one-entrypoint intent router and canonical contract. M1: one-request end-to-end generation, default JSON + offline two-layer HTML, local Azure package contract and synthetic report tests. M2: full individual audit, not just aggregated findings; independent source review and UX tests. M3: approved CLI-friendly publication and remote read-back, manual CSV fallback with disclosed fidelity. M4–M6: incremental enhancements without increasing mandatory user interaction. See [upstream code audit](upstream-code-audit.md), [usage](usage.md), [reporting](reporting.md), [coverage crosswalk](coverage-crosswalk.md).

## Implementation directive
Execute [master directive](PBD_AGENT_LED_MASTER_DIRECTIVE.md) by checkpoint, starting at M0. See [agent-led execution](agent-led-execution.md) and [calibration](../benchmarks/calibration.md). No live tracker access during this implementation round. Generation without existing backlog is a mandatory M1 acceptance case. The original 13 gate IDs remain stable; extensions G14–G18 cover duplication, change safety, privacy, compatibility and round-trip.

## Git checkpoint policy
Every qualified checkpoint CP0–CP6 requires its own commit, push and remote verification under the owner's authorized Git identity, without AI co-author trailers or contributor entries. Use main only when permitted and consistent with CI budget; otherwise push development checkpoints and integrate into main through required checks. See [mandatory Git policy](PBD_AGENT_LED_MASTER_DIRECTIVE.md#git-checkpoint-and-authorship-policy-mandatory). No force pushes or tags/releases.

## To continue from here

State on 2026-12-27, reproducible from the repository alone.

- The work after v0.9.0 is in `main` since pull request [#11](https://github.com/Soturine/product-backlog-designer/pull/11). It has not been released: v0.9.0 is still the latest version. `pyproject.toml`, tags and releases were not changed.
- Checks run on the owner's machine, not in CI: `pytest`, `ruff check .`, `ruff format --check .`, `mypy`, `python tools/sync_skill_assets.py --check`.
- The owner decides the version (0.10.0 is proposed) and the release. #1 to #5 are closed as superseded; their items are in the table above.
- Not done, and not claimed: live trackers, a screen-reader pass by a person (QL-011), automatic discovery by Codex (QL-015), repeated agent runs with an independent reviewer.
