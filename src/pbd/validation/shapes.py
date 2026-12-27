"""Shape of the stage payloads written by agents: is each known field the right kind of value?

Checked before the semantic validation of a stage, so a list where a text belongs is reported with
its path, next to every other shape problem, instead of stopping the command with a traceback.
Required and unknown fields, vocabularies and references stay with the stage that owns them;
``null`` means the field was not given.
"""

from __future__ import annotations

from typing import Any

TEXTS = [str]
LINKS = [{"ref": str, "rationale": str}]
LOCATOR = {
    "source_id": str,
    "member": str,
    "line_start": int,
    "line_end": int,
    "page": (int, str),
    "section": (str, int),
    "table": (int, str),
}
AGENT = {"agent": str, "model": str, "independence": str}
OBLIGATION = {"key": str, "text": str, "category": str, "modality": str, "locator": LOCATOR, "quote": str}

LEDGER = {
    "source_id": str,
    "source_digest": str,
    "reader": AGENT,
    "members": [
        {
            "path": str,
            "status": str,
            "reason": str,
            "lines_read": [[int]],
            "reading": {"method": str, "tool": str, "limitations": list},
            "visual_transcription": {"method": str, "model": str, "text": str},
        }
    ],
    "obligations": [{**OBLIGATION, "uncertainty": str}],
    "ambiguities": [{"text": str, "locator": LOCATOR, "quote": str}],
    "exclusions": [{"text": str, "locator": LOCATOR, "quote": str}],
}
CLAIMS = {
    "orchestrator": AGENT,
    "claims": [
        {
            "key": str,
            "text": str,
            "category": str,
            "sources": TEXTS,
            "uncertainty": (str, {"level": str, "note": str}),
        }
    ],
    "decisions": [{"key": str, "text": str, "status": str, "supersedes": TEXTS, "sources": TEXTS}],
    "rejected": [{"ref": str, "reason": str}],
    "reader_notes": [{"ref": str, "status": str, "reason": str, "claims": TEXTS, "decisions": TEXTS}],
}
DESIGN = {
    "designer": AGENT,
    "items": [
        {
            "key": str,
            "type": str,
            "title": str,
            "parent": str,
            "claims": TEXTS,
            "origin": str,
            "content": {"kind": str},
            "technical_rationale": str,
            "acceptance_style": str,
            "fields": dict,
            "readiness": {"status": str, "rationale": str, "blocked_by": LINKS, "independent_of": LINKS},
        }
    ],
    "criteria": [
        {
            "key": str,
            "parent": str,
            "style": str,
            "text": str,
            "condition": str,
            "trigger": str,
            "expected_outcomes": TEXTS,
            "exceptions": TEXTS,
            "claims": TEXTS,
            "origin": str,
            "status": str,
            "rationale": str,
            "verification_approach": str,
        }
    ],
    "relations": [
        {"source": str, "target": str, "type": str, "status": str, "confidence": str, "reason": str}
    ],
    "questions": [
        {
            "key": str,
            "text": str,
            "impact": str,
            "alternatives": TEXTS,
            "blocking": bool,
            "affects": TEXTS,
            "reader_notes": TEXTS,
        }
    ],
    "dispositions": [{"claim": str, "status": str, "covered_by": TEXTS, "rationale": str}],
}
_REVIEWED = {
    "key": str,
    "verdict": str,
    "source_support": str,
    "notes": str,
    "task_sufficiency": str,
    "readiness_check": str,
    "readiness_notes": str,
    "invest": dict,
}
REVIEW = {
    "reviewer": AGENT,
    "sources_reread": [{"source_id": str}],
    "independent_obligations": [
        {
            **OBLIGATION,
            "disposition": str,
            "matched_claims": TEXTS,
            "covered_by": TEXTS,
            "rationale": str,
        }
    ],
    "visual_transcriptions": dict,
    "items": [_REVIEWED],
    "criteria": [_REVIEWED],
    "findings": [
        {
            "classification": str,
            "severity": str,
            "expected": str,
            "actual": str,
            "why": str,
            "impact": str,
            "recommendation": str,
            "affects": TEXTS,
            "gate": str,
            "review_status": str,
        }
    ],
    "duplicates": [{"assessment": str, "rationale": str}],
}
CHANGES = {
    "author": AGENT,
    "changes": [
        {
            "key": str,
            "op": str,
            "target": str,
            "targets": TEXTS,
            "rationale": str,
            "claim_refs": TEXTS,
            "into": [{"title": str, "type": str, "claim_refs": TEXTS, "criteria": TEXTS, "children": TEXTS}],
            "expected_outcomes": TEXTS,
            "exceptions": TEXTS,
            "affects": TEXTS,
            "readiness": {"status": str, "rationale": str, "blocked_by": LINKS, "independent_of": LINKS},
            "decision": str,
            "evidence": [dict],
            "supersedes_claims": TEXTS,
            "text": str,
            "category": str,
            "field": str,
            "parent": str,
            "title": str,
        }
    ],
}

_NAMES = {str: "text", int: "a whole number", bool: "true or false", dict: "an object", list: "a list"}


def _name(spec: Any) -> str:
    if isinstance(spec, tuple):
        return " or ".join(_name(s) for s in spec)
    return _NAMES[spec if isinstance(spec, type) else type(spec)]


def _fits(value: Any, spec: Any) -> bool:
    kind = spec if isinstance(spec, type) else type(spec)
    return isinstance(value, kind) and not (kind is int and isinstance(value, bool))


def shape_errors(value: Any, spec: Any, where: str = "payload") -> list[str]:
    """Every value of the wrong kind, with its path."""
    options = spec if isinstance(spec, tuple) else (spec,)
    chosen = next((s for s in options if _fits(value, s)), None)
    if chosen is None:
        got = "null" if value is None else _name(type(value)) if type(value) in _NAMES else "a number"
        return [f"{where}: must be {_name(spec)}, got {got}"]
    prefix = "" if where == "payload" else f"{where}."
    if isinstance(chosen, dict):
        return [
            error
            for name, inner in chosen.items()
            if value.get(name) is not None
            for error in shape_errors(value[name], inner, prefix + name)
        ]
    if isinstance(chosen, list):
        return [e for n, entry in enumerate(value) for e in shape_errors(entry, chosen[0], f"{where}[{n}]")]
    return []
