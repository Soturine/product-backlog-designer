# Acceptance criteria engineering

Status: normative design guidance; automated implementation pending.

## Contract
A criterion states an externally observable behavior or evidence-based quality constraint for acceptance of a work item. It is not a development activity, a test execution result, or a team-wide Definition of Done. Use a stable criterion ID, parent Story ID, claim IDs, source locators, condition/trigger/outcome, style, status, and rationale. Keep native Azure acceptance field separate from description. Do not invent threshold, error text, data rule or integration behavior. Unknown outcome becomes a question, not a passing criterion.

## Generation workflow
- Review each atomic obligation, actor, precondition, event, business rule, state, data and expected effect.
- Use Example Mapping to separate story, rules, concrete examples and unresolved questions. For each rule identify representative outcomes and exceptions when supported.
- Choose simple bullet criteria for straightforward behavior, native HTML tables with stable ID, acceptance condition and expected result for structured review, Given/When/Then for context-sensitive behavior, decision tables for meaningful combinations, state transitions for lifecycle rules, and EARS for structured requirements. These are not mandatory interchangeable formats.
- Assess relevant partitions: valid/invalid inputs, required/optional values, min/max/equality, permission, state, integration failure/retry, persistence, consistency, concurrency, recovery, accessibility, security and performance. Consider applicability, evidence and risk; mark unsupported cases as proposed or questions. Do not generate all combinations mechanically.
- Check independent reviewer coverage against authority, not just generated criteria. Trace missing, partial, conflicting, unsupported and covered behavior. Retain criterion IDs across wording changes.
- Write clear expected outcome, including forbidden side effects where warranted; avoid vague terms, subjective adjectives, ambiguous pronouns, undefined units, hidden conjunctions, unbounded 'etc.' or unexplained thresholds. Flag ambiguous language for review, not automatic rejection.

## When the sources describe an API, a service or an event
Use this section only when a selected source talks about one. Nothing here is a checklist to fill in: what the sources do not say becomes a question, or a `proposed` criterion with a rationale.

- **Name who depends on it.** Consumers, the actor allowed to act, and whose data it is ("only a librarian cancels someone else's reservation"). Reaching a page or an endpoint does not prove that the person can get there from the required menu, nor that they are allowed to.
- **Accept the effect, not the answer.** "The order is cancelled and its items return to stock" is a criterion. "Returns 200" is not, unless the contract is the requirement. State what must remain true afterwards, and what must not happen.
- **Look for the rules that sources tend to leave out:** the same request twice, two requests at once, a late or repeated event, a partial failure, a page beyond the last one. Each one the sources do not settle is a question about the business rule.
- **Never invent** a path, a status code, a role, a limit, a time-out or a tool. An example in an OpenAPI file, or what the code does today, is evidence of the contract or of the implementation. It is not a business rule by itself; when it contradicts the approved requirement, record the conflict.
- **Keep three things apart:** the business criterion (what the user gets), the task (how the team delivers it) and the technical check (how it is verified: contract, compatibility, load). A passing check is not acceptance.
- **Quote the contract.** Operation names and contract IDs go in the quote and the locator of the claim, so the hand-off to test design carries them with the revision of the source.
- **When a contract changes,** use `pbd evolve`: show which consumers, criteria and tasks the change reaches, keep the IDs and what people edited, and ask about the version that is being replaced. Nothing is deleted.

## Delivery work
Data migration, going back to the previous version, monitoring, training, documentation and handover become tasks only when a source asks for them or when leaving them out would break something a source states; the second case is `proposed` and says what would break. Do not add the same list to every backlog.

## Styles
Bullet: “When a member attempts to reserve an unavailable title, the system rejects the request without creating a reservation.”
Gherkin: Given a title has no available copies / When a member requests a reservation / Then no reservation is created. Prefer domain language, not button clicks or implementation details unless UI behavior itself is required. Scenario Outline with examples for meaningful data partitions; one behavior per scenario where practical.
EARS patterns: ubiquitous (always), event-driven (when event), state-driven (while condition), unwanted behavior (if condition then response), optional-feature (where feature is present), combinations where necessary. EARS constrains requirement language; it is not a substitute for examples, tests or business decisions.

## Review rubric
For every criterion record: source support, testability, specificity, scope, consistency, coverage, nonredundancy, outcome observability, ambiguity, and applicable error/edge behavior. Distinguish confirmed, inferred proposal, blocked, out-of-scope. A criterion referencing another story must have a resolvable link. An unverified assumption cannot be silently accepted. A passing schema or valid Gherkin is insufficient for semantic quality.

## Example (fictional)
Source R1: available title can be reserved; R2: unavailable title cannot be reserved; R3: success appears in the member's reservations.
- AC1/R1: request for available title creates a reservation.
- AC2/R2: unavailable title request creates no reservation.
- AC3/R3: created reservation appears in the member list.
Question: how long is a reservation held? No duration specified; do not invent it.
Poor criterion: “Reservation works quickly with no bugs.” Missing measurable conditions, expected behavior and authority.
Task: implement availability check. Test Case: concrete inputs, preconditions, steps, expected results. DoD: team-wide quality policy. Different artifacts.

See [story engineering](story-engineering.md), [gates](quality-gates.md), [sources](research-references.md).

See [criteria fidelity and counting](evidence-and-backlog-health.md#criteria-fidelity). Render the same canonical meaning across tables, lists and Gherkin, without inventing conditions or treating a header as a criterion.
