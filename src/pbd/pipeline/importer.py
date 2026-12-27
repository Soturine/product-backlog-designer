"""Deterministic import of an existing backlog for audit, comparison and refinement.

Supported inputs: a PBD canonical backlog (``kind: pbd.backlog``), the simple ``pbd.import`` JSON
format (``{"kind": "pbd.import", "items": [...]}``), a local Azure DevOps export and CSV (comma,
semicolon or tab) with ``id,type,title,parent`` columns plus optional ``description`` and
``acceptance_criteria``, or one title column per level. Unsupported formats are refused, and what
the draft cannot hold is listed in ``not_carried``.

Parsing is mechanical (types, hierarchy, list/table/Gherkin/line structure of acceptance text);
no meaning is inferred. Unknown work-item types fail closed unless an explicit type map is given.
Original values are preserved verbatim (``raw``) next to the normalized fields.
"""

from __future__ import annotations

import csv
import html
import io
import re
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from pbd.core.canonical import bytes_digest, loads_strict

TYPE_ALIASES = {
    "epic": "epic",
    "feature": "feature",
    "user story": "story",
    "story": "story",
    "historia": "story",
    "história de usuário": "story",
    "product backlog item": "story",
    "pbi": "story",
    "requirement": "story",
    "issue": "story",
    "enabler": "enabler",
    "spike": "spike",
    "bug": "bug",
    "task": "task",
    "tarefa": "task",
}
_KEY_SAFE = re.compile(r"[^A-Za-z0-9_.-]")
_GHERKIN_START = re.compile(
    r"^\s*(scenario|cenário|cenario|escenario|scenario outline|esquema do cenário)\b", re.IGNORECASE
)
_TAG = re.compile(r"</?[a-zA-Z][a-zA-Z0-9]*(?:\s[^<>]*)?/?>")
_TITLE_LEVEL = re.compile(r"title (\d+)$")
MAX_LISTED = 20
CSV_ALIASES = {
    "work item type": "type",
    "tipo": "type",
    "título": "title",
    "titulo": "title",
    "pai": "parent",
    "parent id": "parent",
    "descrição": "description",
    "acceptance criteria": "acceptance_criteria",
    "critérios de aceite": "acceptance_criteria",
}
_BULLET = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+")


class ImportError_(ValueError):
    """Backlog import refused (format, structure or unmapped type)."""


class _Blocks(HTMLParser):
    """Acceptance HTML as ordered blocks: table rows, list items and the text around them."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[tuple[str, str]] = []
        self.header_rows = 0
        self._buf: list[str] = []
        self._cell: list[str] | None = None
        self._row: list[str] | None = None
        self._row_is_header = False
        self._in_li = 0

    def flush(self) -> None:
        kind = "item" if self._in_li else "text"
        lines = ["".join(self._buf)] if self._in_li else "".join(self._buf).split("\n")
        self.blocks += [(kind, " ".join(line.split())) for line in lines if line.strip()]
        self._buf = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._cell is not None:
            if tag in ("br", "p", "div", "li", "ul", "ol"):
                self._cell.append(" ")
            return
        if tag in ("ul", "ol", "li", "table", "p", "div"):
            if tag in ("p", "div") and self._in_li:
                self._buf.append(" ")
            else:
                self.flush()
            self._in_li += tag == "li"
        elif tag == "tr":
            self._row, self._row_is_header = [], False
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []
            self._row_is_header = self._row_is_header or tag == "th"
        elif tag == "br":
            self._buf.append(" " if self._in_li else "\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th") and self._cell is not None and self._row is not None:
            self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif self._cell is not None:
            self._cell.append(" ")
        elif tag == "tr" and self._row is not None:
            if any(self._row):
                if self._row_is_header and all(kind != "row" for kind, _ in self.blocks):
                    self.header_rows += 1
                else:
                    self.blocks.append(("row", " | ".join(c for c in self._row if c)))
            self._row = None
        elif tag == "li" and self._in_li:
            self.flush()
            self._in_li -= 1
        elif tag in ("p", "div") and not self._in_li:
            self.flush()

    def handle_data(self, data: str) -> None:
        if self._cell is not None:
            self._cell.append(data)
        elif self._row is None:
            self._buf.append(data)

    def close(self) -> None:
        super().close()
        self.flush()


def parse_acceptance(value: str) -> tuple[str, list[str], dict[str, int]]:
    """Split acceptance text into raw criterion strings. Returns (style, criteria, counts)."""
    if not value or not value.strip():
        return "none", [], {"raw_rows": 0, "criteria": 0}
    if _TAG.search(value):
        parser = _Blocks()
        parser.feed(value)
        parser.close()
        kinds = {kind for kind, _ in parser.blocks}
        crits = [text for _, text in parser.blocks]
        if "row" in kinds:
            counts = {
                "raw_rows": len(crits) + parser.header_rows,
                "header_rows": parser.header_rows,
                "criteria": len(crits),
            }
            return "table" if kinds == {"row"} else "list", crits, counts
        if "item" in kinds:
            return "list", crits, {"raw_rows": len(crits), "criteria": len(crits)}
        text = "\n".join(crits)
    else:
        text = html.unescape(value)
    lines = [ln.rstrip() for ln in text.replace("\r", "").split("\n") if ln.strip()]
    if any(_GHERKIN_START.match(ln) for ln in lines):
        scenarios: list[list[str]] = []
        for ln in lines:
            if _GHERKIN_START.match(ln) or not scenarios:
                scenarios.append([ln.strip()])
            else:
                scenarios[-1].append(ln.strip())
        crits = [" / ".join(s) for s in scenarios]
        return "gherkin", crits, {"raw_rows": len(lines), "criteria": len(crits)}
    crits = [_BULLET.sub("", ln).strip() for ln in lines]
    return (
        "list" if any(_BULLET.match(ln) for ln in lines) else "prose",
        crits,
        {"raw_rows": len(lines), "criteria": len(crits)},
    )


class _Losses:
    """What the imported draft cannot hold, grouped, so nothing disappears without a line."""

    def __init__(self) -> None:
        self.rows: dict[str, dict[str, Any]] = {}

    def add(self, what: str, item: str | None, why: str, count: int = 1) -> None:
        if not count:
            return
        row = self.rows.setdefault(what, {"what": what, "count": 0, "items": [], "why": why})
        row["count"] += count
        if item is not None and item not in row["items"] and len(row["items"]) < MAX_LISTED:
            row["items"].append(item)

    def report(self) -> list[dict[str, Any]]:
        return [self.rows[k] for k in sorted(self.rows)]


def _canonical_type(native: str, type_map: dict[str, str]) -> str | None:
    key = native.strip().casefold()
    if key in type_map:
        return type_map[key]
    return TYPE_ALIASES.get(key)


def _key(prefix: str, native_id: str, always: bool = False) -> str:
    safe = _KEY_SAFE.sub("_", str(native_id))[:36] or "x"
    if always:
        return f"{prefix}-{safe}"
    return f"{prefix}{safe}" if not safe[0].isalpha() else safe


def _csv_text(data: bytes) -> str:
    from pbd.pipeline.extract import ExtractionError, decode_text

    try:
        return decode_text(data)[0]
    except ExtractionError as exc:
        raise ImportError_(f"CSV cannot be read as text: {exc}") from exc


def _rows_from_csv(data: bytes) -> list[dict[str, Any]]:
    text = _csv_text(data)
    header = text.lstrip("\n").split("\n", 1)[0]
    delimiter = max(",;\t", key=header.count)
    rows = []
    parents: dict[int, str] = {}
    for n, row in enumerate(csv.DictReader(io.StringIO(text), delimiter=delimiter), start=2):
        if row.get(None):
            raise ImportError_(
                f"CSV line {n} has more cells than columns; quote values that contain {delimiter!r}"
            )
        norm = {k.strip().casefold(): (v or "") for k, v in row.items() if k}
        norm = {CSV_ALIASES.get(k, k): v for k, v in norm.items()}
        levels = sorted((int(m.group(1)), k) for k in norm if (m := _TITLE_LEVEL.match(k)))
        filled = [(level, norm[k]) for level, k in levels if norm[k].strip()]
        if filled:  # a tracker query exported as a tree: one title column per level
            level, norm["title"] = filled[0]
            if not norm.get("parent"):
                above = [lv for lv in parents if lv < level]
                norm["parent"] = parents[max(above)] if above else ""
            parents = {lv: i for lv, i in parents.items() if lv < level} | {level: norm.get("id", "")}
        for _, k in levels:
            del norm[k]
        if any(norm.values()):
            rows.append(norm)
    if not rows or not {"id", "type", "title"} <= set(rows[0]):
        raise ImportError_("CSV must contain id, type and title columns")
    known = ("id", "type", "title", "parent", "description", "acceptance_criteria")
    return [
        {
            **{k: r.get(k, "") for k in known},
            "parent": r.get("parent") or None,
            "fields": {k: v for k, v in r.items() if k not in known and v != ""},
        }
        for r in rows
    ]


def _criterion_text(c: dict[str, Any]) -> str:
    """One readable line with every part of a structured criterion."""
    outcomes = "; ".join(c.get("expected_outcomes") or [])
    parts = [c.get("condition"), c.get("trigger"), c.get("text"), outcomes]
    text = " — ".join(dict.fromkeys(str(p) for p in parts if p))
    exceptions = "; ".join(c.get("exceptions") or [])
    return f"{text} ({exceptions})" if exceptions else text


def _rows_from_pbd(doc: dict[str, Any], losses: _Losses) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Rows for the common checks, plus the canonical parts an audit keeps as they are."""
    crits: dict[str, list[dict[str, Any]]] = {}
    for c in sorted(doc.get("criteria", []), key=lambda c: c.get("order", 0)):
        crits.setdefault(c["parent"], []).append(c)
    rows = [
        {
            "id": i["id"],
            "type": i["type"],
            "title": i["title"],
            "parent": i.get("parent"),
            "description": (i.get("description") or {}).get("value", ""),
            "acceptance_criteria": "".join(
                f"<li>{html.escape(_criterion_text(c))}</li>" for c in crits.get(i["id"], [])
            ),
            "fields": {k: v.get("value") for k, v in (i.get("fields") or {}).items() if "value" in v},
            "native_type": i.get("native_type"),
        }
        for i in doc.get("items", [])
    ]
    why = "the audit traces the backlog to the sources again; the originals stay in the baseline file"
    losses.add("claims", None, why, len(doc.get("claims") or []))
    losses.add("findings of the previous review", None, why, len(doc.get("findings") or []))
    for node in [*doc.get("items", []), *doc.get("criteria", [])]:
        if node.get("claim_refs"):
            losses.add("claim references", str(node.get("id")), why)
    for c in doc.get("criteria", []):
        if c.get("status") == "confirmed":
            losses.add(
                "confirmed status of criteria", str(c.get("id")), f"without a claim it is proposed; {why}"
            )
    canonical = {
        "items": doc.get("items", []),
        "criteria": [c for i in doc.get("items", []) for c in crits.get(i["id"], [])],
        **{k: doc.get(k) or [] for k in ("relations", "questions", "decisions")},
    }
    return rows, canonical


AZURE_FIELDS = {
    "Microsoft.VSTS.Common.Priority": "priority",
    "Microsoft.VSTS.Scheduling.StoryPoints": "story_points",
    "Microsoft.VSTS.Scheduling.Effort": "story_points",
    "Microsoft.VSTS.Scheduling.Size": "story_points",
    "Microsoft.VSTS.Scheduling.OriginalEstimate": "original_estimate",
    "Microsoft.VSTS.Common.Activity": "activity",
    "System.Tags": "tags",
    "Microsoft.VSTS.Common.Risk": "risk",
    "Microsoft.VSTS.Common.BusinessValue": "business_value",
    "Microsoft.VSTS.Common.TimeCriticality": "time_criticality",
    "Microsoft.VSTS.Common.ValueArea": "value_area",
}
AZURE_BODY = {
    "System.Title",
    "System.WorkItemType",
    "System.Id",
    "System.Rev",
    "System.Description",
    "Microsoft.VSTS.Common.AcceptanceCriteria",
}


def _rows_from_azure(path: Path) -> tuple[list[dict[str, Any]], list[tuple[str, str]], list[str]]:
    """Rows, predecessor links (source, target) and notes of a local Azure DevOps export."""
    from pbd.integrations.azure.snapshot import SnapshotError, load_snapshot

    try:
        snap = load_snapshot(path, {"organization": "unknown", "project": "unknown"})
    except SnapshotError as exc:
        raise ImportError_(f"Azure DevOps export refused: {exc}") from exc
    rows, links = [], []
    for wi in snap["items"]:
        fields = wi["fields"]
        if fields is None:
            raise ImportError_(
                f"work item {wi['id']} has no fields; export the work item details, not only IDs"
            )
        repro = fields.get("Microsoft.VSTS.TCM.ReproSteps")
        described = fields.get("System.Description")
        used = AZURE_BODY | ({"Microsoft.VSTS.TCM.ReproSteps"} if not described else set())
        rows.append(
            {
                "id": str(wi["id"]),
                "type": wi["type"],
                "title": fields.get("System.Title", ""),
                "parent": str(wi["parent"]) if wi["parent"] else None,
                "description": described or repro or "",
                "acceptance_criteria": fields.get("Microsoft.VSTS.Common.AcceptanceCriteria") or "",
                "fields": {AZURE_FIELDS.get(k, k): v for k, v in fields.items() if k not in used},
            }
        )
        for rel in wi["relations"] or []:
            other = str(rel.get("url", "")).rstrip("/").rsplit("/", 1)[-1]
            if rel.get("rel") == "System.LinkTypes.Dependency-Reverse":
                links.append((other, str(wi["id"])))
            elif rel.get("rel") == "System.LinkTypes.Dependency-Forward":
                links.append((str(wi["id"]), other))
    return rows, list(dict.fromkeys(links)), list(snap["notes"])


_ROW_KEYS = {"id", "type", "title", "parent", "description", "acceptance_criteria", "fields", "native_type"}


def _record_losses(row: dict[str, Any], native_id: str, fmt: str, losses: _Losses) -> None:
    from pbd.pipeline.design import ALLOWED_FIELDS

    kept = "the draft has no place for it; the value stays in the imported file"
    for name, value in (row.get("fields") or {}).items():
        if name not in ALLOWED_FIELDS and value not in (None, "", [], {}):
            losses.add(f"field {name}", native_id, kept)
    if fmt == "pbd.import":
        for name in sorted(set(row) - _ROW_KEYS):
            if row[name] not in (None, "", [], {}):
                losses.add(f"property {name}", native_id, kept)


def load_backlog(
    path: Path, type_map: dict[str, str] | None = None, label: str = "baseline"
) -> dict[str, Any]:
    """Return a normalized import: items, criteria (raw), notes and the source digest."""
    path = Path(path)
    data = path.read_bytes()
    type_map = {k.casefold(): v for k, v in (type_map or {}).items()}
    losses = _Losses()
    canonical: dict[str, Any] | None = None
    links: list[tuple[str, str]] = []
    notes: list[str] = []
    if path.suffix.lower() == ".csv":
        rows, fmt = _rows_from_csv(data), "csv"
    elif path.suffix.lower() == ".json":
        doc = loads_strict(data)
        if isinstance(doc, dict) and doc.get("kind") == "pbd.backlog":
            rows, canonical = _rows_from_pbd(doc, losses)
            fmt = "pbd.backlog"
        elif isinstance(doc, dict) and doc.get("kind") == "pbd.import" and isinstance(doc.get("items"), list):
            rows, fmt = doc["items"], "pbd.import"
        elif isinstance(doc, dict) and isinstance(doc.get("workItems"), list) and "value" not in doc:
            raise ImportError_(
                "this is a WIQL result: it has only IDs. Export the work item details "
                '(a page with "value" and the fields of each item) or a CSV of the query'
            )
        elif isinstance(doc, dict) and (
            str(doc.get("kind", "")).startswith("pbd.azure-snapshot") or isinstance(doc.get("value"), list)
        ):
            rows, links, notes = _rows_from_azure(path)
            fmt = "azure"
        else:
            raise ImportError_(
                "JSON backlog must be kind pbd.backlog or pbd.import, or a local Azure DevOps export"
            )
    else:
        raise ImportError_(
            f"unsupported backlog format {path.suffix!r}; use .json (pbd.backlog, pbd.import or an Azure "
            "DevOps export) or .csv"
        )
    unknown = sorted(
        {str(r.get("type")) for r in rows if _canonical_type(str(r.get("type", "")), type_map) is None}
    )
    if unknown:
        raise ImportError_(
            f"unmapped work-item types {unknown}; pass an explicit type map (native type -> "
            "epic|feature|story|enabler|spike|bug|task)"
        )
    ids = [str(r.get("id", "")).strip() for r in rows]
    if any(not i for i in ids) or len(set(ids)) != len(ids):
        raise ImportError_("every imported item needs a unique, non-empty id")
    prefix = "L" if label == "left" else "R" if label == "right" else "I"
    keys = {i: _key(prefix, i, always=label in ("left", "right")) for i in ids}
    if len(set(keys.values())) != len(keys):
        raise ImportError_("imported ids collide after key normalization")
    items, criteria = [], []
    for row in rows:
        native_id = str(row["id"]).strip()
        parent = str(row.get("parent")).strip() if row.get("parent") not in (None, "") else None
        if parent is not None and parent not in keys:
            notes.append(f"{native_id}: parent {parent} not in the imported set (kept as a root item)")
            parent = None
        _record_losses(row, native_id, fmt, losses)
        style, crits, counts = parse_acceptance(str(row.get("acceptance_criteria") or ""))
        items.append(
            {
                "key": keys[native_id],
                "native_id": native_id,
                "native_type": str(row.get("native_type") or row["type"]),
                "type": _canonical_type(str(row["type"]), type_map),
                "title": str(row.get("title", "")),
                "parent": keys[parent] if parent else None,
                "description_raw": str(row.get("description") or ""),
                "fields_raw": row.get("fields") or {},
                "acceptance_raw": str(row.get("acceptance_criteria") or ""),
                "acceptance_style": style,
                "acceptance_counts": counts,
            }
        )
        for n, text in enumerate(crits, start=1):
            criteria.append(
                {
                    "key": f"{keys[native_id]}.AC{n}",
                    "parent": keys[native_id],
                    "raw": text,
                    "style": "gherkin" if style == "gherkin" else "table" if style == "table" else "list",
                }
            )
    if canonical is not None:
        # one entry per original criterion, in the order parse_acceptance numbered them
        if len(criteria) != len(canonical["criteria"]):
            raise ImportError_("a criterion of the baseline has no text, condition, trigger or outcome")
        for entry, original in zip(criteria, canonical["criteria"], strict=True):
            entry["id"] = original.get("id")
    inside = [(keys[a], keys[b]) for a, b in links if a in keys and b in keys]
    losses.add(
        "dependency links to items outside the file",
        None,
        "the other item is not here",
        len(links) - len(inside),
    )
    return {
        "kind": "pbd.imported-backlog",
        "label": label,
        "format": fmt,
        "source_file": path.name,
        "digest": bytes_digest(data),
        "items": items,
        "criteria": criteria,
        "notes": notes,
        "links": [{"type": "predecessor", "source": a, "target": b} for a, b in inside],
        "not_carried": losses.report(),
        **({"canonical": canonical} if canonical is not None else {}),
    }
