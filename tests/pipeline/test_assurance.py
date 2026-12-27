"""Defects where the backlog looked more certain than its sources (CQ-03, CQ-07, XL-02, PBD-S1)."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from pbd.pipeline import refine
from pbd.pipeline.design import submit_claims, submit_design
from pbd.pipeline.evolution import diff_sources
from pbd.pipeline.finalize import finalize
from pbd.pipeline.modes import clarify
from pbd.pipeline.reading import submit_ledger
from pbd.pipeline.review import submit_review, validate_review
from pbd.pipeline.run import Run, RunError, normalize_request, start
from tests.pipeline.helpers import (
    claims_payload,
    design_payload,
    designed_run,
    ledger,
    make_workspace,
    read_all,
    src_id,
)
from tests.pipeline.test_review_finalize import review_payload


# ------------------------------------------------------------------ what a reader could not settle
def _run_with_notes(tmp: Path) -> Run:
    ws = make_workspace(tmp)
    req = normalize_request(synthetic=True)
    run = start(tmp / "out", ws, [("prd.md", "functional"), ("decisoes", "decision")], req)
    original = submit_ledger

    def with_notes(r: Run, doc: dict[str, Any]) -> Any:
        if doc["reader"]["agent"] == "reader-prd":
            doc["ambiguities"] = [
                {
                    "text": "Duração da temporada não definida",
                    "locator": {"member": "prd.md", "line_start": 4},
                    "quote": "para uma temporada",
                }
            ]
            doc["exclusions"] = [
                {
                    "text": "Sem pagamentos",
                    "locator": {"member": "prd.md", "line_start": 10},
                    "quote": "não fazem parte desta versão",
                }
            ]
        return original(r, doc)

    import tests.pipeline.helpers as h

    h.submit_ledger = with_notes  # type: ignore[attr-defined]
    try:
        read_all(run)
    finally:
        h.submit_ledger = original  # type: ignore[attr-defined]
    return run


def _notes(run: Run) -> list[dict[str, Any]]:
    p = src_id(run, "prd.md")
    return [
        {"ref": f"{p}:ambiguity:1", "status": "QUESTION", "reason": "Define o limite da reserva."},
        {"ref": f"{p}:exclusion:1", "status": "CLAIM", "claims": ["C6"]},
    ]


def test_reader_ambiguities_and_exclusions_cannot_be_dropped_in_silence(tmp_path: Path) -> None:
    run = _run_with_notes(tmp_path)
    p = src_id(run, "prd.md")
    listed = {n["ref"] for n in json.loads(run.path("work-order.json").read_text("utf-8"))["reader_notes"]}
    assert listed == {f"{p}:ambiguity:1", f"{p}:exclusion:1"}
    with pytest.raises(RunError) as err:
        submit_claims(run, claims_payload(run))
    assert f"{p}:ambiguity:1" in str(err.value) and f"{p}:exclusion:1" in str(err.value)

    bad = [{"ref": f"{p}:ambiguity:1", "status": "DISMISSED"}, {**_notes(run)[1], "claims": ["C99"]}]
    with pytest.raises(RunError) as err:
        submit_claims(run, {**claims_payload(run), "reader_notes": bad})
    assert "reason" in str(err.value) and "C99" in str(err.value)


def test_an_ambiguity_kept_as_a_question_reaches_the_backlog_with_its_evidence(tmp_path: Path) -> None:
    run = _run_with_notes(tmp_path)
    submit_claims(run, {**claims_payload(run), "reader_notes": _notes(run)})
    payload = design_payload()
    with pytest.raises(RunError, match="ambiguity:1"):
        submit_design(run, payload)
    payload["questions"][0]["reader_notes"] = [f"{src_id(run, 'prd.md')}:ambiguity:1"]
    submit_design(run, payload)
    question = run.read("stages/backlog.draft.json")["questions"][0]
    assert question["evidence"][0]["summary"] == "para uma temporada"
    assert question["evidence"][0]["locator"]["line_start"] == 4


def test_a_claim_read_only_by_page_does_not_crash(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / "mapa.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 32)
    run = start(tmp_path / "out", ws, [("mapa.png", "functional")], normalize_request(synthetic=True))
    member = {
        "path": "mapa.png",
        "status": "read",
        "visual_transcription": {"method": "agent_vision", "model": "m", "text": "Canteiro 7 é adaptado"},
    }
    ob = {
        "key": "V1",
        "text": "Canteiro adaptado",
        "category": "functional",
        "locator": {"member": "mapa.png", "section": "legenda"},
        "quote": "Canteiro 7 é adaptado",
    }
    submit_ledger(run, ledger(run, "mapa.png", [member], [ob]))
    ref = f"{src_id(run, 'mapa.png')}:V1"
    out = submit_claims(
        run,
        {
            "orchestrator": {"agent": "o", "model": "m"},
            "claims": [{"key": "C1", "text": "O canteiro 7 é adaptado.", "sources": [ref]}],
        },
    )
    assert out["claims"] == 1


# --------------------------------------------------------------------- gates and confirmed findings
def _finding(**over: Any) -> dict[str, Any]:
    return {
        "classification": "confirmed_gap",
        "severity": "high",
        "gate": "G02",
        "affects": ["US1"],
        "expected": "cancelamento",
        "actual": "ausente",
        "why": "a fonte pede",
        "impact": "membro não cancela",
        "recommendation": "incluir",
        **over,
    }


def _gates(tmp_path: Path, **review: Any) -> dict[str, dict[str, Any]]:
    run = designed_run(tmp_path)
    submit_review(run, {**review_payload(run), **review})
    finalize(run)
    doc = json.loads(run.path("output/gates.json").read_text("utf-8"))
    return {g["id"]: g for g in doc["gates"]}


@pytest.mark.parametrize("gate", ["G02", "G04", "G06"])
def test_a_confirmed_serious_finding_fails_the_gate_it_names(tmp_path: Path, gate: str) -> None:
    gates = _gates(tmp_path, findings=[_finding(gate=gate)])
    assert gates[gate]["status"] == "FAIL"
    assert "cancelamento" in gates[gate]["reason"]


def test_candidate_and_minor_findings_do_not_fail_a_gate_but_are_said(tmp_path: Path) -> None:
    gates = _gates(
        tmp_path, findings=[_finding(review_status="candidate"), _finding(severity="low", gate="G06")]
    )
    assert gates["G02"]["status"] == "PASS"
    assert gates["G06"]["status"] == "PASS" and "1 confirmed minor finding" in gates["G06"]["reason"]


def test_a_task_that_fails_the_review_is_not_a_clean_run(tmp_path: Path) -> None:
    run = designed_run(tmp_path)
    review = review_payload(run)
    for e in review["items"]:
        if e["key"] == "T1":
            e.update(verdict="fail", notes="não verifica a regra")
    submit_review(run, review)
    finalize(run)
    gates = {g["id"]: g for g in json.loads(run.path("output/gates.json").read_text("utf-8"))["gates"]}
    assert gates["G07"]["status"] == "FAIL" and "T1" in gates["G07"]["reason"]


def test_the_reviewer_may_cite_what_only_the_picture_shows(tmp_path: Path) -> None:
    run = designed_run(tmp_path)
    review = review_payload(run)
    p = src_id(run, "prd.md")
    ob = copy.deepcopy(review["independent_obligations"][0])
    ob.update(
        key="FIG", quote="Setor norte irrigado", locator={"source_id": p, "member": "prd.md", "page": 2}
    )
    review["independent_obligations"].append(ob)
    assert any("transcription" in e for e in validate_review(run, review))
    review["visual_transcriptions"] = {f"{p}/prd.md": "Figura 1: Setor norte irrigado"}
    assert validate_review(run, review) == []


# ---------------------------------------------------------------------------- coverage and lineage
@pytest.fixture(scope="module")
def base(tmp_path_factory: pytest.TempPathFactory) -> tuple[dict[str, Any], dict[str, str]]:
    run = designed_run(tmp_path_factory.mktemp("assure"), title="Horta")
    submit_review(run, review_payload(run))
    finalize(run)
    keys = json.loads(run.path("stages/backlog.draft.json").read_text("utf-8"))["keys"]
    return json.loads(run.path("output/backlog.json").read_text("utf-8")), {k: i for i, k in keys.items()}


def _plan(backlog: dict[str, Any], *changes: dict[str, Any]) -> dict[str, Any]:
    rows = [{"key": f"K{n}", "rationale": "porque sim", **c} for n, c in enumerate(changes, 1)]
    return refine.plan(backlog, {"author": {"agent": "a"}, "changes": rows})


def _apply(backlog: dict[str, Any], *changes: dict[str, Any]) -> dict[str, Any]:
    p = _plan(backlog, *changes)
    out: dict[str, Any] = refine.apply(backlog, p, ["all"], p["plan_digest"])["backlog"]
    return out


@pytest.mark.parametrize("status", ["superseded", "out_of_scope"])
def test_a_claim_is_not_covered_by_a_criterion_nobody_will_build(base: Any, status: str) -> None:
    backlog, ids = base
    change = {"op": "set_criterion_status", "target": ids["AC3"], "status": status}
    with pytest.raises(refine.RefineError, match="covered only by inactive work"):
        _plan(backlog, change)
    out = _apply(
        backlog,
        change,
        {"op": "set_disposition", "target": ids["C5"], "status": "NOT_COVERED"},
    )
    claim = next(c for c in out["claims"] if c["id"] == ids["C5"])
    assert claim["disposition"] == {"status": "NOT_COVERED", "rationale": "porque sim"}


def test_set_disposition_needs_active_work_that_traces_the_claim(base: Any) -> None:
    backlog, ids = base
    for covered_by in ([], ["PBD-STORY-NOPE"], [ids["AC4"]]):
        change = {
            "op": "set_disposition",
            "target": ids["C5"],
            "status": "COVERED",
            "covered_by": covered_by,
        }
        with pytest.raises(refine.RefineError):
            _plan(backlog, change)


def test_a_split_carries_criteria_tasks_and_coverage_to_the_parts(base: Any) -> None:
    backlog, ids = base
    into = [
        {"title": "Reservar canteiro livre", "claim_refs": [ids["C1"], ids["C5"]]},
        {"title": "Recusar canteiro ocupado", "claim_refs": [ids["C2"]]},
    ]
    out = _apply(backlog, {"op": "split_item", "target": ids["US1"], "into": into})
    parts = {i["title"]: i["id"] for i in out["items"] if i.get("lineage")}
    owner = {c["id"]: c["parent"] for c in out["criteria"]}
    assert owner[ids["AC1"]] == owner[ids["AC3"]] == parts["Reservar canteiro livre"]
    assert owner[ids["AC2"]] == parts["Recusar canteiro ocupado"]
    assert (
        next(i for i in out["items"] if i["id"] == ids["T1"])["parent"] == parts["Recusar canteiro ocupado"]
    )
    c1 = next(c for c in out["claims"] if c["id"] == ids["C1"])
    assert c1["disposition"]["covered_by"] == sorted([parts["Reservar canteiro livre"], ids["AC1"]])
    assert [c["visible_id"] for c in out["criteria"] if c["parent"] == parts["Reservar canteiro livre"]] == [
        "CA-01",
        "CA-02",
    ]


def test_a_split_that_would_orphan_a_criterion_is_refused_until_assigned(base: Any) -> None:
    backlog, ids = base
    into: list[dict[str, Any]] = [
        {"title": "Reservar", "claim_refs": [ids["C1"]]},
        {"title": "Recusar", "claim_refs": [ids["C2"]]},
    ]
    with pytest.raises(refine.RefineError, match=ids["AC3"]):
        _plan(backlog, {"op": "split_item", "target": ids["US1"], "into": into})
    into[0]["criteria"] = [ids["AC3"]]
    out = _apply(backlog, {"op": "split_item", "target": ids["US1"], "into": into})
    part = next(i for i in out["items"] if i["title"] == "Reservar")
    assert ids["C5"] in part["claim_refs"]


def test_a_merge_keeps_every_criterion_with_a_stable_id(base: Any) -> None:
    backlog, ids = base
    out = _apply(
        backlog, {"op": "merge_items", "targets": [ids["US1"], ids["US2"]], "title": "Reservas do membro"}
    )
    merged = next(i for i in out["items"] if i.get("lineage"))
    mine = [c for c in out["criteria"] if c["parent"] == merged["id"]]
    assert {c["id"] for c in mine} == {ids[k] for k in ("AC1", "AC2", "AC3", "AC4")}
    assert [c["visible_id"] for c in mine] == ["CA-01", "CA-02", "CA-03", "CA-04"]
    assert next(i for i in out["items"] if i["id"] == ids["T1"])["parent"] == merged["id"]


def test_criterion_exceptions_and_verification_can_be_refined(base: Any) -> None:
    backlog, ids = base
    out = _apply(
        backlog,
        {
            "op": "update_criterion",
            "target": ids["AC2"],
            "exceptions": ["temporada encerrada"],
            "verification_approach": "teste de API",
        },
    )
    crit = next(c for c in out["criteria"] if c["id"] == ids["AC2"])
    assert crit["exceptions"] == ["temporada encerrada"] and crit["verification_approach"] == "teste de API"


# ------------------------------------------------------------------------------- repeated outcomes
def test_rules_with_the_same_outcome_and_different_conditions_are_not_a_template(tmp_path: Path) -> None:
    ws = make_workspace(tmp_path)
    run = start(
        tmp_path / "out",
        ws,
        [("prd.md", "functional"), ("decisoes", "decision")],
        normalize_request(synthetic=True),
    )
    read_all(run)
    submit_claims(run, claims_payload(run))
    payload = design_payload()
    rules = [("o canteiro está em manutenção", "10"), ("o membro está suspenso", "20"), ("a cota é 3", "3")]
    for n, (condition, _) in enumerate(rules):
        payload["criteria"].append(
            {
                "key": f"R{n}",
                "parent": "US1",
                "condition": condition,
                "trigger": "o membro solicita a reserva",
                "expected_outcomes": ["nenhuma reserva é criada e o motivo é exibido"],
                "claims": ["C2"],
            }
        )
    clones = copy.deepcopy(payload)
    submit_design(run, payload)

    other = tmp_path / "b"
    other.mkdir()
    ws2 = make_workspace(other)
    run2 = start(
        other / "out",
        ws2,
        [("prd.md", "functional"), ("decisoes", "decision")],
        normalize_request(synthetic=True),
    )
    read_all(run2)
    submit_claims(run2, claims_payload(run2))
    for c in clones["criteria"]:
        if c["key"].startswith("R"):
            c["condition"] = "a reserva é recusada"
    with pytest.raises(RunError, match="templated criteria"):
        submit_design(run2, clones)


# ------------------------------------------------------------------------------------- projections
def test_clarify_shows_the_alternatives_and_only_what_is_still_open(base: Any) -> None:
    backlog = copy.deepcopy(base[0])
    backlog["questions"][0]["alternatives"] = ["6 meses", "12 meses"]
    finding = {
        "id": "PBD-FINDING-000000000001",
        "classification": "question",
        "severity": "high",
        "review_status": "resolved",
        "affects": [],
        "expected": "e",
        "actual": "a",
        "recommendation": "r",
    }
    backlog["findings"] = [
        finding,
        {**finding, "id": "PBD-FINDING-000000000002", "review_status": "confirmed"},
    ]
    doc = clarify(backlog)
    assert doc["questions"][0]["options"] == ["6 meses", "12 meses"]
    assert [d["finding"] for d in doc["decisions"]] == ["PBD-FINDING-000000000002"]


def _versions(tmp_path: Path, name: str, old: bytes, new: bytes) -> dict[str, Any]:
    for side, data in (("old", old), ("new", new)):
        (tmp_path / side).mkdir()
        (tmp_path / side / name).write_bytes(data)
    out: dict[str, Any] = diff_sources(tmp_path / "old", tmp_path / "new", [name])["sources"][0]["members"][0]
    return out


@pytest.mark.parametrize(
    ("old", "new"),
    [("Multa de 1.5%", "Multa de 15%"), ("Saldo mínimo -5", "Saldo mínimo 5"), ("prazo 10:30", "prazo 1030")],
)
def test_a_number_is_not_punctuation(tmp_path: Path, old: str, new: str) -> None:
    assert _versions(tmp_path, "prd.md", old.encode(), new.encode())["change"] == "content"


def test_a_format_nobody_could_read_is_not_text_equivalent(tmp_path: Path) -> None:
    member = _versions(tmp_path, "modelo.vsd", b"\x00\x01a", b"\x00\x01b")
    assert member["change"] == "not_comparable" and member["needs_agent_review"] is True


def test_formatting_only_is_still_text_equivalent(tmp_path: Path) -> None:
    member = _versions(tmp_path, "prd.md", b"- **Regra**: limite 1.5", "* Regra — limite 1.5".encode())
    assert member["change"] == "text_equivalent"
