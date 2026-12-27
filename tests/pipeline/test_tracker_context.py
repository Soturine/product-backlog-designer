"""What someone who only sees the tracker gets: why work waits, and only work that is still wanted."""

from __future__ import annotations

from typing import Any

from pbd.pipeline import refine
from pbd.profiles import load_profile
from pbd.render.exports import azure_package
from tests.pipeline.test_disputed_readiness import _id, disputed  # noqa: F401
from tests.pipeline.test_evolution import _by_key, _clean, _supersede_c3, base  # noqa: F401

DESCRIPTION, ACCEPTANCE = "System.Description", "Microsoft.VSTS.Common.AcceptanceCriteria"


def _package(backlog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    package, _ = azure_package(backlog, load_profile("azure-agile"))
    return {w["pbd_id"]: w["fields"] for w in package["work_items"]}


def test_waiting_work_says_why_in_the_tracker(disputed: Any) -> None:  # noqa: F811
    backlog = disputed[0]
    fields = _package(backlog)
    questions = {q["id"]: q["text"] for q in backlog["questions"]}
    for item in backlog["items"]:
        text = fields[item["id"]][DESCRIPTION]
        readiness = item.get("readiness") or {}
        for ref in readiness.get("blocked_by", []):
            assert questions.get(ref["ref"], "") in text
        if readiness.get("status") == "blocked":
            assert "Bloqueado" in text and readiness["rationale"] in text
    ready = [i for i in backlog["items"] if (i.get("readiness") or {}).get("status") == "ready"]
    waiting = [i["id"] for i in ready if "Prontidão" in fields[i["id"]][DESCRIPTION]]
    assert len(waiting) == 1 and "Contestado pelo revisor" in fields[waiting[0]][DESCRIPTION]
    assert "modelo ainda indefinido" in fields[waiting[0]][DESCRIPTION]


def test_replaced_work_is_not_created_and_earlier_changes_stay(base: dict[str, Any]) -> None:  # noqa: F811
    """Two revisions in a row: the package is the whole effective backlog, not the last delta (XL-07)."""
    first = {
        "author": {"agent": "editor", "model": "test-model"},
        "changes": [
            {
                "key": "R1",
                "op": "update_title",
                "target": _by_key(base, "US1"),
                "value": "Reservar um canteiro livre",
                "rationale": "wording",
            }
        ],
    }
    start = _clean(base)
    plan = refine.plan(start, first)
    revised = refine.apply(start, plan, ["all"], plan["plan_digest"])["backlog"]
    plan = refine.plan(revised, _supersede_c3(base))
    evolved = refine.apply(revised, plan, ["all"], plan["plan_digest"])["backlog"]

    fields = _package(evolved)
    assert fields[_by_key(base, "US1")]["System.Title"] == "Reservar um canteiro livre"
    gone = _by_key(base, "US2")
    assert gone in _package(revised) and gone not in fields
    ac4 = next(c for c in evolved["criteria"] if c["id"] == _by_key(base, "AC4"))
    assert not any(ac4["expected_outcomes"][0] in f.get(ACCEPTANCE, "") for f in fields.values())
    package, _ = azure_package(evolved, load_profile("azure-agile"))
    assert any(gone in note for note in package["limitations"])
