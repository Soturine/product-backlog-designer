"""Selective local refinement of a canonical backlog: propose → review diff → approve → apply.

An agent (or a person) writes a refinement proposal with targeted changes. ``plan`` validates every
change against the base backlog, renders before/after per change and a digest-bound plan. ``apply``
applies only the changes the owner approved, and only if the base backlog and the plan are
byte-for-byte the ones that were reviewed. Nothing is ever deleted: an obsolete criterion becomes
``superseded``/``out_of_scope`` with a rationale; items cannot be removed by refinement. Changed
items return to ``draft`` because the previous review and gates no longer describe them.
No tracker is touched.
"""

from __future__ import annotations

import copy
from typing import Any

from pbd.core.canonical import digest
from pbd.core.identity import derive
from pbd.render.sanitize import sanitize_html
from pbd.validation.invariants import check_backlog
from pbd.validation.schema import validate
from pbd.validation.shapes import CHANGES, shape_errors

OPS = {
    "update_title",
    "update_description",
    "set_field",
    "add_criterion",
    "update_criterion",
    "set_criterion_status",
    "add_item",
    "move_item",
    # evolution (M5): lineage and decisions, never deletion
    "split_item",
    "merge_items",
    "add_decision",
    "add_claim",
    "supersede_item",
    "retrace",
    # corrective round (D4): close a question with a recorded decision and recompute readiness
    "answer_question",
    "set_readiness",
    "resolve_finding",
    "set_disposition",
}
EVOLUTION_OPS = {
    "split_item",
    "merge_items",
    "add_decision",
    "add_claim",
    "supersede_item",
    "retrace",
    "answer_question",
    "set_readiness",
    "resolve_finding",
    "set_disposition",
}
READINESS_STATES = {"ready", "partial", "blocked", "deferred", "unassessed"}
FORBIDDEN_FIELDS = {
    "assigned_to",
    "completed_work",
    "remaining_work",
    "state",
    "iteration",
    "area",
    "target_date",
}
CRIT_STATUSES = {"confirmed", "proposed", "blocked", "out_of_scope", "superseded"}


from pbd.pipeline.design import ALLOWED_FIELDS as DESIGN_FIELDS  # noqa: E402
from pbd.pipeline.design import CLAIM_CATEGORIES, DISPOSITIONS  # noqa: E402


class RefineError(ValueError):
    def __init__(self, message: str, errors: list[str]) -> None:
        super().__init__(message + "".join(f"\n  - {e}" for e in errors))
        self.errors = errors


def base_digest(backlog: dict[str, Any]) -> str:
    return digest({k: v for k, v in backlog.items() if k not in ("keys", "_digest")})


def _index(backlog: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any], set[str]]:
    items = {i["id"]: i for i in backlog["items"]}
    crits = {c["id"]: c for c in backlog["criteria"]}
    claims = {c["id"] for c in backlog["claims"]}
    return items, crits, claims


def _norm_title(text: str) -> str:
    return " ".join(str(text).casefold().split())


def _human_edited(work: dict[str, Any], ch: dict[str, Any]) -> bool:
    """True when the change touches something a person edited or accepted."""
    items, crits, _ = _index(work)
    targets = ch.get("targets") or [ch.get("target")]
    for t in targets:
        node = items.get(str(t)) or crits.get(str(t))
        if node is None:
            continue
        if node.get("origin") == "human_edited":
            return True
        if ch.get("op") == "set_field":
            fv = (node.get("fields") or {}).get(str(ch.get("field")))
            if isinstance(fv, dict) and fv.get("review_status") in ("accepted", "changed"):
                return True
    return False


def _created_refs(work: dict[str, Any], ch: dict[str, Any]) -> dict[str, Any]:
    """The change with ``change:<key>`` in target and claim_refs resolved to what that change created."""
    created = work.get("_created", {})

    def real(ref: Any) -> Any:
        return created.get(ref[7:], ref) if isinstance(ref, str) and ref.startswith("change:") else ref

    out = {**ch, "target": real(ch["target"])} if "target" in ch else dict(ch)
    if ch.get("claim_refs"):
        out["claim_refs"] = [real(r) for r in ch["claim_refs"]]
    return out


def _add_claim(
    work: dict[str, Any], ch: dict[str, Any], label: str, anchor: str
) -> tuple[list[str], Any, Any, str]:
    """A rule stated by a new source or by an approved decision, so work can trace it."""
    text = str(ch.get("text", "")).strip()
    evidence = ch.get("evidence") or []
    category = ch.get("category", "functional")
    ref = str(ch.get("decision") or "")
    ref = work.get("_created", {}).get(ref[7:], ref) if ref.startswith("change:") else ref
    decision = next((d for d in work["decisions"] if d["id"] == ref), None)
    errs = []
    if not text or category not in CLAIM_CATEGORIES:
        errs.append(f"{label}: add_claim needs text and a category in {sorted(CLAIM_CATEGORIES)}")
    if ref and (decision is None or decision.get("status") != "approved"):
        errs.append(f"{label}: decision must be an approved decision (an ID or change:<key> before this one)")
    if not evidence and decision is None:
        errs.append(f"{label}: add_claim needs evidence (source locator) or the approved decision behind it")
    twins = [
        c["id"]
        for c in work["claims"]
        if _norm_title(c["text"]) == _norm_title(text) and c["temporal"]["status"] == "effective"
    ]
    if twins:
        errs.append(f"{label}: {twins[0]} already states this; trace it instead")
    if errs:
        return errs, None, None, ""
    if decision is not None:
        evidence = [*evidence, {"type": "decision", "ref": decision["id"], "summary": decision["text"]}]
    claim: dict[str, Any] = {
        "id": derive("claim", {"refinement": anchor, "change": label}),
        "text": text,
        "category": category,
        "evidence": evidence,
        "uncertainty": {"level": "confirmed"},
        "temporal": {"status": "effective"},
        "disposition": {"status": "UNASSESSED"},
    }
    work["claims"].append(claim)
    return [], None, copy.deepcopy(claim), claim["id"]


def _supersede(item: dict[str, Any], by: list[str], reason: str) -> None:
    item["temporal"] = {"status": "superseded", "superseded_by": by, "superseded_reason": reason}


def _rehome(work: dict[str, Any], owner_of: dict[str, str]) -> None:
    """Move criteria to their new owner; IDs stay, order and visible numbers restart per owner."""
    counts: dict[str, int] = {}
    for crit in work["criteria"]:
        new_parent = owner_of.get(crit["id"])
        if new_parent is None:
            continue
        n = counts[new_parent] = counts.get(new_parent, 0) + 1
        prefix = str(crit.get("visible_id", "AC-00")).rsplit("-", 1)[0]
        crit.update(parent=new_parent, order=n - 1, visible_id=f"{prefix}-{n:02d}")


def _recover(work: dict[str, Any], replaced: dict[str, list[dict[str, Any]]]) -> None:
    """Coverage follows the work: a replaced item gives its place to the new items that trace the claim."""
    for claim in work["claims"]:
        old = claim.get("disposition", {}).get("covered_by") or []
        if not set(old) & set(replaced):
            continue
        new: set[str] = set()
        for ref in old:
            heirs = [i["id"] for i in replaced.get(ref, []) if claim["id"] in i["claim_refs"]]
            new |= set(heirs) if heirs else {ref}
        claim["disposition"]["covered_by"] = sorted(new)


def _assign_parts(
    work: dict[str, Any], source: dict[str, Any], parts: list[dict[str, Any]], label: str
) -> tuple[list[str], dict[str, int], dict[str, int]]:
    """Which part of a split owns each active criterion and child of the source."""
    inactive = {"superseded", "out_of_scope"}
    criteria = [c for c in work["criteria"] if c["parent"] == source["id"] and c["status"] not in inactive]
    children = [
        i
        for i in work["items"]
        if i["parent"] == source["id"] and (i.get("temporal") or {}).get("status") != "superseded"
    ]
    errors: list[str] = []
    result: list[dict[str, int]] = []
    for name, nodes in (("criteria", criteria), ("children", children)):
        chosen: dict[str, int] = {}
        for n, part in enumerate(parts):
            for ref in part.get(name) or []:
                if ref not in {x["id"] for x in nodes} or ref in chosen:
                    errors.append(f"{label}: {name} {ref} must be active in the source and in one part only")
                chosen[ref] = n
        for node in nodes:
            if node["id"] in chosen:
                continue
            refs = set(node["claim_refs"])
            fits = [n for n, part in enumerate(parts) if refs and refs <= set(part.get("claim_refs") or [])]
            if len(fits) == 1:
                chosen[node["id"]] = fits[0]
            else:
                errors.append(f"{label}: say which part keeps {node['id']} (list it in that part's '{name}')")
        result.append(chosen)
    return errors, result[0], result[1]


def _evolution_op(
    work: dict[str, Any], ch: dict[str, Any], label: str, anchor: str
) -> tuple[list[str], Any, Any, str]:
    items, _, claims = _index(work)
    op = ch["op"]
    if op == "add_claim":
        return _add_claim(work, ch, label, anchor)
    if op == "split_item":
        source = items.get(str(ch.get("target")))
        parts = ch.get("into") or []
        if source is None or len(parts) < 2:
            return (
                [f"{label}: split_item needs an item target and at least two parts in 'into'"],
                None,
                None,
                "",
            )
        errs, crit_part, child_part = _assign_parts(work, source, parts, label)
        if errs:
            return errs, None, None, ""
        crit_refs = {c["id"]: c["claim_refs"] for c in work["criteria"]}
        new_ids = []
        new_items = []
        for n, part in enumerate(parts):
            title = str(part.get("title", "")).strip()
            if not title:
                return [f"{label}: every part needs a title"], None, None, ""
            refs = [r for r in part.get("claim_refs") or [] if r in claims]
            refs += sorted({r for c, p in crit_part.items() if p == n for r in crit_refs[c]} - set(refs))
            new: dict[str, Any] = {
                "id": derive(source["type"], {"refinement": anchor, "change": label, "part": str(n)}),
                "type": part.get("type", source["type"]),
                "title": title,
                "parent": source["parent"],
                "claim_refs": refs,
                "origin": "human_edited",
                "status": "draft",
                "lineage": {"split_from": [source["id"]]},
            }
            if not refs:
                new["technical_rationale"] = str(ch["rationale"])
            work["items"].append(new)
            new_ids.append(new["id"])
            new_items.append(new)
        _rehome(work, {c: new_ids[p] for c, p in crit_part.items()})
        for child, p in child_part.items():
            items[child]["parent"] = new_ids[p]
        _recover(work, {source["id"]: new_items})
        before = copy.deepcopy(source)
        _supersede(source, new_ids, str(ch["rationale"]))
        return [], before, {"split_into": new_ids}, source["id"]
    if op == "merge_items":
        targets = [items.get(str(t)) for t in ch.get("targets") or []]
        if len(targets) < 2 or any(t is None for t in targets):
            return [f"{label}: merge_items needs at least two existing item targets"], None, None, ""
        sources = [t for t in targets if t is not None]
        if len({t["type"] for t in sources}) != 1:
            return [f"{label}: merged items must share one type"], None, None, ""
        title = str(ch.get("title", "")).strip()
        if not title:
            return [f"{label}: title required"], None, None, ""
        refs = sorted({r for t in sources for r in t["claim_refs"]})
        merged: dict[str, Any] = {
            "id": derive(sources[0]["type"], {"refinement": anchor, "change": label}),
            "type": sources[0]["type"],
            "title": title,
            "parent": ch.get("parent", sources[0]["parent"]),
            "claim_refs": refs,
            "origin": "human_edited",
            "status": "draft",
            "lineage": {"merged_from": [t["id"] for t in sources]},
        }
        if not refs:
            merged["technical_rationale"] = str(ch["rationale"])
        work["items"].append(merged)
        source_ids = {t["id"] for t in sources}
        moving = {
            c["id"]: merged["id"]
            for c in work["criteria"]
            if c["parent"] in source_ids and c["status"] not in ("superseded", "out_of_scope")
        }
        _rehome(work, moving)
        for child in work["items"]:
            if child["parent"] in source_ids and (child.get("temporal") or {}).get("status") != "superseded":
                child["parent"] = merged["id"]
        _recover(work, {t: [merged] for t in source_ids})
        for t in sources:
            _supersede(t, [merged["id"]], str(ch["rationale"]))
        return [], [t["id"] for t in sources], merged, merged["id"]
    if op == "retrace":
        node = items.get(str(ch.get("target"))) or _index(work)[1].get(str(ch.get("target")))
        new_refs = ch.get("claim_refs")
        if node is None or not isinstance(new_refs, list) or any(r not in claims for r in new_refs):
            return (
                [f"{label}: retrace needs an item or criterion target and known claim_refs"],
                None,
                None,
                "",
            )
        before = list(node["claim_refs"])
        node["claim_refs"] = sorted(set(new_refs))
        if not new_refs and "type" in node and not node.get("technical_rationale"):
            node["technical_rationale"] = str(ch["rationale"])
        if not new_refs and "type" not in node and node["status"] == "confirmed":
            node["status"] = "proposed"
            node["rationale"] = str(ch["rationale"])
        return (
            [],
            before,
            node["claim_refs"],
            node.get("parent", node["id"]) if "type" not in node else node["id"],
        )
    if op == "answer_question":
        questions = {q["id"]: q for q in work["questions"]}
        q = questions.get(str(ch.get("target")))
        created = work.get("_created", {})
        dec_ref = str(ch.get("decision", ""))
        dec_id = created.get(dec_ref[7:], dec_ref) if dec_ref.startswith("change:") else dec_ref
        answered_by = next((d for d in work["decisions"] if d["id"] == dec_id), None)
        if q is None or answered_by is None:
            return (
                [f"{label}: answer_question needs a question target and a recorded decision"],
                None,
                None,
                "",
            )
        if answered_by["status"] != "approved":
            return [f"{label}: only an approved decision answers a question"], None, None, ""
        if q["status"] != "open":
            return [f"{label}: question is already {q['status']}"], None, None, ""
        before = copy.deepcopy(q)
        answer_decision_id = answered_by["id"]
        q["status"] = "answered"
        q["answer_decision"] = answer_decision_id
        q.setdefault("evidence", []).append(
            {"type": "decision", "ref": answer_decision_id, "summary": answered_by["text"][:300]}
        )
        return [], before, q, q["id"]
    if op == "set_readiness":
        item = items.get(str(ch.get("target")))
        rd = ch.get("readiness")
        known = {q["id"] for q in work["questions"]} | set(items) | {d["id"] for d in work["decisions"]}
        if item is None or not isinstance(rd, dict) or rd.get("status") not in READINESS_STATES:
            return (
                [f"{label}: set_readiness needs an item target and a valid readiness.status"],
                None,
                None,
                "",
            )
        out: dict[str, Any] = {
            "status": rd["status"],
            "rationale": str(rd.get("rationale") or ch["rationale"]),
        }
        for name in ("blocked_by", "independent_of"):
            links = rd.get(name) or []
            if any(
                not isinstance(x, dict) or x.get("ref") not in known or not x.get("rationale") for x in links
            ):
                return [f"{label}: readiness.{name} links need a known ref and a rationale"], None, None, ""
            if links:
                out[name] = [{"ref": x["ref"], "rationale": str(x["rationale"])} for x in links]
        open_disputes = [
            f["id"]
            for f in work.get("findings", [])
            if f.get("gate") == "G08"
            and f.get("review_status") == "confirmed"
            and item["id"] in f.get("affects", [])
        ]
        if out["status"] == "ready" and open_disputes:
            return (
                [f"{label}: readiness is disputed by the review ({open_disputes}); resolve_finding first"],
                None,
                None,
                "",
            )
        before = copy.deepcopy(item.get("readiness"))
        item["readiness"] = out
        return [], before, out, item["id"]
    if op == "set_disposition":
        claim = next((c for c in work["claims"] if c["id"] == str(ch.get("target"))), None)
        status = ch.get("status")
        if claim is None or status not in DISPOSITIONS:
            return (
                [f"{label}: set_disposition needs a claim target and a status in {sorted(DISPOSITIONS)}"],
                None,
                None,
                "",
            )
        created = work.get("_created", {})
        covered = [
            created.get(b[7:], b) if str(b).startswith("change:") else b for b in ch.get("covered_by") or []
        ]
        covering = status in ("COVERED", "PARTIALLY_COVERED")
        if covering != bool(covered):
            return (
                [
                    f"{label}: covered_by is required for {status}"
                    if covering
                    else f"{label}: {status} takes no covered_by"
                ],
                None,
                None,
                "",
            )
        before = copy.deepcopy(claim["disposition"])
        claim["disposition"] = {"status": status, "rationale": str(ch["rationale"])}
        if covered:
            claim["disposition"]["covered_by"] = sorted(set(covered))
        return [], before, claim["disposition"], claim["id"]
    if op == "resolve_finding":
        finding = next((f for f in work.get("findings", []) if f["id"] == str(ch.get("target"))), None)
        if finding is None or finding.get("review_status") != "confirmed":
            return [f"{label}: resolve_finding needs a confirmed finding target"], None, None, ""
        before = copy.deepcopy(finding)
        finding["review_status"] = "resolved"
        finding.setdefault("evidence", []).append(
            {"type": "user_statement", "summary": str(ch["rationale"])[:300]}
        )
        return [], before, finding, finding["id"]
    if op == "supersede_item":
        item = items.get(str(ch.get("target")))
        created = work.get("_created", {})
        wanted = [
            created.get(b[7:], b) if str(b).startswith("change:") else b
            for b in ch.get("superseded_by") or []
        ]
        by = [b for b in wanted if b in items or b in {d["id"] for d in work["decisions"]}]
        if item is None or not by:
            return (
                [f"{label}: supersede_item needs an item target and superseded_by (items or decisions)"],
                None,
                None,
                "",
            )
        before = copy.deepcopy(item)
        _supersede(item, by, str(ch["rationale"]))
        return [], before, item["temporal"], item["id"]
    # add_decision
    text = str(ch.get("text", "")).strip()
    status = ch.get("status", "proposed")
    evidence = ch.get("evidence")
    sup = [c for c in ch.get("supersedes_claims") or []]
    errs = []
    if not text or status not in ("approved", "proposed"):
        errs.append(f"{label}: add_decision needs text and status approved|proposed")
    if not isinstance(evidence, list) or not evidence:
        errs.append(f"{label}: a decision needs evidence (source locator or recorded user statement)")
    if sup and status != "approved":
        errs.append(f"{label}: only an approved decision may supersede claims")
    unknown = [c for c in sup if c not in claims]
    if unknown:
        errs.append(f"{label}: unknown claims {unknown}")
    if errs:
        return errs, None, None, ""
    decision: dict[str, Any] = {
        "id": derive("decision", {"refinement": anchor, "change": label}),
        "text": text,
        "status": status,
        "evidence": evidence,
    }
    if sup:
        decision["supersedes_claims"] = sup
    if ch.get("effective_version"):
        decision["effective_version"] = str(ch["effective_version"])
    work["decisions"].append(decision)
    for claim in work["claims"]:
        if claim["id"] in sup:
            claim["temporal"] = {
                "status": "superseded",
                "superseded_by": [decision["id"]],
                "superseded_reason": text,
            }
            claim["disposition"] = {"status": "SUPERSEDED", "rationale": f"superseded by decision: {text}"}
    return [], None, decision, decision["id"]


def _apply_one(
    work: dict[str, Any], ch: dict[str, Any], label: str, anchor: str
) -> tuple[list[str], Any, Any, str]:
    """Apply a change in place on ``work``. Returns (errors, before, after, target_id)."""
    ch = _created_refs(work, ch)
    items, crits, claims = _index(work)
    op, target = ch.get("op"), ch.get("target")
    errs: list[str] = []
    if op not in OPS:
        return [f"{label}: op must be one of {sorted(OPS)} (deletion is not a refinement)"], None, None, ""
    if not str(ch.get("rationale", "")).strip():
        errs.append(f"{label}: rationale is required")
    refs = ch.get("claim_refs") or []
    bad_refs = [r for r in refs if r not in claims]
    if bad_refs:
        errs.append(f"{label}: unknown claim_refs {bad_refs}")
    if errs:
        return errs, None, None, ""
    if op in EVOLUTION_OPS:
        return _evolution_op(work, ch, label, anchor)
    if op in ("update_title", "update_description", "set_field", "move_item"):
        item = items.get(str(target))
        if item is None:
            return [f"{label}: target {target} is not an item"], None, None, ""
        if op == "update_title":
            value = str(ch.get("value", "")).strip()
            if not value:
                return [f"{label}: title cannot be empty"], None, None, ""
            before, item["title"] = item["title"], value
            return [], before, value, item["id"]
        if op == "update_description":
            before = (item.get("description") or {}).get("value", "")
            value = sanitize_html(str(ch.get("value", "")))
            item["description"] = {"format": "html", "value": value, "language": work["language"]}
            item.pop("content", None)  # the structured parts no longer match the edited text
            return [], before, value, item["id"]
        if op == "set_field":
            name = str(ch.get("field", ""))
            if (
                name not in DESIGN_FIELDS
                and name not in (item.get("fields") or {})
                and name not in FORBIDDEN_FIELDS
            ):
                # D5: an unknown name (e.g. "readiness") must not become a stray field
                return (
                    [f"{label}: unknown field {name!r}; fields are {sorted(DESIGN_FIELDS)}"],
                    None,
                    None,
                    "",
                )
            if name in FORBIDDEN_FIELDS:
                return (
                    [f"{label}: field {name} is never set by PBD (no invented assignment, dates or effort)"],
                    None,
                    None,
                    "",
                )
            state = ch.get("state", "proposed")
            if state == "confirmed" and not refs:
                return [f"{label}: a confirmed field needs claim_refs as evidence"], None, None, ""
            if state not in ("proposed", "confirmed", "unknown", "not_applicable"):
                return (
                    [f"{label}: state must be proposed, confirmed, unknown or not_applicable"],
                    None,
                    None,
                    "",
                )
            fv: dict[str, Any] = {
                "state": state,
                "rationale": str(ch["rationale"]),
                "review_status": "unreviewed",
            }
            if state in ("proposed", "confirmed"):
                if "value" not in ch:
                    return [f"{label}: value required for state {state}"], None, None, ""
                fv["value"] = ch["value"]
            if refs:
                claim_ev = {c["id"]: c for c in work["claims"]}
                fv["evidence"] = [ev for r in refs for ev in claim_ev[r]["evidence"]]
            before = (item.get("fields") or {}).get(name)
            item.setdefault("fields", {})[name] = fv
            return [], before, fv, item["id"]
        new_parent = ch.get("parent")
        if new_parent is not None and new_parent not in items:
            return [f"{label}: parent {new_parent} is not an item"], None, None, ""
        before, item["parent"] = item["parent"], new_parent
        return [], before, new_parent, item["id"]
    if op in ("update_criterion", "set_criterion_status"):
        crit = crits.get(str(target))
        if crit is None:
            return [f"{label}: target {target} is not a criterion"], None, None, ""
        before = copy.deepcopy(crit)
        if op == "set_criterion_status":
            status = ch.get("status")
            if status not in CRIT_STATUSES:
                return [f"{label}: status must be one of {sorted(CRIT_STATUSES)}"], None, None, ""
            if status == "confirmed" and not (crit["claim_refs"] or refs):
                return [f"{label}: a confirmed criterion needs claim_refs"], None, None, ""
            crit["status"] = status
            crit["rationale"] = str(ch["rationale"])
        else:
            outcomes = [str(o) for o in ch.get("expected_outcomes") or [] if str(o).strip()]
            if ch.get("text"):
                crit["text"] = str(ch["text"])
            if outcomes:
                crit["expected_outcomes"] = outcomes
            for opt in ("condition", "trigger", "verification_approach"):
                if ch.get(opt):
                    crit[opt] = str(ch[opt])
            if isinstance(ch.get("exceptions"), list):
                crit["exceptions"] = [str(x) for x in ch["exceptions"] if str(x).strip()]
        if refs:
            crit["claim_refs"] = sorted(set(crit["claim_refs"]) | set(refs))
        return [], before, copy.deepcopy(crit), crit["parent"]
    if op == "add_criterion":
        parent = items.get(str(target))
        if parent is None:
            return [f"{label}: target {target} is not an item"], None, None, ""
        outcomes = [str(o) for o in ch.get("expected_outcomes") or [] if str(o).strip()]
        if not outcomes:
            return [f"{label}: expected_outcomes required"], None, None, ""
        status = "confirmed" if refs and ch.get("status", "confirmed") == "confirmed" else "proposed"
        siblings = [c for c in work["criteria"] if c["parent"] == parent["id"]]
        new_crit: dict[str, Any] = {
            "id": derive("criterion", {"refinement": anchor, "change": label}),
            "parent": parent["id"],
            "order": len(siblings),
            "style": parent.get("acceptance_style", "list"),
            "expected_outcomes": outcomes,
            "claim_refs": sorted(refs),
            "origin": "human_edited",
            "status": status,
        }
        prefix = (siblings[0].get("visible_id", "AC-00").rsplit("-", 1)[0]) if siblings else "AC"
        new_crit["visible_id"] = f"{prefix}-{len(siblings) + 1:02d}"
        for opt in ("text", "condition", "trigger", "verification_approach"):
            if ch.get(opt):
                new_crit[opt] = str(ch[opt])
        if ch.get("exceptions"):
            new_crit["exceptions"] = [str(x) for x in ch["exceptions"]]
        if status == "proposed":
            new_crit["rationale"] = str(ch["rationale"])
        work["criteria"].append(new_crit)
        return [], None, new_crit, parent["id"]
    # add_item
    itype = ch.get("type")
    if itype not in ("epic", "feature", "story", "enabler", "spike", "bug", "task"):
        return [f"{label}: type required"], None, None, ""
    parent_id = ch.get("parent")
    if parent_id is not None and parent_id not in items:
        return [f"{label}: parent {parent_id} is not an item"], None, None, ""
    title = str(ch.get("title", "")).strip()
    if not title:
        return [f"{label}: title required"], None, None, ""
    twins = [
        i["id"]
        for i in work["items"]
        if i["type"] == itype
        and i["parent"] == parent_id
        and _norm_title(i["title"]) == _norm_title(title)
        and (i.get("temporal") or {}).get("status") != "superseded"
    ]
    if twins and not ch.get("new_identity_reason"):
        return (
            [
                f"{label}: would recreate existing item {twins[0]} (same type, parent and title); "
                "update it instead "
                "or give new_identity_reason"
            ],
            None,
            None,
            "",
        )
    new_item: dict[str, Any] = {
        "id": derive(itype, {"refinement": anchor, "change": label}),
        "type": itype,
        "title": title,
        "parent": parent_id,
        "claim_refs": sorted(refs),
        "origin": "human_edited",
        "status": "draft",
    }
    if not refs:
        new_item["technical_rationale"] = str(ch["rationale"])
    if ch.get("description"):
        new_item["description"] = {
            "format": "html",
            "value": sanitize_html(str(ch["description"])),
            "language": work["language"],
        }
    work["items"].append(new_item)
    return [], None, new_item, new_item["id"]


def _unassessed(work: dict[str, Any], entries: list[dict[str, Any]]) -> list[str]:
    """A new claim enters the backlog with its answer: what covers it, or why nothing does."""
    added = {e["target"]: e["key"] for e in entries if e["op"] == "add_claim"}
    return [
        f"{added[c['id']]}: say what happens to the new claim in the same proposal "
        f"(set_disposition with target change:{added[c['id']]})"
        for c in work["claims"]
        if c["id"] in added and c["disposition"]["status"] == "UNASSESSED"
    ]


def plan(backlog: dict[str, Any], proposal: Any) -> dict[str, Any]:
    """Validate a proposal against the base backlog and return a reviewable, digest-bound plan."""
    if (
        not isinstance(proposal, dict)
        or not isinstance(proposal.get("changes"), list)
        or not proposal["changes"]
    ):
        raise RefineError("refinement rejected", ["proposal needs a non-empty changes list"])
    if wrong := shape_errors(proposal, CHANGES):
        raise RefineError("refinement rejected", wrong)
    author = proposal.get("author") or {}
    errors = [] if author.get("agent") else ["author.agent is required (who proposed the changes)"]
    anchor = base_digest(backlog)
    work = copy.deepcopy({k: v for k, v in backlog.items() if k not in ("keys", "_digest")})
    entries = []
    keys = [str(c.get("key", "")) for c in proposal["changes"]]
    if any(not k for k in keys) or len(set(keys)) != len(keys):
        errors.append("every change needs a unique key")
    for ch, key in zip(proposal["changes"], keys, strict=True):
        human = _human_edited(work, ch)
        if human and not ch.get("override_human_edit"):
            errors.append(
                f"{key}: target was edited or accepted by a person; set override_human_edit with a rationale "
                "to propose overwriting it (it will need explicit approval)"
            )
            continue
        errs, before, after, target = _apply_one(work, ch, key, anchor)
        errors += errs
        if not errs and isinstance(after, dict) and "id" in after:
            work.setdefault("_created", {})[key] = after["id"]
        if not errs:
            entries.append(
                {
                    "key": key,
                    "op": ch["op"],
                    "target": target,
                    "rationale": ch["rationale"],
                    "before": before,
                    "after": after,
                    "requires_explicit_approval": human,
                    "noop": before == after,
                }
            )
    work.pop("_created", None)
    if not errors:
        errors += _unassessed(work, entries)
        issues = validate("backlog", work) or check_backlog(work)
        errors += [f"result: {i}" for i in issues]
    if errors:
        raise RefineError("refinement rejected (nothing planned)", errors)
    doc: dict[str, Any] = {
        "kind": "pbd.refinement-plan",
        "base_digest": anchor,
        "author": author,
        "changes": entries,
        "source_changes": proposal["changes"],
        "status": "proposed",
        "note": "Nothing is applied until the owner approves change keys with: pbd refine apply.",
    }
    doc["plan_digest"] = digest({k: v for k, v in doc.items() if k != "plan_digest"})
    return doc


def apply(
    backlog: dict[str, Any], plan_doc: dict[str, Any], approved: list[str], plan_digest: str
) -> dict[str, Any]:
    """Apply approved change keys. Refuses a changed base, a changed plan or unknown keys."""
    expected = digest({k: v for k, v in plan_doc.items() if k != "plan_digest"})
    errors = []
    if plan_doc.get("plan_digest") != expected or plan_digest != expected:
        errors.append("plan digest mismatch: the plan changed after review or a different plan was approved")
    if base_digest(backlog) != plan_doc.get("base_digest"):
        errors.append(
            "base backlog changed since the plan was made (conflict); plan again on the current backlog"
        )
    known = [c["key"] for c in plan_doc.get("changes", [])]
    explicit = {c["key"] for c in plan_doc.get("changes", []) if c.get("requires_explicit_approval")}
    chosen = [k for k in known if k not in explicit] if approved == ["all"] else approved
    unknown = sorted(set(chosen) - set(known))
    if unknown:
        errors.append(f"unknown change keys {unknown}")
    if not chosen:
        errors.append("approve at least one change key (or 'all')")
    if errors:
        raise RefineError("refinement not applied", errors)
    anchor = plan_doc["base_digest"]
    work = copy.deepcopy({k: v for k, v in backlog.items() if k not in ("keys", "_digest")})
    source = {c["key"]: c for c in plan_doc.get("source_changes", [])}
    applied, touched = [], set()
    for entry in plan_doc["changes"]:
        if entry["key"] not in chosen:
            continue
        errs, _, after, target = _apply_one(work, source[entry["key"]], entry["key"], anchor)
        if isinstance(after, dict) and "id" in after:
            work.setdefault("_created", {})[entry["key"]] = after["id"]
        if errs:
            raise RefineError("refinement not applied (a change no longer fits)", errs)
        applied.append(entry["key"])
        touched.add(target)
    work.pop("_created", None)
    for item in work["items"]:
        if item["id"] in touched:
            item["status"] = "draft"
    issues = validate("backlog", work) or check_backlog(work)
    if issues:
        raise RefineError("refined backlog is invalid; nothing applied", [str(i) for i in issues])
    return {
        "backlog": work,
        "result": {
            "kind": "pbd.refinement-result",
            "base_digest": anchor,
            "plan_digest": expected,
            "applied": applied,
            "skipped": [k for k in known if k not in applied],
            "result_digest": base_digest(work),
            "invalidated": [
                "independent review",
                "gates",
                "plans and packages derived from the base backlog",
            ],
            "note": "Changed items are back to draft: run a new review/finalize before relying on gates.",
        },
    }


def diff_markdown(plan_doc: dict[str, Any], backlog: dict[str, Any]) -> str:
    titles = {i["id"]: i["title"] for i in backlog["items"]}
    lines = [
        "# Refinement plan (proposed — nothing applied)",
        "",
        f"Base: `{plan_doc['base_digest']}` · Plan: `{plan_doc['plan_digest']}`",
        "",
    ]
    for c in plan_doc["changes"]:
        target = titles.get(c["target"], c["target"])
        lines += [f"## {c['key']} · {c['op']} · {target}", "", f"Why: {c['rationale']}", ""]
        before = c["before"]
        after = c["after"]
        if isinstance(after, dict) and isinstance(before, dict):
            for k in sorted(set(before) | set(after)):
                if before.get(k) != after.get(k):
                    lines.append(f"- `{k}`: {before.get(k)!r} → {after.get(k)!r}")
        else:
            lines += [f"- before: {before!r}", f"- after: {after!r}"]
        lines.append("")
    lines.append(
        "Approve with: pbd refine apply --plan <plan.json> --approve <keys|all> --plan-digest <digest>"
    )
    return "\n".join(lines) + "\n"
