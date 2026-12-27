# Interoperability fixture: Ferramentoteca

Real outputs of one run of the three skills on a synthetic project (a neighbourhood tool library), 2026-12-27:

- `ftd-handoff.json`: written by `pbd handoff ftd` (handoff 1.2).
- `ftd-test-cases.json`: written by Functional Test Designer from that handoff. Only the fields that PBD reads are kept (IDs, titles, statuses and seed dispositions).
- `observation-*.json`: written by `fte.py observe` after a run against a build that still had the old limit, and accepted by FTD.

`tests/pipeline/test_ftd_map.py` reads them, so a change in the contract breaks a test here. The project, the app and the other results are in Functional Test Executor, `qualification/interop/ferramentoteca`. Regenerate the files with the tools; do not edit them by hand.
