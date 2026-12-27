"""Importing a backlog keeps what it can represent and says what it cannot (CQ-01, CQ-10)."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from pbd.pipeline import refine
from pbd.pipeline.design import submit_claims
from pbd.pipeline.finalize import finalize
from pbd.pipeline.importer import ImportError_, load_backlog, parse_acceptance
from pbd.pipeline.review import submit_review
from pbd.pipeline.run import Run, normalize_request, start
from tests.pipeline.helpers import claims_payload, designed_run, make_workspace, read_all
from tests.pipeline.test_review_finalize import review_payload

SOURCES = [("prd.md", "functional"), ("decisoes", "decision")]


@pytest.fixture(scope="module")
def original(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    run = designed_run(tmp_path_factory.mktemp("orig"), title="Horta")
    submit_review(run, review_payload(run))
    finalize(run)
    doc: dict[str, Any] = json.loads(run.path("output/backlog.json").read_text("utf-8"))
    keys = {
        k: i for i, k in json.loads(run.path("stages/backlog.draft.json").read_text("utf-8"))["keys"].items()
    }
    changes = [
        {
            "key": "A",
            "op": "update_criterion",
            "target": keys["AC2"],
            "exceptions": ["reserva do próprio membro"],
            "verification_approach": "teste de API",
            "rationale": "r",
        },
        {
            "key": "B",
            "op": "set_criterion_status",
            "target": keys["AC1"],
            "status": "blocked",
            "rationale": "espera decisão",
        },
    ]
    plan = refine.plan(doc, {"author": {"agent": "a"}, "changes": changes})
    out: dict[str, Any] = refine.apply(doc, plan, ["all"], plan["plan_digest"])["backlog"]
    story, task = keys["US2"], keys["T1"]
    out["relations"] = [
        {
            "id": "PBD-REL-0000000000AA",
            "type": "predecessor",
            "source": task,
            "target": story,
            "status": "confirmed",
            "reason": "disponibilidade antes da consulta",
        }
    ]
    return out


def _audit(tmp: Path, baseline: Any, name: str = "baseline.json") -> Run:
    ws = make_workspace(tmp)
    data = baseline if isinstance(baseline, bytes) else json.dumps(baseline).encode()
    (ws / name).write_bytes(data)
    run = start(tmp / "out", ws, SOURCES, normalize_request(mode="audit", synthetic=True), baselines=[name])
    read_all(run)
    submit_claims(run, claims_payload(run))
    return run


def test_a_canonical_baseline_is_audited_as_it_is(tmp_path: Path, original: dict[str, Any]) -> None:
    draft = _audit(tmp_path, original).read("stages/backlog.draft.json")
    before = {i["id"]: i for i in original["items"]}
    after = {i["id"]: i for i in draft["items"]}
    assert set(after) == set(before)
    for iid, item in after.items():
        for name in ("title", "type", "parent", "description", "content", "acceptance_style", "readiness"):
            assert item.get(name) == before[iid].get(name), name
        assert item["origin"] == "imported" and item["claim_refs"] == []
    crits = {c["id"]: c for c in draft["criteria"]}
    for c in original["criteria"]:
        kept = crits[c["id"]]
        for name in (
            "visible_id",
            "order",
            "style",
            "text",
            "condition",
            "trigger",
            "expected_outcomes",
            "exceptions",
            "verification_approach",
        ):
            assert kept.get(name) == c.get(name), name
        assert kept["status"] == ("proposed" if c["status"] == "confirmed" else c["status"])
    assert draft["relations"] == original["relations"]
    assert [q["id"] for q in draft["questions"]] == [q["id"] for q in original["questions"]]


def test_what_the_audit_does_not_carry_is_listed(tmp_path: Path, original: dict[str, Any]) -> None:
    doc = copy.deepcopy(original)
    run = _audit(tmp_path, doc)
    report = {n["what"]: n for n in run.read("stages/baseline.json")["not_carried"]}
    assert report["claims"]["count"] == len(doc["claims"])
    assert report["claim references"]["count"] > 0 and report["confirmed status of criteria"]["count"] == 3
    assert any("not carried" in x and "claims" in x for x in run.state.manifest["limitations"])


def test_every_field_the_model_cannot_hold_is_named(tmp_path: Path) -> None:
    rows = [
        {"id": "1", "type": "Epic", "title": "Canteiros", "links": ["2"]},
        {
            "id": "2",
            "type": "User Story",
            "title": "Reservar",
            "parent": "1",
            "fields": {"priority": 1, "assigned_to": "alguém", "severity": "alta"},
        },
    ]
    path = tmp_path / "b.json"
    path.write_text(json.dumps({"kind": "pbd.import", "items": rows}), encoding="utf-8")
    lost = {n["what"]: n for n in load_backlog(path)["not_carried"]}
    assert lost["field assigned_to"]["items"] == ["2"] and lost["field severity"]["count"] == 1
    assert lost["property links"]["items"] == ["1"]
    assert "field priority" not in lost


def test_acceptance_text_around_a_list_or_table_is_kept(tmp_path: Path) -> None:
    html = (
        "<p>Só membros ativos.</p><ul><li>Reserva criada<ul><li>e notificada</li></ul></li></ul>"
        "<div>Prazo: 24h</div>"
    )
    assert parse_acceptance(html)[1] == ["Só membros ativos.", "Reserva criada", "e notificada", "Prazo: 24h"]
    mixed = "<table><tr><th>Dado</th></tr><tr><td>a</td></tr></table><p>Exceto feriados</p>"
    assert parse_acceptance(mixed)[1] == ["a", "Exceto feriados"]
    assert parse_acceptance("saldo < 5 e prazo > 3")[1] == ["saldo < 5 e prazo > 3"]


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "cp1252", "utf-16"])
def test_a_spreadsheet_csv_from_brazil_opens(tmp_path: Path, encoding: str) -> None:
    path = tmp_path / "b.csv"
    path.write_bytes(
        "id;type;title;parent\n1;Epic;Reservação;\n2;História de usuário;Reservar;1\n".encode(encoding)
    )
    items = load_backlog(path)["items"]
    assert [i["title"] for i in items] == ["Reservação", "Reservar"] and items[1]["parent"] == items[0]["key"]


def test_azure_query_csv_with_title_levels(tmp_path: Path) -> None:
    path = tmp_path / "q.csv"
    path.write_text(
        "ID,Work Item Type,Title 1,Title 2,Title 3,Acceptance Criteria\n"
        "1,Epic,Canteiros,,,\n2,Feature,,Reservas,,\n3,User Story,,,Reservar,<ul><li>ok</li></ul>\n"
        "4,Feature,,Relatórios,,\n",
        encoding="utf-8",
    )
    out = load_backlog(path)
    by_id = {i["native_id"]: i for i in out["items"]}
    assert by_id["3"]["parent"] == by_id["2"]["key"] and by_id["4"]["parent"] == by_id["1"]["key"]
    assert by_id["3"]["title"] == "Reservar" and len(out["criteria"]) == 1


def test_a_csv_row_with_more_cells_than_columns_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "b.csv"
    path.write_text("id,type,title\n1,Epic,Reservas, turnos e filas\n", encoding="utf-8")
    with pytest.raises(ImportError_, match="line 2"):
        load_backlog(path)


def _work_item(wid: int, kind: str, title: str, parent: int | None = None, **fields: Any) -> dict[str, Any]:
    base = "https://dev.azure.example/o/p/_apis/wit/workItems/"
    rels = [{"rel": "System.LinkTypes.Hierarchy-Reverse", "url": f"{base}{parent}"}] if parent else []
    return {
        "id": wid,
        "rev": 3,
        "fields": {"System.WorkItemType": kind, "System.Title": title, **fields},
        "relations": rels,
    }


def test_an_azure_export_is_a_baseline(tmp_path: Path) -> None:
    base = "https://dev.azure.example/o/p/_apis/wit/workItems/"
    story = _work_item(
        12,
        "User Story",
        "Reservar",
        11,
        **{
            "System.Description": "<p>Texto</p>",
            "Microsoft.VSTS.Common.AcceptanceCriteria": "<ul><li>ok</li></ul>",
            "Microsoft.VSTS.Scheduling.StoryPoints": 3,
            "Microsoft.VSTS.Common.Priority": 2,
            "Custom.Canal": "app",
        },
    )
    later = _work_item(13, "User Story", "Consultar", 11)
    later["relations"].append({"rel": "System.LinkTypes.Dependency-Reverse", "url": f"{base}12"})
    page = {"count": 3, "value": [_work_item(11, "Epic", "Canteiros"), story, later]}
    run = _audit(tmp_path, page, "azure.json")
    imported = run.read("stages/baseline.json")
    assert imported["format"] == "azure"
    draft = run.read("stages/backlog.draft.json")
    items = {i["external_refs"][0]["native_id"]: i for i in draft["items"]}
    assert items["12"]["parent"] == items["11"]["id"]
    assert (
        items["12"]["fields"]["story_points"]["value"] == 3
        and items["12"]["fields"]["priority"]["value"] == 2
    )
    assert len(draft["criteria"]) == 1
    rel = draft["relations"][0]
    assert (rel["type"], rel["source"], rel["target"]) == (
        "predecessor",
        items["12"]["id"],
        items["13"]["id"],
    )
    assert "field Custom.Canal" in {n["what"] for n in imported["not_carried"]}


def test_a_wiql_result_without_fields_says_what_is_missing(tmp_path: Path) -> None:
    path = tmp_path / "wiql.json"
    path.write_text(json.dumps({"queryType": "flat", "workItems": [{"id": 1, "url": "u"}]}), encoding="utf-8")
    with pytest.raises(ImportError_, match="only IDs"):
        load_backlog(path)
