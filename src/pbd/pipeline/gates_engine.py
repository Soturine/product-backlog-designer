"""Compute G01-G18 for a run from recorded evidence.

Deterministic results come from ``checks`` (written to ``output/checks.json`` during the checks
stage); semantic results come from the independent review (``stages/review.json``). Every PASS
cites those artifacts with run, stage and digest so ``verify_gate_report`` can re-derive them.
Anything without evidence is NOT_RUN, BLOCKED or NOT_APPLICABLE with a reason, never PASS.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

from pbd import SCHEMA_VERSION, __version__
from pbd.pipeline.run import Run
from pbd.validation.gates import GATES

CHECKS = "output/checks.json"
REVIEW = "stages/review.json"
INVENTORY = "sources/inventory.json"
_BREAKDOWN = {
    "COVERED": "covered",
    "PARTIALLY_COVERED": "partially_covered",
    "NOT_COVERED": "not_covered",
    "QUESTION_REQUIRED": "question_required",
    "CONFLICTING": "conflicting",
    "BLOCKED": "blocked",
    "OUT_OF_SCOPE": "out_of_scope",
    "SUPERSEDED": "superseded",
    "DEFERRED": "deferred",
}


_SERIOUS = {"critical", "high"}
_HANDLED = {"G15"}  # judged with its own evidence, whatever the severity


def _fail(results: dict[str, dict[str, Any]], gid: str, reason: str, evidence: dict[str, Any]) -> None:
    entry = results[gid]
    if entry["status"] == "FAIL":
        entry["reason"] += f"; {reason}"
    else:
        entry.update(status="FAIL", reason=reason)
    if evidence not in entry["evidence"]:
        entry["evidence"].append(evidence)


def _apply_failed_items(
    results: dict[str, dict[str, Any]],
    items: dict[str, dict[str, Any]],
    rev_items: dict[str, dict[str, Any]],
    evidence: dict[str, Any],
) -> None:
    """Stories are judged in G05; any other item the reviewer failed also counts against quality."""
    failed = [k for k, i in items.items() if rev_items.get(k, {}).get("verdict") == "fail"]
    tasks = [k for k in failed if items[k]["type"] == "task"]
    others = [k for k in failed if items[k]["type"] not in ("task", "story")]
    if tasks:
        _fail(results, "G07", f"tasks failing review: {tasks}", evidence)
    if others:
        _fail(results, "G05", f"work items failing review: {others}", evidence)


def _apply_findings(
    results: dict[str, dict[str, Any]], review: dict[str, Any], evidence: dict[str, Any]
) -> None:
    """A gate never passes over a confirmed serious finding that names it (CQ-07)."""
    minor: Counter[str] = Counter()
    for f in review.get("findings") or []:
        gid = f.get("gate")
        if gid not in results or gid in _HANDLED or f.get("review_status", "confirmed") != "confirmed":
            continue
        if f["severity"] in _SERIOUS:
            _fail(
                results,
                gid,
                f"reviewer ({f['severity']}): {f['actual']} (expected: {f['expected']})",
                evidence,
            )
        else:
            minor[gid] += 1
    for gid, n in minor.items():
        results[gid]["reason"] += f"; {n} confirmed minor finding{'s' if n > 1 else ''} recorded"


class _Case:
    """What every gate needs, read once from the run."""

    def __init__(
        self, run: Run, backlog: dict[str, Any], review: dict[str, Any], checks: dict[str, Any]
    ) -> None:
        self.run, self.backlog, self.review, self.checks = run, backlog, review, checks
        self.request = run.request()
        self.levels = set(self.request["levels"])
        self.det = run.evidence("deterministic_check", CHECKS, "checks", "runtime deterministic checks")
        self.rev = run.evidence("review", REVIEW, "independent_review", "independent source-first review")
        self.keys: dict[str, str] = backlog.get("keys", {})
        self.items = {self.keys.get(i["id"], i["id"]): i for i in backlog["items"]}
        self.stories = [k for k, i in self.items.items() if i["type"] == "story"]
        self.rev_items = {e["key"]: e for e in review.get("items", [])}
        self.rev_crits = {e["key"]: e for e in review.get("criteria", [])}
        self.obligations = review.get("independent_obligations", [])
        self.separate = review["reviewer"]["independence"] == "separate_agent"
        judged = {**self.rev_items, **self.rev_crits}
        self.unsupported = [k for k, e in judged.items() if e["source_support"] == "unsupported"]
        self.results: dict[str, dict[str, Any]] = {}

    def put(
        self,
        gid: str,
        status: str,
        reason: str,
        evidence: list[dict[str, Any]] | None = None,
        denominator: dict[str, Any] | None = None,
    ) -> None:
        entry: dict[str, Any] = {
            "id": gid,
            "status": status,
            "scope": next(g.name for g in GATES if g.id == gid),
            "validator_version": __version__,
            "reason": reason,
            "evidence": evidence or [],
        }
        if denominator:
            entry["denominator"] = denominator
        self.results[gid] = entry


def _g01(c: _Case) -> None:
    """Source integrity."""
    run, checks, det, rev = c.run, c.checks, c.det, c.rev
    g01 = checks["G01"]
    den01 = {
        "examined": g01["members_read"],
        "total": g01["members_total"],
        "provenance": "independent_inventory",
        "inventory_ref": INVENTORY,
        "inventory_digest": run.artifact_digest(INVENTORY),
        "reading_complete": g01["reading_complete"],
        "breakdown": {
            "covered": g01["members_read"],
            "partially_covered": g01["members_partial"],
            "blocked": g01["members_total"] - g01["members_read"] - g01["members_partial"],
        },
    }
    if g01["reading_complete"]:
        excluded = len(g01.get("excluded_by_policy") or [])
        how = ", ".join(f"{k}: {v}" for k, v in g01.get("reading_methods", {}).items())
        c.put(
            "G01",
            "PASS",
            "every inventoried member was read and re-read by the reviewer"
            + (f" (reading methods: {how})" if how else "")
            + (f"; {excluded} excluded by policy, listed as omissions" if excluded else ""),
            [det, rev],
            den01,
        )
    else:
        c.put("G01", "BLOCKED", "incomplete reading: " + "; ".join(g01["unread"]), [det, rev], den01)


def _g02(c: _Case) -> None:
    """Requirements coverage, over the inventory of the independent reviewer."""
    run, checks, det, rev, obligations = c.run, c.checks, c.det, c.rev, c.obligations
    counts = Counter(_BREAKDOWN[o["disposition"]] for o in obligations)
    den02 = {
        "examined": len(obligations),
        "total": len(obligations),
        "provenance": "independent_inventory",
        "inventory_ref": REVIEW,
        "inventory_digest": run.artifact_digest(REVIEW),
        "reading_complete": checks["G01"]["reading_complete"],
        "breakdown": dict(sorted(counts.items())),
    }
    if counts["not_covered"] or counts["partially_covered"]:
        c.put("G02", "FAIL", f"coverage gaps in independent inventory: {dict(counts)}", [det, rev], den02)
    elif counts["blocked"] or not checks["G01"]["reading_complete"]:
        c.put(
            "G02",
            "BLOCKED",
            "coverage cannot be certified: incomplete reading or blocked obligations",
            [det, rev],
            den02,
        )
    else:
        c.put(
            "G02",
            "PASS",
            f"{len(obligations)} independent obligations dispositioned without gaps",
            [det, rev],
            den02,
        )


def _g03(c: _Case) -> None:
    """Hierarchy."""
    checks, det = c.checks, c.det
    c.put(
        "G03",
        "PASS" if not checks["G03"] else "FAIL",
        "hierarchy invariants hold" if not checks["G03"] else "; ".join(checks["G03"][:5]),
        [det],
    )


def _g04(c: _Case) -> None:
    """Traceability: deterministic reciprocity and the reverse trace of the reviewer."""
    checks, det, rev, unsupported = c.checks, c.det, c.rev, c.unsupported
    if checks["G04"] or unsupported:
        c.put(
            "G04",
            "FAIL",
            "; ".join([*checks["G04"][:5], f"unsupported by sources: {unsupported}"]),
            [det, rev],
        )
    else:
        c.put("G04", "PASS", "every item and criterion traces to claims or a justified proposal", [det, rev])


def _g05(c: _Case) -> None:
    """Story quality."""
    levels, rev, stories, rev_items = c.levels, c.rev, c.stories, c.rev_items
    if "stories" in levels and stories:
        failed = [k for k in stories if rev_items.get(k, {}).get("verdict") == "fail"]
        c.put(
            "G05",
            "FAIL" if failed else "PASS",
            f"stories failing review: {failed}" if failed else f"{len(stories)} stories reviewed with INVEST",
            [rev],
        )
    else:
        c.put("G05", "NOT_APPLICABLE", "no stories in the requested levels")


def _g06(c: _Case) -> None:
    """Acceptance criteria."""
    checks, levels, det, rev, rev_crits = c.checks, c.levels, c.det, c.rev, c.rev_crits
    if "acceptance" in levels:
        failed = [k for k, e in rev_crits.items() if e["verdict"] == "fail"]
        missing = checks["G06_stories_without_criteria"]
        if failed or missing:
            c.put(
                "G06",
                "FAIL",
                f"criteria failing review: {failed}; functional stories without criteria: {missing}",
                [det, rev],
            )
        else:
            waiting = checks.get("G06_stories_waiting_for_an_answer") or []
            later = f"; written after the open question is answered: {waiting}" if waiting else ""
            c.put("G06", "PASS", f"{len(rev_crits)} criteria reviewed individually{later}", [det, rev])
    else:
        c.put("G06", "NOT_APPLICABLE", "acceptance criteria not requested")


def _g07(c: _Case) -> None:
    """Task sufficiency."""
    levels, rev, stories, rev_items = c.levels, c.rev, c.stories, c.rev_items
    if "tasks" in levels and stories:
        insufficient = [k for k in stories if rev_items.get(k, {}).get("task_sufficiency") == "insufficient"]
        unknown = [
            k
            for k in stories
            if rev_items.get(k, {}).get("task_sufficiency")
            not in ("sufficient", "insufficient", "not_applicable")
        ]
        if insufficient:
            c.put("G07", "FAIL", f"stories with insufficient tasks: {insufficient}", [rev])
        elif unknown:
            c.put("G07", "NOT_RUN", f"task sufficiency not reviewed for {unknown}")
        else:
            c.put("G07", "PASS", "task sufficiency reviewed per story", [rev])
    else:
        c.put("G07", "NOT_APPLICABLE", "tasks not requested")


def _g08(c: _Case) -> None:
    """Dependencies and blockers. Readiness (schema 1.2.0) is judged by the designer, checked for
    contradictions by the runtime and agreed or disputed by the reviewer (QL-019)."""
    backlog, review, checks, levels, det, rev, keys, rev_items = (
        c.backlog,
        c.review,
        c.checks,
        c.levels,
        c.det,
        c.rev,
        c.keys,
        c.rev_items,
    )
    buildable = [i for i in backlog["items"] if i["type"] not in ("epic", "feature")]
    assessed = [i for i in buildable if i.get("readiness")]
    readiness = Counter((i.get("readiness") or {}).get("status", "unassessed") for i in buildable)
    disputes = [k for k, e in rev_items.items() if e.get("readiness_check") == "dispute"]
    unchecked = [
        keys.get(i["id"], i["id"])
        for i in assessed
        if rev_items.get(keys.get(i["id"], i["id"]), {}).get("readiness_check") not in ("agree", "dispute")
    ]
    summary = "readiness " + ", ".join(f"{k}: {v}" for k, v in sorted(readiness.items()))
    if "dependencies" in levels or assessed:
        if checks["G08"] or disputes:
            c.put(
                "G08",
                "FAIL",
                "; ".join(
                    [*checks["G08"], *([f"reviewer disputes readiness of {disputes}"] if disputes else [])]
                ),
                [det, rev],
            )
        elif "dependencies" in levels and review.get("dependencies_reviewed") is not True:
            c.put("G08", "NOT_RUN", "relations not confirmed by the reviewer")
        elif unchecked:
            c.put("G08", "NOT_RUN", f"declared readiness not checked by the reviewer for {unchecked}")
        else:
            what = (
                f"{len(backlog['relations'])} relations valid and reviewed"
                if "dependencies" in levels
                else ""
            )
            if assessed:
                what = "; ".join(filter(None, [what, f"{summary} (agreed by the reviewer)"]))
            c.put("G08", "PASS", what, [det, rev])
    else:
        c.put("G08", "NOT_APPLICABLE", "dependencies not requested and no readiness declared")


def _g09(c: _Case) -> None:
    """Scope."""
    review, rev, unsupported = c.review, c.rev, c.unsupported
    scope_issues = [
        f["affects"]
        for f in review.get("findings", [])
        if f["classification"] == "unsupported_assumption"
        and f.get("review_status", "confirmed") == "confirmed"
    ]
    if unsupported or scope_issues:
        c.put(
            "G09", "FAIL", f"unsupported scope: {unsupported + [a for s in scope_issues for a in s]}", [rev]
        )
    else:
        c.put("G09", "PASS", "no unsupported scope; exclusions and conflicts recorded", [rev])


def _g10_g12(c: _Case) -> None:
    """Planning, consistency of the exports and publication."""
    checks, det = c.checks, c.det
    c.put(
        "G10",
        "NOT_APPLICABLE",
        "no sprint planning requested; generated fields contain no assignments, dates or "
        "completed work (enforced at design submission)",
    )
    c.put(
        "G11",
        "PASS" if not checks["G11"] else "FAIL",
        "exports deterministic and consistent across formats"
        if not checks["G11"]
        else "; ".join(checks["G11"]),
        [det],
    )
    c.put(
        "G12",
        "NOT_APPLICABLE",
        "no publication requested; a local package is not an authorization to publish",
    )


def _g13(c: _Case) -> None:
    """Independence of the review."""
    backlog, checks, det, rev, items, rev_items, rev_crits, obligations, separate = (
        c.backlog,
        c.checks,
        c.det,
        c.rev,
        c.items,
        c.rev_items,
        c.rev_crits,
        c.obligations,
        c.separate,
    )
    total = len(rev_items) + len(rev_crits)
    if not separate:
        c.put(
            "G13",
            "BLOCKED",
            "review ran as a sequential role of the same agent (reduced independence)",
            [rev],
        )
    elif total != len(items) + len(backlog["criteria"]) or not obligations:
        c.put("G13", "FAIL", "review does not cover every item and criterion", [rev])
    elif checks["G13"]:
        c.put("G13", "FAIL", "; ".join(checks["G13"]), [det, rev])
    else:
        c.put(
            "G13",
            "PASS",
            f"reviewer distinct from every reader, orchestrator and designer; own verified-quote inventory "
            f"({len(obligations)} obligations) cites every source that yielded obligations; judged {total} "
            "items/criteria. Agent identities are self-reported by the host.",
            [det, rev],
        )


def _g14(c: _Case) -> None:
    """Duplication."""
    review, rev = c.review, c.rev
    dups = [d for d in review.get("duplicates", []) if d["assessment"] == "duplicate"]
    c.put(
        "G14",
        "FAIL" if dups else "PASS",
        f"confirmed duplicates: {[d.get('items') for d in dups]}"
        if dups
        else "duplicate candidates assessed",
        [rev],
    )


def _g15(c: _Case) -> None:
    """Change safety."""
    backlog, review, checks, det, rev = c.backlog, c.review, c.checks, c.det, c.rev
    change_findings = [
        f
        for f in review.get("findings") or []
        if f.get("gate") == "G15" and f.get("review_status", "confirmed") == "confirmed"
    ]
    imported = any(i.get("origin") == "imported" and not i.get("claim_refs") for i in backlog["items"])
    if backlog.get("decisions") or change_findings:
        problems = checks["G15"] + [
            f"reviewer: {f['actual']} (expected: {f['expected']})" for f in change_findings
        ]
        reason = "superseded claims not used by active work"
        if imported and not problems:
            # imported work carries no claim trace: only the reviewer's reading can see supersession
            reason += "; imported work is assessed by the independent reviewer only (no claim trace)"
        c.put(
            "G15",
            "PASS" if not problems else "FAIL",
            reason if not problems else "; ".join(problems),
            [det, rev],
        )
    else:
        c.put("G15", "NOT_APPLICABLE", "no decisions or prior versions in this run")


def _g16_g18(c: _Case) -> None:
    """Privacy, target compatibility and round trip."""
    checks, request, det = c.checks, c.request, c.det
    c.put(
        "G16",
        "PASS" if not checks["G16"] else "FAIL",
        "outputs privacy-clean; run made zero remote calls"
        if not checks["G16"]
        else "; ".join(checks["G16"]),
        [det],
    )
    if "azure" in request["formats"]:
        c.put(
            "G17",
            "BLOCKED",
            "target compatibility needs a discovered or mock target schema; only unverified "
            f"default profile {request['profile']} was used"
            + (f" ({'; '.join(checks['G17'])})" if checks["G17"] else ""),
        )
    else:
        c.put("G17", "NOT_APPLICABLE", "no target package requested")
    c.put(
        "G18",
        "NOT_RUN",
        "no live round-trip: nothing was published from this run; a mock round-trip "
        "(pbd azure apply/verify) never counts as live; live qualification requires separate authorization",
    )


_GATES = (_g01, _g02, _g03, _g04, _g05, _g06, _g07, _g08, _g09, _g10_g12, _g13, _g14, _g15, _g16_g18)


def compute_gates(
    run: Run, backlog: dict[str, Any], review: dict[str, Any], checks: dict[str, Any]
) -> dict[str, Any]:
    c = _Case(run, backlog, review, checks)
    for judge in _GATES:
        judge(c)
    _apply_failed_items(c.results, c.items, c.rev_items, c.rev)
    _apply_findings(c.results, review, c.rev)
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "pbd.gate-report",
        "run_id": run.run_id,
        "gates": [c.results[g.id] for g in GATES],
    }
