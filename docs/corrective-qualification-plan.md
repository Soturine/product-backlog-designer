# Corrective qualification plan

**Status:** proposed work, not implemented or qualified. Baseline: v0.9.0. This is a synthetic regression specification, not an execution report. No measurements are claimed. Reconcile each entry with the current source, qualification ledger and existing tests before changing implementation.

## Priorities and scope

P0 = integrity blocker; P1 = material reliability; P2 = robustness/UX. Preserve agent-first semantic reading, one logical reader per declared source, source-first review, typed contracts and offline/mock-only tracker boundaries. No fixed backlog counts; no requirement inference by scripts. Do not weaken gates or equate a valid artifact with a ready backlog.

| ID | Priority | Candidate work | Regression/acceptance oracle |
|---|---|---|---|
| CQ-01 | P0 | Canonical import and round-trip fidelity across compare/audit and other applicable consumers | Export and reimport a synthetic library reservation backlog; preserve stable identities, hierarchy, questions, relations, readiness, decisions, claims, findings, field provenance, criterion condition/trigger/outcome/status and unknowns. Explicitly report unsupported fields in lossy foreign formats. No silent defaults or false findings. |
| CQ-02 | P0 | Inventory/snapshot reconciliation | Every selected member has a verified original or explicit reason; extraction failure never silently removes original. Verify hashes and journal discrepancies before assigning readers. Inject copy failure and hash mismatch; neither yields a complete reading. |
| CQ-03 | P0 | Typed ambiguity, exclusion and conflict propagation | Reader notices a missing appendix and unclear cancellation cutoff; every observation receives a disposition, a question, a resolution with authority, or justified exclusion. Omitted observations fail validation; confirmed core stays distinct from uncertain boundary. |
| CQ-04 | P1 | Windows paths and atomic persistence | Deep synthetic directory and long file name on actual Windows; exercise start, submit, finalize and resume without manual junctions. Compare short-root and long-root contents. Consider short content-addressed storage with a safe original-path manifest; retain traversal/link guards. |
| CQ-05 | P1 | Aggregate independent validation errors | Payload with several independent schema and reference errors yields all actionable errors in one response, or clearly labels checks blocked by invalid prerequisites. Reject atomically; retry without state corruption. |
| CQ-06 | P1 | Claims and authority reconciliation | Current and superseded implementations of a fictional service have conflicting capabilities. Keep source role, version, locator and epistemic status through design; no absence claims from partial reading. Technical evidence informs feasibility, not new business obligations. |
| CQ-07 | P1 | Review disposition and gate semantics | A source-first reviewer flags an unsupported criterion and a missing predecessor. Confirmed material findings must be resolved, explicitly accepted with authorized rationale, or block affected readiness. Do not silently edit source or treat a review receipt as clearance. |
| CQ-08 | P1 | Verifiable acceptance and readiness | Distinguish confirmed behavior, observable proposal, unresolved acceptance oracle and question. A placeholder such as “as agreed” is not a testable outcome. Preserve independently buildable work; propagate only actual blockers. |
| CQ-09 | P1 | Dependency/planning completeness | Synthetic multi-iteration schedule with a prerequisite scheduled after its dependent; detect conflict, cycles, missing predecessor candidates and blocked work. Never infer dates, owners or capacity. |
| CQ-10 | P1 | Local tracker interchange | Exercise documented Azure DevOps JSON/CSV snapshot variants, nested field maps, parent/dependency links and unknown types using synthetic fixtures. Native importer must preserve supported semantics or explain losses. Distinguish mock round-trip from live verification. |
| CQ-11 | P1 | Large-source reading | One logical reader may delegate bounded chunks with explicit coverage, join/reconciliation and conflict accounting. Test omitted chunk, duplicate chunk, relevant skipped member and irrelevant vendor file. Review source-first independently. |
| CQ-12 | P1 | Text formats and extraction | Include CSS/SCSS, gettext PO, configuration and other detected text formats via safe bounded decoding. Native original remains accessible for unsupported formats; distinguish binary, text, unsupported and partial. |
| CQ-13 | P1 | Quality gate precision | Separate structural validity, semantic support, source completeness, build readiness and transport qualification. A question may legitimately handle an unknown requirement without proving implementation; retain existing gate semantics or version documented changes. |
| CQ-14 | P2 | Visual preflight | Detect actual PDF/document/image reader availability before assignment. Test vector-only diagrams, tables, scanned pages, unavailable renderer and permitted alternatives. Never infer full visual coverage from absence of embedded raster images. |
| CQ-15 | P2 | Observability | Timestamp each stage/attempt with monotonic durations, stage/model identity when observable, explicit unknown cost, retry reason and journal integrity. Verify resume rejects stale inputs. |
| CQ-16 | P2 | Delivery scope | Consider deployment, training, migration, rollback, monitoring and handover when sourced or explicitly requested; otherwise justified proposals or questions, never fabricate required work. |
| CQ-17 | P2 | Contracts and documentation | Document exclusion, ambiguity, evidence reuse, comparison denominator, source authority, supported imports, and failure/partial status. Link canonical owners and examples; avoid duplicate competing policy. |

## Qualification design

- Freeze a clean baseline, capture installed runtime and skill revision, reproduce each suspected defect before fixing when feasible; label unconfirmed hypotheses as such.
- Add deterministic unit, property/metamorphic, contract and integration tests for mechanics; real agent evals for reading, claim reconciliation, acceptance semantics and review. Keep oracle inaccessible to evaluated agents.
- Use clean controls (valid partial readings, valid proposed criteria, harmless decomposition differences, legitimate excluded files) and adversarial cases. Test round-trip invariance, controlled field loss and source mutations; ensure validators fail for the intended reason.
- Run independent generation arms on a wholly synthetic product brief: documentation only; same documentation plus current technical snapshot; optional separate historical snapshot arm. Freeze outputs before opening an independently authored reference backlog. Use one obligation inventory for paired comparison, multiple independent trials where budget allows, separate agent/model independence, disclose uncertainty and actual execution profile.
- Compare semantic coverage, unsupported assertions, unresolved questions, item/criterion dispositions, dependency correctness, readiness and feasibility, not raw item counts or a composite winner. Verify every published metric against receipts and denominators.
- Record exact commands, baseline/candidate identifiers, logs, gates, limitations and applicable platform results. Publish only independently authored synthetic fixtures and their actual execution artifacts; do not present this specification as completed dogfood.
- Keep current qualification ledger authoritative. Reuse existing IDs if overlapping; add new entries only for residual gaps. Update canonical schemas, migration notes, owner docs, report views and tests together.

## Proposed release sequencing

**0.9.1 candidate:** CQ-01–05, CQ-10/12 integrity-critical cases. Exit: reproduced regressions fixed, no silent loss, round-trip/property tests, native Windows/Linux and installed-artifact smoke, unchanged security boundaries.

**0.10.0 candidate:** remaining semantic/readiness, planning and observability work; version schema only as needed, backwards reader/migration tests, source-first blind agent qualification and local mock verification. Version labels are proposals, not releases. Do not tag or publish until applicable qualification passes and residual limitations are reviewed.

Related owners: [roadmap](roadmap.md), [architecture](architecture.md), [quality gates](quality-gates.md), [planning](planning-engineering.md), [agent execution](agent-led-execution.md), [Azure](azure.md), [security](security.md), [qualification ledger](../benchmarks/qualification-ledger.json).

## Additional contract and qualification cases

These are refinements of the CQ work, not independent claims of newly discovered bugs. Reproduce them using standalone synthetic material.

| Case | Owner | Acceptance |
|---|---|---|
| CQ-X01 | CQ-04/17 | Clean Windows installation, missing runtime/skill diagnostics, documented supported junction/symlink alternatives and cleanup; prove discovery and native invocation separately. No privilege escalation by default. |
| CQ-X02 | CQ-03/17 | Document and test `stale_scope`: out-of-scope obligations remain traceable as exclusions, not active item claims. An epic may describe the exclusion without scheduling it. |
| CQ-X03 | CQ-10 | Directly accept supported local Azure exports with `workItems` or `value` envelopes, WIQL/batch variants and normalized snapshots as baselines; validate supplied or inferred org/project metadata, refuse ambiguity, and retain unknown fields/provenance. |
| CQ-X04 | CQ-10/13 | Permit verified offline discovered-profile evidence at the correct pipeline stage if supported; incomplete process/field metadata stays unknown/BLOCKED. No live tracker action. |
| CQ-X05 | CQ-17 | Reuse identical-digest ledgers only under compatible scope, reader contract, extraction/version and authority. Distinguish reuse from new independent review; stale input invalidates downstream work. |
| CQ-X06 | CQ-11/12/14 | Unify inventory, extraction and privacy text classification (including .less); test native-only reading, selective relevance, omission and fallback limits. Privacy scan is a bounded signal, not authorization or proof that material is safe to disclose. |
| CQ-X07 | CQ-06/08 | Verify proposed library, authentication configuration and test pattern against the current target, dependency manifests and actual reachable implementation. Unknown availability becomes a question; don't infer from historical code alone. |
| CQ-X08 | CQ-07/13 | Expose reviewer identities as attested/self-reported unless independently verified; distinguish review completion from coverage and build clearance. Preserve positive controls for locator validation, scope checks, trace reciprocity, readiness and no invented estimates. |
| CQ-X09 | CQ-15 | Test interrupted agent/session, resume with explicit stage checkpoints, host rate limits, repeated submission, and missing timing/token metadata. Record wall-clock vs active time only if observed. |
| CQ-X10 | CQ-01/13 | Compare native and imported evidence with explicit field-loss manifests and comparison limitations. Check report HTML/CSV/XLSX/Mermaid projections and accessibility on synthetic content; output existence alone is not visual or semantic qualification. |
| CQ-X11 | CQ-06/16 | Compare a reference backlog with independently supplied later decisions; distinguish unsupported claims, missing sources, confirmed contradictions and valid decomposition differences. Include nonblocking clarification controls to avoid overblocking. |

Qualification coverage ledger must distinguish reproduced defect, existing behavior/positive control, host or infrastructure constraint, semantic-agent error, source ambiguity, target-application issue and experiment-design limitation. Map each case to existing qualification IDs/tests; do not count overlapping cases twice. For additional modes (audit/refine/plan/evolve/clarify/check/profile/handoff and mock publish), record actual exercise status separately rather than treating one generation as universal qualification.
