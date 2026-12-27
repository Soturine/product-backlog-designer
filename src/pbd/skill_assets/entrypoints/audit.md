# /pbd-audit

Audit an existing backlog against the selected authorities. Follow [SKILL](../SKILL.md), [orchestrator procedure](../procedures/orchestrator.md) and [reviewer procedure](../procedures/reviewer.md).

Inputs: functional authority (and optional technical/decision sources) as `--source`, and the existing backlog as a **local file** in the workspace: a PBD `backlog.json`, a `pbd.import` JSON (`{"kind": "pbd.import", "items": [{"id", "type", "title", "parent", "description", "acceptance_criteria", "fields"}]}`) a local Azure DevOps export (REST page with `value`, or `pbd.azure-snapshot`), or a CSV with `id,type,title,parent[,description,acceptance_criteria,...]` (comma, semicolon or tab; query exports with one title column per level work). Never fetch a backlog from a tracker.

```text
pbd start --mode audit --baseline backlog.csv [--type-map map.json] --workspace <root> --source "prd.md=functional" --out <artifact-root>
```
- Unknown work-item types refuse the run unless `--type-map` maps them (`{"Initiative": "epic"}`); nothing is guessed.
- The baseline is imported verbatim (`stages/baseline.json`): raw description and acceptance text, native IDs, field values as `proposed`. Acceptance HTML lists, tables, Gherkin scenarios and lines become individual criteria. A PBD `backlog.json` keeps its IDs, structured criteria, questions, relations, decisions and readiness; claim traces are not carried, because the audit traces again. `not_carried` lists everything the draft cannot hold: tell the user when it matters.
- Reading and claims run as in generation. Accepting the claims compiles the baseline as the design stage; there is no design submission.
- The independent reviewer audits every source obligation, item and criterion of the baseline (keys come from the work order, e.g. `I101`, `I101.AC2`). Gaps, divergences, superseded behavior still required and unsupported items are findings with expected/actual/why/impact/recommendation. Do not silently correct the baseline: audit is read-only.
- `pbd finalize` computes gates over the baseline as it is; failing gates are the audit result, not a pipeline error.
- Imported work carries no claim references, so supersession in a baseline is seen by the reviewer: record it as a finding with `gate: G15`; a confirmed G15 finding makes G15 FAIL.
