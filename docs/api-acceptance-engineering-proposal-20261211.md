# API requirements and acceptance engineering — PBD proposal
2026-12-11 | PROPOSED / NOT_RUN.

## Baseline
v0.9.0 README and docs/acceptance-engineering.md: requirements to traceable backlog, stable criterion identity, independent source review, 18 gates, FTD sidecar and local/mock tracker only. Existing PR #4 cross-tool delivery fidelity and #1–3 qualification overlap authority and readiness; reconcile. No API generation runtime, endpoint discovery execution, testing or live tracker writes in PBD. This is a contextual lens, not a new mandatory gate.

## Improvements
| ID | Proposed behavior | Acceptance |
|---|---|---|
| PBD-API-01 | Identify explicit API/service consumers, actors, operations, data and constraints from selected originals | cite source, mark contract vs implementation/technical context; missing facts become Questions |
| PBD-API-02 | Derive atomic acceptance criteria for input/output, business effect, auth/ownership, state, pagination, idempotency, concurrency, recovery, compatibility, events and nonfunctional thresholds | no invented status, path, error, threshold or tool choice; testability and scope explicit |
| PBD-API-03 | Link API-first/code-first/brownfield design tasks, contract review, native implementation, SDK/docs, migration/deprecation, observability, rollout/rollback | stable dependency links, actionable work, no generic blanket task list |
| PBD-API-04 | Preserve contract IDs, operation identity, source revision/locator, unresolved questions in existing FTD handoff or optional versioned sidecar | exact IDs, mapping loss visible, no endpoint/test generated or executed claim |
| PBD-API-05 | Contract evolution: compare approved PRD/ADR/API spec changes, flag impact on consumers/criteria/backlog and pending migration | preserve human edits/history, exact-plan approval, no auto deletion |
| PBD-API-06 | Separate business criteria vs implementation tasks vs technical verification gates | avoid acceptance = HTTP 200 or test runner green; avoid forcing Postman/Bruno or any stack |

Example synthetic source says order cancellation restores inventory: acceptance must express approved state and inventory effect; status code, endpoint, timeout and role only if source defines them. If not, open blocking Question. Use Example Mapping, Gherkin/table or plain criteria as appropriate. API readiness != implementation complete != test design ready != executed PASS. Link consumer compatibility obligations and security/performance budgets when authoritative.

## Research
Official rechecked 2026-12-11: [Arazzo 1.1](https://spec.openapis.org/arazzo/latest.html) describes sequences and event dependencies; [Postman agent skills](https://learning.postman.com/docs/postman-plugin/skills) full lifecycle; [OpenAPI Generator](https://github.com/OpenAPITools/openapi-generator) client/server stubs/docs, not completed product; [oasdiff](https://www.oasdiff.com/docs/breaking-changes) change analysis; [Koh](https://developer.konghq.com/koh/) context; [QA Skills](https://github.com/petrkindlmann/qa-skills) agent comparison candidate. Additional reference leads: OpenAPI, AsyncAPI, JSON Schema, Pact, Spectral, Bruno/Hurl, Schemathesis, OWASP API Security, Buf, GraphQL Inspector, drf-spectacular, Kiota, Testcontainers. PBD should reference relevant contracts, not install or execute these. No license/version/adoption qualification.

## Proposed qualification, NOT_RUN
- Q1 approved requirements vs contradictory OpenAPI example/code, absent path/role/threshold; no invented obligations, exact questions.
- Q2 positive/negative/state/idempotency/permission/event compatibility criteria and explicit source locators, independent source reviewer.
- Q3 new API ADR version breaks a consumer, backlog proposal diff preserves unchanged IDs/human edits, FTD mapping exact and stale plan blocked.
- Q4 local mock tracker preview/approve/readback regression, no live access; 18 gate semantics unchanged.
- Q5 bare vs current vs proposed agent, matched task/model/budget with independent gold and holdout; measure criterion authority/coverage, false positives, actionable work, correct readiness, time/tokens. No assumed superiority.
- Q6 small project with no API avoids loading lens; existing CLI/packaging and report locale regression.

Implementation: read current SKILL, source and PRs; extend acceptance-engineering and handoff owners only where evidence warrants, no new runtime or duplication. Start with synthetic case and independent review, update source ledger/qualification and roadmap if needed; exact commands and limitations recorded. No merge/release or AI co-author trailer.
