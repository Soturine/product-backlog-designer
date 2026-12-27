# Research references and adoption decisions

Reviewed 2026-11-24. These are references for original PBD guidance, not copied implementations or claims of standards compliance. Market tools are covered in [market research](market-research.md).

| Source | Design application |
|---|---|
| [Bill Wake, user stories and SMART tasks](https://xp123.com/user-stories/) and [Agile Alliance INVEST](https://agilealliance.org/glossary/invest/) | story quality, task decomposition; not a score or fixed sizing rule |
| [Agile Alliance Three Cs](https://agilealliance.org/glossary/three-cs/) | conversation and confirmation; record questions rather than invent outcomes |
| [Scrum Guide](https://scrumguides.org/scrum-guide.html) | progressive refinement, developer sizing, DoD and roles; no required story syntax |
| [Humanizing Work story splitting](https://www.humanizingwork.com/the-humanizing-work-guide-to-splitting-user-stories/) | vertical slices and adaptive splitting |
| [Agile Alliance story mapping](https://agilealliance.org/glossary/story-mapping/) | journey backbone and usable release slices |
| [Lucassen et al., Improving agile requirements: the Quality User Story framework and tool](https://doi.org/10.1007/s00766-016-0250-x) | QUS/AQUSA; hybrid review; measure false positives and negatives rather than treating lexical heuristics as proof |
| [Cucumber Example Mapping](https://cucumber.io/docs/bdd/example-mapping/) | story/rule/example/question separation |
| [Cucumber Gherkin reference](https://cucumber.io/docs/gherkin/reference/) and [better Gherkin](https://cucumber.io/docs/bdd/better-gherkin/) | context/event/outcome, domain-level examples |
| [Alistair Mavin, EARS](https://alistairmavin.com/ears/) | structured requirement patterns, optional format |
| [NASA requirement-writing checklist](https://www.nasa.gov/reference/appendix-c-how-to-write-a-good-requirement/) | clear verifiable constraints; adapt to context rather than applying aerospace policy wholesale |
| [IREB glossary](https://cpre.ireb.org/en/downloads-and-resources/glossary) | requirements vocabulary and validation vs verification |
| [Microsoft Azure Boards backlog](https://learn.microsoft.com/en-us/azure/devops/boards/backlogs/create-your-backlog?view=azure-devops) and [processes](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/guidance/choose-process?view=azure-devops) | native acceptance fields, process-specific types and rules |
| [Brazilian Digital Government User Story](https://www.gov.br/governodigital/pt-br/estrategias-e-governanca-digital/startupgovbr/guia-gps/pages/5-saiba-mais/praticas-de-engenharia-de-software/user-story/) | pt-BR terminology and INVEST |

No benchmark executed in this research round. Standards ISO/IEC/IEEE 29148 and ISO/IEC 25010 are conceptual references, not claimed conformance. Validate licensing before reuse of external code or text.

## Round of 2026-12-27

Read from the projects' own repositories on that date. Nothing was copied or installed.

| Project (version, licence) | Question | Decision |
|---|---|---|
| [OpenSpec](https://github.com/Fission-AI/OpenSpec/blob/main/docs/concepts.md) (v2.4.2, MIT) | Is a change better kept as a delta against the approved text? | **Already the design.** `pbd evolve` changes only what a decision touches and keeps the approved backlog and its history. Its folder layout is not required. |
| [Spec Kit](https://github.com/github/spec-kit/blob/main/docs/cheat-sheet.md) (v1.5.1, MIT) | Should PBD run a loop that checks code against the plan? | **REJECT.** PBD does not judge the implementation. Tasks and ticked checklists are never proof that a requirement is met. |
| [PM Skills](https://github.com/phuryn/pm-skills/tree/main/pm-product-discovery) (v2.3.0, MIT) | Add discovery (interviews, assumptions, experiments)? | **REJECT for now.** PBD starts from sources and does not invent demand (PBD-E06 in the [roadmap](roadmap.md)). Discovery results can be given to it as a source. |
| [StrictDoc](https://github.com/strictdoc-project/strictdoc) (0.33.1) | Import or export its format? | **REJECT for now.** Trace is already in the JSON and the report, and nobody has asked for it. |
| [Agent Skills specification](https://github.com/agentskills/agentskills/blob/main/docs/specification.mdx) (Apache-2.0) | Does `SKILL.md` follow it? | **ADOPT.** Short entry file, details in separate files. |
