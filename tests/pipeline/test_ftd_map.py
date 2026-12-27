"""PBD → FTD traceability sidecar (QL-021): exact ID tokens only, nothing inferred."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from pbd.cli import main
from pbd.pipeline.finalize import finalize
from pbd.pipeline.ftd_map import build_impact, build_map, instructions_markdown
from pbd.pipeline.handoff import build_handoff
from pbd.pipeline.review import submit_review
from tests.pipeline.library_fixture import designed_run, review_payload

R7 = Path(__file__).resolve().parents[2] / "benchmarks" / "runs" / "corrective" / "r7"


@pytest.fixture(scope="module")
def backlog(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    run = designed_run(tmp_path_factory.mktemp("lib"), formats=["md"], title="Biblioteca")
    submit_review(run, review_payload(run))
    finalize(run)
    doc: dict[str, Any] = json.loads(run.path("output/backlog.json").read_text(encoding="utf-8"))
    return doc


def _ftd(handoff: dict[str, Any], dispositions: list[dict[str, Any]]) -> dict[str, Any]:
    """A synthetic FTD test-cases.json: FTD keeps each seed's text verbatim in its dispositions."""
    return {
        "schema_version": "2.2",
        "test_cases": [
            {"id": "TC-001", "status": "READY", "execution_status": "READY"},
            {"id": "TC-002", "status": "NEEDS_REVIEW", "execution_status": "NEEDS_REVIEW"},
            {
                "id": "TC-003",
                "status": "BLOCKED_EXTERNAL_DEPENDENCY",
                "execution_status": "BLOCKED_EXTERNAL_DEPENDENCY",
            },
        ],
        "guidance_dispositions": [
            {
                "item": "instructions.md#guidance-001",
                "text": "method",
                "disposition": "USED_FOR_ORDERING",
                "test_refs": [],
            },
            *dispositions,
        ],
    }


def _seed(handoff: dict[str, Any], n: int) -> str:
    return str(handoff["ftd_request_draft"]["seeds"][n]["text"])


def test_seeds_carry_canonical_ids_and_instructions_keep_them(backlog: dict[str, Any]) -> None:
    handoff = build_handoff(backlog)
    assert handoff["handoff_version"] == "1.2"
    crit_ids = {c["id"] for c in backlog["criteria"]}
    for seed in handoff["ftd_request_draft"]["seeds"]:
        assert seed["text"].startswith("[PBD-AC-") and set(seed) == {"text", "section"}
    assert all(link["pbd_ids"][0] in crit_ids for link in handoff["seed_links"])
    md = instructions_markdown(handoff)
    assert all(s["text"] in md for s in handoff["ftd_request_draft"]["seeds"])
    assert "Keep the `[PBD-…]` identifier" in md


def test_exact_many_to_many_links_blocked_and_designed_not_executed(backlog: dict[str, Any]) -> None:
    handoff = build_handoff(backlog)
    s0, s1 = _seed(handoff, 0), _seed(handoff, 1)
    ftd = _ftd(
        handoff,
        [
            {
                "item": "instructions.md#seed-001",
                "text": s0,
                "disposition": "MATERIALIZED",
                "test_refs": ["TC-001", "TC-002"],
            },
            {
                "item": "instructions.md#seed-002",
                "text": s1,
                "disposition": "ALREADY_COVERED",
                "test_refs": ["TC-002", "TC-003"],
            },
            {
                "item": "instructions.md#seed-003",
                "text": "[CA-01] paraphrased",
                "disposition": "QUESTION_REQUIRED",
                "test_refs": [],
            },
            {
                "item": "instructions.md#seed-004",
                "text": "[PBD-AC-0000000000ZZ] gone",
                "disposition": "MATERIALIZED",
                "test_refs": ["TC-009"],
            },
        ],
    )
    doc = build_map(handoff, ftd, backlog)
    by = {link["seed"]: link for link in doc["links"]}
    assert by["instructions.md#seed-001"]["status"] == "linked"
    assert by["instructions.md#seed-001"]["test_cases"] == ["TC-001", "TC-002"]
    assert by["instructions.md#seed-003"]["status"] == "unresolved"  # visible IDs repeat per story
    assert by["instructions.md#seed-004"]["status"] == "dangling"
    assert by["instructions.md#seed-004"]["missing_test_cases"] == ["TC-009"]
    c0 = handoff["seed_links"][1]["pbd_ids"][0]
    assert doc["by_pbd_id"][c0] == ["TC-002", "TC-003"]  # a test case can serve several criteria
    assert doc["counts"] == {
        "seeds": 4, "linked": 2, "unresolved": 1, "dangling": 1, "pbd_ids_linked": 2,
        "test_cases_total": 3, "test_cases_linked": 3, "test_cases_unlinked": 0,
        "designed": 3, "executed": 0, "blocked": 1,
    }  # fmt: skip
    assert doc["stale_against_backlog"] is False


def test_duplicate_anchors_stale_backlog_and_invalid_inputs(backlog: dict[str, Any]) -> None:
    handoff = build_handoff(backlog)
    s0 = _seed(handoff, 0)
    d = {
        "item": "instructions.md#seed-001",
        "text": s0,
        "disposition": "MATERIALIZED",
        "test_refs": ["TC-001"],
    }
    changed = copy.deepcopy(backlog)
    changed["items"][0]["title"] = "renamed"
    doc = build_map(handoff, _ftd(handoff, [d, dict(d)]), changed)
    assert doc["duplicate_seed_anchors"] == ["instructions.md#seed-001"]
    assert doc["stale_against_backlog"] is True
    with pytest.raises(ValueError, match="not a PBD FTD handoff"):
        build_map({"kind": "other"}, _ftd(handoff, []))
    with pytest.raises(ValueError, match=r"not an FTD test-cases.json"):
        build_map(handoff, {"test_cases": []})


def test_historical_r7_output_stays_unresolved_and_cli_writes_the_map(tmp_path: Path) -> None:
    """The real R7 run (handoff 1.0) only carried visible IDs: nothing may be linked from it."""
    out = tmp_path / "map"
    assert main(["handoff", "ftd-map", "--handoff", str(R7 / "ftd-handoff.json"),
                 "--ftd-test-cases", str(R7 / "test-cases.json"), "--out", str(out)]) == 0  # fmt: skip
    doc = json.loads((out / "ftd-map.json").read_text(encoding="utf-8"))
    assert doc["counts"]["linked"] == 0 and doc["counts"]["unresolved"] == doc["counts"]["seeds"] == 15
    assert doc["counts"]["designed"] == 48 and doc["counts"]["executed"] == 0
    assert main(["handoff", "ftd-map", "--out", str(out)]) != 0


def _observation(case: str, **over: Any) -> dict[str, Any]:
    return {
        "schema": "ftd-execution-observation/1",
        "case_id": case,
        "kind": "RESULT",
        "statement": "the build accepted a loan above the limit",
        "observed_by": "fte/test",
        "result": {"status": "FAIL", "verification_level": "ASSERTION_VERIFIED"},
        **over,
    }


def test_an_observation_reaches_the_linked_criteria_and_changes_nothing(
    backlog: dict[str, Any], tmp_path: Path
) -> None:
    handoff = build_handoff(backlog)
    seed = {"disposition": "MATERIALIZED", "test_refs": ["TC-001"]}
    ftd = _ftd(
        handoff,
        [
            {**seed, "item": "instructions.md#seed-001", "text": _seed(handoff, 0)},
            {**seed, "item": "instructions.md#seed-002", "text": _seed(handoff, 1)},
        ],
    )
    mapping = build_map(handoff, ftd, backlog)
    (tmp_path / "map.json").write_text(json.dumps(mapping), encoding="utf-8")
    folder = tmp_path / "obs"
    folder.mkdir()
    runner_only = {"status": "INCONCLUSIVE", "verification_level": "RUNNER_ONLY"}
    for name, doc in {
        "a": _observation("TC-001"),
        "b": _observation("TC-001"),  # the same observation twice counts once
        "c": _observation("TC-001", result=runner_only),
        "d": _observation("TC-002", kind="IMPEDIMENT", result=None),
    }.items():
        (folder / f"{name}.json").write_text(json.dumps(doc), encoding="utf-8")
    before = copy.deepcopy(backlog)
    (tmp_path / "backlog.json").write_text(json.dumps(backlog), encoding="utf-8")
    argv = ["handoff", "ftd-impact", "--map", str(tmp_path / "map.json"), "--observations", str(folder)]
    assert main([*argv, "--backlog", str(tmp_path / "backlog.json"), "--out", str(tmp_path)]) == 0
    impact = json.loads((tmp_path / "ftd-impact.json").read_text(encoding="utf-8"))
    ids = {pid for link in mapping["links"] for pid in link["pbd_ids"]}
    assert {c["id"] for i in impact["items"] for c in i["criteria"]} == ids and len(ids) == 2
    rows = impact["items"][0]["criteria"][0]["observations"]
    assert [(r["status"], r["verified"]) for r in rows] == [("FAIL", True), ("INCONCLUSIVE", False)]
    assert impact["items"][0]["title"] and [r["test_case"] for r in impact["unlinked"]] == ["TC-002"]
    assert impact["counts"]["observations"] == 3 and backlog == before
    (folder / "bad.json").write_text(json.dumps({"schema": "other"}), encoding="utf-8")
    assert main([*argv, "--out", str(tmp_path)]) != 0


def test_recorded_outputs_of_the_three_tools_still_connect() -> None:
    """Real files of one PBD -> FTD -> FTE run on a synthetic project (see the fixture's README)."""
    folder = Path(__file__).resolve().parents[1] / "fixtures" / "interop" / "ferramentoteca"
    docs = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("*.json")}
    mapping = build_map(docs["ftd-handoff"], docs["ftd-test-cases"])
    assert mapping["counts"]["linked"] == mapping["counts"]["seeds"] == 10
    assert mapping["counts"]["unresolved"] == mapping["counts"]["dangling"] == 0
    impact = build_impact(mapping, [docs["observation-result"], docs["observation-discrepancy"]])
    assert [(i["item"], [c["id"] for c in i["criteria"]]) for i in impact["items"]] == [
        ("PBD-STORY-ZDT6XEF034WM", ["PBD-AC-X9YSHP8KDQ3N"])
    ]
    assert not any(o["verified"] for o in impact["items"][0]["criteria"][0]["observations"])
