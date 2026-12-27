"""Claims reconciliation and backlog design submissions, compiled into the canonical backlog.

Semantic decisions (what a claim is, how to slice stories, which criteria apply) come from the
agent. The runtime only checks completeness, references, shapes and invariants, assigns stable
IDs and renders native rich text. All submissions are all-or-nothing.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any

from pbd import SCHEMA_VERSION, vocab
from pbd.core.canonical import digest
from pbd.core.identity import derive
from pbd.pipeline.reading import normalize_for_match, quote_verification
from pbd.pipeline.run import Run, RunError, require_stage
from pbd.render.richtext import CONTENT_KINDS, RichTextError, description_html, validate_content
from pbd.validation.invariants import check_backlog
from pbd.validation.schema import validate
from pbd.validation.shapes import CLAIMS, DESIGN, shape_errors

TYPE_LEVEL = {
    "epic": "epics",
    "feature": "features",
    "story": "stories",
    "enabler": "stories",
    "spike": "stories",
    "bug": "stories",
    "task": "tasks",
}
TYPE_CONTENT = {
    "epic": {"epic"},
    "feature": {"feature"},
    "story": {"role_goal_benefit", "job_story"},
    "enabler": {"enabler"},
    "spike": {"spike"},
    "task": {"task"},
    "bug": {"bug"},
}
STORY_FORMAT = {
    "role_goal_benefit": "role_goal_benefit",
    "job_story": "job_story",
    "enabler": "enabler",
    "spike": "spike",
}
ALLOWED_FIELDS = {
    "priority",
    "story_points",
    "original_estimate",
    "activity",
    "tags",
    "risk",
    "business_value",
    "time_criticality",
    "value_area",
}
FORBIDDEN_FIELDS = {
    "assigned_to",
    "completed_work",
    "remaining_work",
    "state",
    "iteration",
    "iteration_path",
    "area_path",
    "start_date",
    "target_date",
    "finish_date",
    "time_logged",
}
DISPOSITIONS = vocab.design_dispositions()
UNCERTAINTY_LEVELS = vocab.uncertainty_levels()
CLAIM_CATEGORIES = vocab.claim_categories()
_KEY = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{0,40}$")
AC_PREFIX = {"pt": "CA", "es": "CA", "en": "AC"}


def _obligation_index(run: Run) -> dict[str, dict[str, Any]]:
    """reader obligation ref (``SRC:key``) -> obligation with resolved locator."""
    index: dict[str, dict[str, Any]] = {}
    for src in run.inventory()["sources"]:
        rel = f"stages/reading/{src['id']}.json"
        if not run.path(rel).exists():
            continue
        ledger = run.read(rel)
        members = {m["path"]: m for m in ledger.get("members") or []}
        reading = {path: (m.get("reading") or {}).get("method") for path, m in members.items()}
        for ob in ledger.get("obligations") or []:
            loc = ob.get("locator") or {}
            index[f"{src['id']}:{ob['key']}"] = {
                **ob,
                "source_id": src["id"],
                "source_version": src["version"],
                "verification": quote_verification(
                    run, src["id"], members.get(loc.get("member")), loc, str(ob.get("quote", ""))
                ),
                "reading_method": reading.get(loc.get("member")),
            }
    return index


NOTE_KINDS = {"ambiguities": "ambiguity", "exclusions": "exclusion"}
NOTE_STATUS = ("CLAIM", "DECISION", "QUESTION", "DISMISSED")


def reader_notes(run: Run) -> dict[str, dict[str, Any]]:
    """Ambiguities and exclusions the readers recorded, by stable ref (``SRC:ambiguity:1``)."""
    notes: dict[str, dict[str, Any]] = {}
    for src in run.inventory()["sources"]:
        rel = f"stages/reading/{src['id']}.json"
        if not run.path(rel).exists():
            continue
        ledger = run.read(rel)
        members = {m["path"]: m for m in ledger.get("members") or []}
        for section, kind in NOTE_KINDS.items():
            for n, note in enumerate(ledger.get(section) or [], start=1):
                loc = note.get("locator") or {}
                notes[f"{src['id']}:{kind}:{n}"] = {
                    **note,
                    "kind": kind,
                    "source_id": src["id"],
                    "source_version": src["version"],
                    "verification": quote_verification(
                        run, src["id"], members.get(loc.get("member")), loc, str(note.get("quote", ""))
                    ),
                }
    return notes


def _compile_notes(
    notes: dict[str, dict[str, Any]], notes_in: list[Any], keys: dict[str, str], decisions: set[str]
) -> tuple[list[str], list[dict[str, Any]]]:
    """Every reader note ends in a claim, a decision, a question or a stated reason to drop it."""
    errors: list[str] = []
    out: dict[str, dict[str, Any]] = {}
    for i, entry in enumerate(notes_in):
        label = f"reader_notes[{i}]"
        ref = entry.get("ref") if isinstance(entry, dict) else None
        if ref not in notes or ref in out:
            errors.append(f"{label}: ref must name one reader note, once")
            continue
        status = entry.get("status")
        if status not in NOTE_STATUS:
            errors.append(f"{label} ({ref}): status must be one of {list(NOTE_STATUS)}")
            continue
        if status in ("QUESTION", "DISMISSED") and not str(entry.get("reason", "")).strip():
            errors.append(f"{label} ({ref}): {status} needs a reason")
        name, known = ("claims", set(keys) - decisions) if status == "CLAIM" else ("decisions", decisions)
        if status in ("CLAIM", "DECISION"):
            cited = entry.get(name) or []
            unknown = [k for k in cited if k not in known]
            if not cited or unknown:
                errors.append(f"{label} ({ref}): {status} needs known {name} (unknown {unknown})")
        out[str(ref)] = {
            k: entry[k] for k in ("ref", "status", "claims", "decisions", "reason") if k in entry
        }
    missing = sorted(set(notes) - set(out))
    if missing and not errors:
        errors.append(
            "reader ambiguities and exclusions not accounted for; give each one in reader_notes a status "
            f"CLAIM, DECISION, QUESTION or DISMISSED: {missing}"
        )
    return errors, list(out.values())


def _evidence_from(ob: dict[str, Any]) -> dict[str, Any]:
    loc = ob["locator"]
    locator: dict[str, Any] = {
        "source_id": ob["source_id"],
        "source_version": ob["source_version"],
        "member": loc["member"],
        "quote_digest": digest(normalize_for_match(ob["quote"])),
    }
    if isinstance(loc.get("line_start"), int):
        locator["line_start"] = loc["line_start"]
        locator["line_end"] = loc.get("line_end", loc["line_start"])
    for extra in ("section", "table", "anchor"):
        if loc.get(extra):
            locator[extra] = str(loc[extra])
    if isinstance(loc.get("page"), int):
        locator["page"] = loc["page"]
    evidence = {"type": "source_locator", "locator": locator, "summary": ob["quote"][:500]}
    if ob.get("verification"):
        evidence["verification"] = ob["verification"]
    return evidence


# ---------------------------------------------------------------------------- claims
def submit_claims(run: Run, payload: Any) -> dict[str, Any]:
    require_stage(run, "reading")
    if run.stage_status("claims") == "complete":
        raise RunError("claims are complete for this run; start a new run to change them")
    errors, compiled = compile_claims(run, payload)
    if errors:
        raise RunError("claims rejected (nothing recorded)", errors)
    run.write_artifact("stages/claims.json", compiled)
    run.save()
    run.state.complete(
        "claims",
        digest([run.artifact_digest(f"stages/reading/{s['id']}.json") for s in run.inventory()["sources"]]),
        str(run.artifact_digest("stages/claims.json")),
    )
    baseline = None
    if run.request()["mode"] in ("audit", "compare"):
        from pbd.pipeline.audit import compile_baseline

        baseline = compile_baseline(run)
    run.write_work_order()
    return {
        **({"baseline_compiled": baseline} if baseline else {}),
        "claims": len(compiled["claims"]),
        "decisions": len(compiled["decisions"]),
        "rejected_obligations": len(compiled["rejected"]),
    }


def _anchor_line(loc: dict[str, Any]) -> str:
    """A native transcription may be located only by page, section or table."""
    if loc.get("line_start") is not None:
        return str(loc["line_start"])
    return ";".join(f"{k}={loc[k]}" for k in ("page", "section", "table") if loc.get(k)) or "-"


def compile_claims(run: Run, payload: Any) -> tuple[list[str], dict[str, Any]]:
    errors: list[str] = []
    if not isinstance(payload, dict):
        return ["claims payload must be an object"], {}
    if wrong := shape_errors(payload, CLAIMS):
        return wrong, {}
    orch = payload.get("orchestrator")
    if not isinstance(orch, dict) or not orch.get("agent") or not orch.get("model"):
        errors.append("orchestrator.agent and orchestrator.model are required")
    index = _obligation_index(run)
    used: Counter[str] = Counter()
    claims_out: list[dict[str, Any]] = []
    keys: dict[str, str] = {}
    for i, claim in enumerate(payload.get("claims") or []):
        label = f"claims[{i}]"
        key = claim.get("key")
        if not isinstance(key, str) or not _KEY.match(key) or key in keys:
            errors.append(f"{label}: key must be a unique short identifier")
            continue
        refs = claim.get("sources") or []
        if not refs:
            errors.append(f"{label} ({key}): at least one reader obligation ref is required")
        bad = [r for r in refs if r not in index]
        if bad:
            errors.append(f"{label} ({key}): unknown reader obligation refs {bad}")
            continue
        used.update(refs)
        if not str(claim.get("text", "")).strip():
            errors.append(f"{label} ({key}): text is required")
        first = index[refs[0]] if refs else None
        anchor = {"run": run.run_id, "key": key}
        if first:
            anchor.update(
                source=first["source_id"],
                member=first["locator"]["member"],
                line=_anchor_line(first["locator"]),
            )
        cid = derive("claim", anchor)
        keys[key] = cid
        uncertainty = claim.get("uncertainty") or {"level": "confirmed"}
        if isinstance(uncertainty, str):
            uncertainty = {"level": uncertainty}
        # Regression (dogfood c05): validate here, never store a shape the design stage will refuse.
        extra = (
            sorted(set(uncertainty) - {"level", "note"})
            if isinstance(uncertainty, dict)
            else ["<not an object>"]
        )
        if extra:
            errors.append(f"{label} ({key}): uncertainty accepts only level and note; put {extra} in note")
        elif uncertainty.get("level") not in UNCERTAINTY_LEVELS:
            errors.append(f"{label} ({key}): uncertainty.level must be one of {sorted(UNCERTAINTY_LEVELS)}")
        if claim.get("category", "functional") not in CLAIM_CATEGORIES:
            errors.append(f"{label} ({key}): category must be one of {sorted(CLAIM_CATEGORIES)}")
        unknown_fields = sorted(set(claim) - {"key", "text", "category", "sources", "uncertainty"})
        if unknown_fields:
            errors.append(f"{label} ({key}): unknown fields {unknown_fields}")
        claims_out.append(
            {
                "id": cid,
                "key": key,
                "text": str(claim.get("text", "")).strip(),
                "category": claim.get("category", "functional"),
                "evidence": [_evidence_from(index[r]) for r in refs],
                "uncertainty": uncertainty,
                "temporal": {"status": "effective"},
                "disposition": {"status": "UNASSESSED"},
                "reader_refs": refs,
            }
        )
    rejected = payload.get("rejected") or []
    for i, rej in enumerate(rejected):
        if rej.get("ref") not in index or not str(rej.get("reason", "")).strip():
            errors.append(f"rejected[{i}]: needs a known ref and a reason")
        else:
            used[rej["ref"]] += 1
    missing = sorted(set(index) - set(used))
    if missing:
        errors.append(
            f"reader obligations not accounted for (merge into a claim or reject with reason): {missing}"
        )
    dup = sorted(r for r, n in used.items() if n > 1)
    if dup:
        errors.append(f"reader obligations accounted for more than once: {dup}")

    decisions_out: list[dict[str, Any]] = []
    by_key = {c["key"]: c for c in claims_out}
    for i, dec in enumerate(payload.get("decisions") or []):
        label = f"decisions[{i}]"
        key = dec.get("key")
        if not isinstance(key, str) or not _KEY.match(key) or key in keys:
            errors.append(f"{label}: key must be a unique short identifier")
            continue
        refs = dec.get("sources") or []
        if not refs or any(r not in index for r in refs):
            errors.append(
                f"{label} ({key}): decisions must cite reader obligation refs from a decision source"
            )
            continue
        status = dec.get("status")
        if status not in ("approved", "proposed", "rejected"):
            errors.append(
                f"{label} ({key}): status must be approved, proposed or rejected as stated by the source"
            )
            continue
        did = derive("decision", {"run": run.run_id, "key": key})
        keys[key] = did
        supersedes = dec.get("supersedes") or []
        for target in supersedes:
            if target not in by_key:
                errors.append(f"{label} ({key}): supersedes unknown claim key {target}")
            elif status != "approved":
                errors.append(f"{label} ({key}): only an approved decision may supersede claims")
            else:
                c = by_key[target]
                c["temporal"] = {
                    "status": "superseded",
                    "superseded_by": [did],
                    "superseded_reason": str(dec.get("text", ""))[:300],
                }
                c["disposition"] = {"status": "SUPERSEDED", "rationale": f"Superseded by decision {key}."}
        decisions_out.append(
            {
                "id": did,
                "key": key,
                "text": str(dec.get("text", "")),
                "status": status,
                "supersedes_claims": [by_key[t]["id"] for t in supersedes if t in by_key],
                "evidence": [_evidence_from(index[r]) for r in refs],
            }
        )
        used.update(refs)  # decision evidence may reuse obligation refs already merged
    note_errors, notes = _compile_notes(
        reader_notes(run), payload.get("reader_notes") or [], keys, {d["key"] for d in decisions_out}
    )
    errors += note_errors
    compiled = {
        "orchestrator": orch,
        "claims": claims_out,
        "decisions": decisions_out,
        "rejected": rejected,
        "conflicts": payload.get("conflicts") or [],
        "reader_notes": notes,
        "keys": keys,
    }
    return errors, compiled


# ---------------------------------------------------------------------------- design
def submit_design(run: Run, payload: Any) -> dict[str, Any]:
    require_stage(run, "claims")
    if run.stage_status("design") == "complete":
        raise RunError(
            "design is complete for this run; refinement of an existing design is a later milestone"
        )
    errors, backlog = compile_design(run, payload)
    if errors:
        raise RunError("design rejected (nothing recorded)", errors)
    run.write_artifact("stages/design.json", payload)
    run.write_artifact("stages/backlog.draft.json", backlog)
    run.save()
    run.state.complete(
        "design",
        str(run.artifact_digest("stages/claims.json")),
        str(run.artifact_digest("stages/backlog.draft.json")),
    )
    run.write_work_order()
    return {
        "items": len(backlog["items"]),
        "criteria": len(backlog["criteria"]),
        "relations": len(backlog["relations"]),
        "questions": len(backlog["questions"]),
    }


UNRESOLVED_LEVELS = frozenset({"ambiguous", "conflicting", "unknown"})
_VISIBLE_ID = re.compile(r"\b(?:CA|AC)-\d{1,3}\b")


def _only_unresolved(ctx: Any, refs: Any) -> bool:
    """True when every cited claim is unresolved (regression: dogfood c02/c04/c05/c06 inventions)."""
    levels = [ctx.claim_by_key[r]["uncertainty"]["level"] for r in refs or [] if r in ctx.claim_by_key]
    return bool(levels) and all(level in UNRESOLVED_LEVELS for level in levels)


def _visible_id_refs(texts: list[tuple[str, str]], criterion_keys: set[str] | None = None) -> list[str]:
    """Criteria are never referenced from free text (regressions: c08/c10 in M1, c08 in the final run).

    Visible IDs (CA-01) restart per story and design keys (AC3) are never shown to readers, so
    either form in prose leaves a reference nobody can resolve. Relate work to criteria through
    claims and relations; describe the behavior instead of pointing at a criterion.
    """
    errors = [
        f"{key}: references visible criterion ID {m.group(0)}; describe the behavior instead"
        for key, text in texts
        for m in [_VISIBLE_ID.search(text)]
        if m
    ]
    if criterion_keys:
        pattern = re.compile(
            r"\b(" + "|".join(sorted(map(re.escape, criterion_keys), key=len, reverse=True)) + r")\b"
        )
        for key, text in texts:
            m = pattern.search(text)
            if m and m.group(1) != key:
                errors.append(
                    f"{key}: mentions criterion key {m.group(1)} in text; readers only see per-story "
                    "visible IDs, "
                    "so describe the behavior instead of referencing the criterion"
                )
    return errors


def _templated(texts: list[tuple[str, str]], label: str) -> list[str]:
    """Reject >= 3 entries whose text is identical once digits are masked.

    A criterion is compared whole: rules that share an outcome but have their own condition or
    trigger are different rules (PBD-S1).
    """
    masked: dict[str, list[str]] = {}
    for key, text in texts:
        norm = re.sub(r"\d+", "#", normalize_for_match(text))
        if len(norm) >= 12:
            masked.setdefault(norm, []).append(key)
    return [
        f"templated {label}: {keys} share the same text; write each from its own claims"
        for keys in masked.values()
        if len(keys) >= 3
    ]


@dataclass
class _Ctx:
    """State shared by the design compilation steps; every step appends to ``errors``."""

    run: Run
    request: dict[str, Any]
    claim_by_key: dict[str, dict[str, Any]]
    claims_doc: dict[str, Any]
    keys: dict[str, str] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    readiness_in: dict[str, Any] = field(default_factory=dict)

    @property
    def language(self) -> str:
        return str(self.request["language"])

    @property
    def levels(self) -> set[str]:
        return set(self.request["levels"])

    def claim_ids(self, entry_key: str, refs: Any) -> list[str]:
        out = []
        for ref in refs or []:
            if ref not in self.claim_by_key:
                self.errors.append(f"{entry_key}: unknown claim key {ref}")
            else:
                out.append(self.claim_by_key[ref]["id"])
        return out


def _assign_keys(ctx: _Ctx, items_in: list[Any], crits_in: list[Any]) -> None:
    for coll, kind_of in ((items_in, None), (crits_in, "criterion")):
        for entry in coll:
            key = entry.get("key")
            if not isinstance(key, str) or not _KEY.match(key) or key in ctx.keys or key in ctx.claim_by_key:
                ctx.errors.append(f"invalid or duplicate key {key!r}")
                continue
            kind = kind_of or entry.get("type")
            if kind not in TYPE_LEVEL and kind != "criterion":
                ctx.errors.append(f"{key}: unknown type {entry.get('type')!r}")
                continue
            # identity kinds share the canonical type names
            ctx.keys[key] = derive(str(kind), {"run": ctx.run.run_id, "key": key})


def _compile_fields(ctx: _Ctx, key: str, fields: dict[str, Any]) -> dict[str, Any]:
    bad = sorted(set(fields) & FORBIDDEN_FIELDS)
    if bad:
        ctx.errors.append(
            f"{key}: fields {bad} are never generated (no invented assignments, dates or effort)"
        )
    unknown = sorted(set(fields) - ALLOWED_FIELDS - FORBIDDEN_FIELDS)
    if unknown:
        ctx.errors.append(f"{key}: unknown fields {unknown}")
    out: dict[str, Any] = {}
    for name, value in fields.items():
        if name not in ALLOWED_FIELDS or not isinstance(value, dict):
            continue
        fv = {k: v for k, v in value.items() if k in ("state", "value", "unit", "scale", "rationale")}
        fv.setdefault("review_status", "unreviewed")
        if fv.get("state") == "confirmed" and _only_unresolved(ctx, value.get("claims")):
            ctx.errors.append(
                f"{key}: field {name} is confirmed but its claims are all ambiguous, conflicting or unknown; "
                "keep it proposed with a rationale or raise a question"
            )
        if value.get("claims"):
            fv["evidence"] = [
                ev
                for ref in value["claims"]
                if ref in ctx.claim_by_key
                for ev in ctx.claim_by_key[ref]["evidence"]
            ]
        out[name] = fv
    return out


def _compile_item(ctx: _Ctx, entry: dict[str, Any]) -> dict[str, Any] | None:
    key, itype = entry["key"], entry["type"]
    if TYPE_LEVEL[itype] not in ctx.levels:
        ctx.errors.append(f"{key}: {itype} is outside the requested levels {sorted(ctx.levels)}")
    content = entry.get("content")
    content_errors = validate_content(content)
    if content_errors or not isinstance(content, dict):
        ctx.errors.extend(f"{key}: {e}" for e in content_errors)
        return None
    if content["kind"] not in TYPE_CONTENT[itype]:
        ctx.errors.append(f"{key}: content kind {content['kind']} does not fit a {itype}")
        return None
    parent = entry.get("parent")
    if parent is not None and parent not in ctx.keys:
        ctx.errors.append(f"{key}: parent {parent} is not a design key")
    try:
        html = description_html(content, ctx.language)
    except RichTextError as exc:  # pragma: no cover - validated above
        ctx.errors.append(f"{key}: {exc}")
        return None
    item: dict[str, Any] = {
        "id": ctx.keys[key],
        "key": key,
        "type": itype,
        "title": str(entry.get("title", "")).strip(),
        "parent": ctx.keys.get(parent) if parent else None,
        "claim_refs": ctx.claim_ids(key, entry.get("claims")),
        "origin": entry.get("origin", "generated"),
        "status": "draft",
        "content": content,
        "description": {"format": "html", "value": html, "language": ctx.language},
    }
    if not item["title"]:
        ctx.errors.append(f"{key}: title is required")
    if entry.get("technical_rationale"):
        item["technical_rationale"] = str(entry["technical_rationale"])
    if itype in ("story", "enabler", "spike", "bug"):
        item["acceptance_style"] = entry.get("acceptance_style", ctx.request["acceptance_style"])
    if content["kind"] in STORY_FORMAT:
        item["story_format"] = STORY_FORMAT[content["kind"]]
    fields = _compile_fields(ctx, key, entry.get("fields") or {})
    if fields:
        item["fields"] = fields
    if entry.get("readiness") is not None or itype in BUILDABLE:
        ctx.readiness_in[key] = entry.get("readiness")
    return item


BUILDABLE = frozenset({"story", "enabler", "spike", "bug", "task"})
READINESS = frozenset({"ready", "partial", "blocked", "deferred", "unassessed"})


def _compile_readiness(ctx: _Ctx, items: list[dict[str, Any]], qkeys: dict[str, str]) -> None:
    """Agent-declared readiness with typed links (QL-019). The agent judges; the runtime resolves.

    Every buildable item states whether it can be built now. ``blocked_by`` cites the open blocking
    question (or the item/relation) it waits for; ``independent_of`` names a blocking question that
    touches the item without preventing it, with why. Contradictions are rejected by the invariants.
    """
    refs = {**ctx.keys, **qkeys}
    by_key = {i["key"]: i for i in items}
    for key, raw in ctx.readiness_in.items():
        if key not in by_key:
            continue
        if not isinstance(raw, dict):
            ctx.errors.append(
                f"{key}: readiness is required for buildable work ({{status, rationale, blocked_by?, "
                f"independent_of?}}); status one of {sorted(READINESS)}"
            )
            continue
        extra = sorted(set(raw) - {"status", "rationale", "blocked_by", "independent_of"})
        status = raw.get("status")
        rationale = str(raw.get("rationale", "")).strip()
        if extra:
            ctx.errors.append(f"{key}: readiness has unknown fields {extra}")
        if status not in READINESS:
            ctx.errors.append(f"{key}: readiness.status must be one of {sorted(READINESS)}")
            continue
        if not rationale:
            ctx.errors.append(f"{key}: readiness.rationale is required (why it can or cannot be built now)")
        out: dict[str, Any] = {"status": status, "rationale": rationale or "-"}
        for name in ("blocked_by", "independent_of"):
            links = []
            for n, link in enumerate(raw.get(name) or []):
                ref = link.get("ref") if isinstance(link, dict) else None
                why = str(link.get("rationale", "")).strip() if isinstance(link, dict) else ""
                if ref not in refs:
                    ctx.errors.append(f"{key}: readiness.{name}[{n}] must cite a question or item key")
                    continue
                if not why:
                    ctx.errors.append(f"{key}: readiness.{name}[{n}] needs a rationale")
                links.append({"ref": refs[ref], "rationale": why or "-"})
            if links:
                out[name] = links
        if status == "blocked" and not out.get("blocked_by"):
            ctx.errors.append(f"{key}: blocked work must cite what blocks it in readiness.blocked_by")
        by_key[key]["readiness"] = out


def _compile_criteria(ctx: _Ctx, crits_in: list[Any], item_ids: set[str]) -> list[dict[str, Any]]:
    criteria: list[dict[str, Any]] = []
    per_parent: Counter[str] = Counter()
    prefix = AC_PREFIX.get(ctx.language.split("-")[0], "AC")
    if crits_in and "acceptance" not in ctx.levels:
        ctx.errors.append("acceptance criteria are outside the requested levels")
    for entry in crits_in:
        key = entry["key"]
        parent = ctx.keys.get(entry.get("parent", ""))
        if parent is None or parent not in item_ids:
            ctx.errors.append(f"{key}: parent {entry.get('parent')} is not a design item")
            continue
        per_parent[parent] += 1
        crit: dict[str, Any] = {
            "id": ctx.keys[key],
            "key": key,
            "parent": parent,
            "visible_id": f"{prefix}-{per_parent[parent]:02d}",
            "order": per_parent[parent] - 1,
            "style": entry.get("style", ctx.request["acceptance_style"]),
            "expected_outcomes": [str(o) for o in entry.get("expected_outcomes") or []],
            "claim_refs": ctx.claim_ids(key, entry.get("claims")),
            "origin": entry.get("origin", "generated"),
            "status": entry.get("status", "confirmed"),
        }
        for opt in ("text", "condition", "trigger", "rationale", "verification_approach"):
            if entry.get(opt):
                crit[opt] = str(entry[opt])
        if entry.get("exceptions"):
            crit["exceptions"] = [str(x) for x in entry["exceptions"]]
        if crit["status"] == "confirmed" and _only_unresolved(ctx, entry.get("claims")):
            ctx.errors.append(
                f"{key}: confirmed criterion traces only ambiguous, conflicting or unknown claims; "
                "mark it proposed with a rationale and an alternative or question"
            )
        if crit["status"] == "proposed" and crit["origin"] == "generated":
            crit["origin"] = "proposed"
        criteria.append(crit)
    return criteria


def _compile_relations(ctx: _Ctx, rels_in: list[Any]) -> list[dict[str, Any]]:
    relations = []
    for i, rel in enumerate(rels_in):
        src, tgt = ctx.keys.get(rel.get("source", "")), ctx.keys.get(rel.get("target", ""))
        if src is None or tgt is None:
            ctx.errors.append(f"relations[{i}]: source/target must be design keys")
            continue
        if "dependencies" not in ctx.levels:
            ctx.errors.append("relations are outside the requested levels (dependencies)")
            break
        reason = str(rel.get("reason", "")).strip()
        if not reason:
            ctx.errors.append(f"relations[{i}]: reason is required")
        anchor = f"{rel['source']}>{rel['target']}:{rel.get('type')}"
        relations.append(
            {
                "id": derive("relation", {"run": ctx.run.run_id, "key": anchor}),
                "type": rel.get("type", "predecessor"),
                "source": src,
                "target": tgt,
                "status": rel.get("status", "proposed"),
                "confidence": rel.get("confidence", "medium"),
                "reason": reason or "missing reason",
            }
        )
    return relations


def _compile_questions(ctx: _Ctx, questions_in: list[Any], all_keys: dict[str, str]) -> list[dict[str, Any]]:
    questions = []
    notes = reader_notes(ctx.run)
    pending = {n["ref"] for n in ctx.claims_doc.get("reader_notes") or [] if n["status"] == "QUESTION"}
    for i, q in enumerate(questions_in):
        key = q.get("key") or f"Q{i + 1}"
        cited = [r for r in q.get("reader_notes") or []]
        if any(r not in notes for r in cited):
            ctx.errors.append(f"questions[{i}]: reader_notes must cite refs of recorded reader notes")
            cited = [r for r in cited if r in notes]
        pending -= set(cited)
        affects = [all_keys[a] for a in q.get("affects") or [] if a in all_keys]
        unknown_affects = [a for a in q.get("affects") or [] if a not in all_keys]
        if unknown_affects:
            ctx.errors.append(f"questions[{i}]: unknown affected keys {unknown_affects}")
        questions.append(
            {
                "id": derive("question", {"run": ctx.run.run_id, "key": key}),
                "key": key,
                "text": str(q.get("text", "")),
                "impact": str(q.get("impact", "")),
                "alternatives": [str(a) for a in q.get("alternatives") or []],
                "blocking": bool(q.get("blocking", False)),
                "affects": sorted(set(affects)),
                "status": "open",
                **({"evidence": [_evidence_from(notes[r]) for r in cited]} if cited else {}),
            }
        )
    if pending:
        ctx.errors.append(
            "reader notes kept as questions need a question that cites them in reader_notes: "
            f"{sorted(pending)}"
        )
    return questions


def _apply_dispositions(ctx: _Ctx, dispositions_in: list[Any]) -> None:
    """Every effective claim gets exactly one disposition; superseded claims keep their decision's."""
    dispositions = {d.get("claim"): d for d in dispositions_in}
    for ckey, claim in ctx.claim_by_key.items():
        if claim["temporal"]["status"] == "superseded":
            if ckey in dispositions:
                ctx.errors.append(f"{ckey}: superseded claims are dispositioned by their decision")
            continue
        disp = dispositions.get(ckey)
        if disp is None:
            ctx.errors.append(
                f"claim {ckey}: disposition required (COVERED, NOT_COVERED, QUESTION_REQUIRED, ...)"
            )
            continue
        status = disp.get("status")
        if status not in DISPOSITIONS:
            ctx.errors.append(f"claim {ckey}: disposition status must be one of {sorted(DISPOSITIONS)}")
            continue
        covered = [ctx.keys[k] for k in disp.get("covered_by") or [] if k in ctx.keys]
        if len(covered) != len(disp.get("covered_by") or []):
            ctx.errors.append(f"claim {ckey}: covered_by must reference design keys")
        claim["disposition"] = {"status": status, "rationale": str(disp.get("rationale", "")).strip() or "—"}
        if covered:
            claim["disposition"]["covered_by"] = covered
    extra = sorted(set(dispositions) - set(ctx.claim_by_key))
    if extra:
        ctx.errors.append(f"dispositions for unknown claims {extra}")


def _source_records(run: Run) -> list[dict[str, Any]]:
    """Canonical source records with member statuses taken from the accepted reader ledgers."""
    sources = []
    for src in run.inventory()["sources"]:
        rec = {k: v for k, v in src.items() if k != "members_text"}
        rel = f"stages/reading/{src['id']}.json"
        ledger = run.read(rel) if run.path(rel).exists() else {"members": []}
        statuses = {m["path"]: m["status"] for m in ledger["members"]}
        for member in rec.get("members", []):
            st = statuses.get(member["path"])
            if st in ("read", "partial", "unreadable", "skipped"):
                member["status"] = st
        all_read = rec.get("members") and all(m["status"] == "read" for m in rec["members"])
        rec["read_status"] = "complete" if all_read else ("partial" if statuses else "not_read")
        sources.append(rec)
    return sources


def _strip_keys(rows: list[dict[str, Any]], drop: tuple[str, ...] = ("key",)) -> list[dict[str, Any]]:
    return [{k: v for k, v in r.items() if k not in drop} for r in rows]


def compile_design(run: Run, payload: Any) -> tuple[list[str], dict[str, Any]]:
    if not isinstance(payload, dict):
        return ["design payload must be an object"], {}
    if wrong := shape_errors(payload, DESIGN):
        return wrong, {}
    claims_doc = run.read("stages/claims.json")
    ctx = _Ctx(run, run.request(), {c["key"]: c for c in claims_doc["claims"]}, claims_doc)
    designer = payload.get("designer")
    if not isinstance(designer, dict) or not designer.get("agent") or not designer.get("model"):
        ctx.errors.append("designer.agent and designer.model are required")
    items_in, crits_in = payload.get("items") or [], payload.get("criteria") or []
    _assign_keys(ctx, items_in, crits_in)
    if ctx.errors:
        return ctx.errors, {}
    items = [i for i in (_compile_item(ctx, e) for e in items_in) if i is not None]
    criteria = _compile_criteria(ctx, crits_in, {i["id"] for i in items})
    relations = _compile_relations(ctx, payload.get("relations") or [])
    all_keys = {**ctx.keys, **{k: v["id"] for k, v in ctx.claim_by_key.items()}, **claims_doc.get("keys", {})}
    questions = _compile_questions(ctx, payload.get("questions") or [], all_keys)
    _compile_readiness(ctx, items, {q["key"]: q["id"] for q in questions})
    _apply_dispositions(ctx, payload.get("dispositions") or [])
    texts = [
        (i["key"], " ".join(v if isinstance(v, str) else " ".join(v) for v in i["content"].values()))
        for i in items
    ]
    texts += [
        (
            c["key"],
            " ".join(
                [c.get("text", ""), c.get("condition", ""), c.get("trigger", ""), *c["expected_outcomes"]]
            ),
        )
        for c in criteria
    ]
    ctx.errors += _visible_id_refs(texts, {c["key"] for c in criteria})
    ctx.errors += _templated(
        [(i["key"], i["description"]["value"]) for i in items if i["type"] != "epic"], "items"
    )
    ctx.errors += _templated(
        [
            (
                c["key"],
                " ".join(
                    [*(c.get(k, "") for k in ("text", "condition", "trigger")), *c["expected_outcomes"]]
                ),
            )
            for c in criteria
        ],
        "criteria",
    )
    if ctx.errors:
        return ctx.errors, {}
    backlog = {
        "schema_version": SCHEMA_VERSION,
        "kind": "pbd.backlog",
        "run_id": run.run_id,
        "language": ctx.language,
        "synthetic": bool(ctx.request.get("synthetic")),
        "profile": ctx.request["profile"],
        "sources": _source_records(run),
        "claims": _strip_keys(list(ctx.claim_by_key.values()), ("key", "reader_refs")),
        "items": _strip_keys(items),
        "criteria": _strip_keys(criteria),
        "relations": relations,
        "questions": _strip_keys(questions),
        "decisions": _strip_keys(claims_doc["decisions"]),
        "findings": [],
    }
    issues = validate("backlog", backlog) or check_backlog(backlog)
    if issues:
        reverse = {v: k for k, v in all_keys.items()}
        pattern = re.compile(r"PBD-[A-Z]+-[0-9A-Z]{12}")
        return [pattern.sub(lambda m: reverse.get(m.group(0), m.group(0)), str(i)) for i in issues], {}
    backlog["keys"] = {
        **{v: k for k, v in ctx.keys.items()},
        **{c["id"]: k for k, c in ctx.claim_by_key.items()},
        **{q["id"]: q["key"] for q in questions},
        **{d["id"]: d["key"] for d in claims_doc["decisions"]},
    }
    return [], backlog


def content_kinds() -> list[str]:
    return sorted(CONTENT_KINDS)
