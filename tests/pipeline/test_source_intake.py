"""What enters a run: any readable text, originals of everything else, and nothing by accident (CQ-02, CQ-11/12)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from pbd.pipeline import extract
from pbd.pipeline.finalize import finalize
from pbd.pipeline.reading import submit_ledger, validate_ledger
from pbd.pipeline.review import submit_review
from pbd.pipeline.run import Run, normalize_request, start
from tests.pipeline.helpers import designed_run, ledger, make_workspace
from tests.pipeline.test_review_finalize import review_payload


def _start(tmp: Path, files: dict[str, bytes], selector: str = "docs") -> Run:
    ws = tmp / "ws"
    for name, data in files.items():
        (ws / "docs" / name).parent.mkdir(parents=True, exist_ok=True)
        (ws / "docs" / name).write_bytes(data)
    return start(tmp / "out", ws, [(selector, "functional")], normalize_request(synthetic=True))


def _members(run: Run) -> dict[str, dict[str, Any]]:
    return {m["path"]: m for m in run.inventory()["sources"][0]["members_text"]}


@pytest.mark.parametrize(
    "name", ["tokens.css", "messages.pt-BR.po", "app.vue", "main.rs", "schema.prisma", "NOTAS", "api.proto"]
)
def test_any_utf8_text_is_a_source_whatever_its_suffix(tmp_path: Path, name: str) -> None:
    member = _members(_start(tmp_path, {name: "/* Regra: contraste mínimo 4.5:1 */\n".encode()}))[name]
    assert member["readable"] is True and member["lines"] == 1
    assert member["original_ref"] and member["text_ref"]


def test_bytes_that_only_look_like_text_are_not_guessed(tmp_path: Path) -> None:
    for data in (b"\x00\x01\x02", b"abc\xff\xfe\xfd", b"\x01\x02\x03\x04\x05\x06\x07 ok"):
        with pytest.raises(extract.ExtractionError):
            extract.extract("modelo.vsd", data)


def test_a_format_the_runtime_cannot_extract_keeps_its_original_for_native_reading(tmp_path: Path) -> None:
    run = _start(tmp_path, {"fluxo.vsdx": b"PK\x03\x04\x00\x00binary\x00", "quebrado.docx": b"not a zip"})
    for name in ("fluxo.vsdx", "quebrado.docx"):
        member = _members(run)[name]
        assert member["readable"] is False and member["visual"] is True
        assert run.path(member["original_ref"]).is_file()
        assert "original" in member["reason"]
    text = "Pedido aprovado vai para a separação"
    read = [
        {
            "path": n,
            "status": "read",
            "reading": {"method": "native_vision", "tool": "host viewer", "limitations": []},
            "visual_transcription": {"method": "agent_vision", "model": "m", "text": text},
        }
        for n in ("fluxo.vsdx", "quebrado.docx")
    ]
    doc = ledger(run, "docs", read, [])
    assert validate_ledger(run, doc) == []
    submit_ledger(run, doc)
    assert any("agent vision" in x for x in run.state.manifest["limitations"])


def test_tool_directories_and_credential_files_are_reported_and_do_not_block_reading(tmp_path: Path) -> None:
    secret = b"DB_" + b"PASSWORD=synthetic-value-1\n"
    files = {
        "prd.md": b"# PRD\n",
        "node_modules/x/index.js": b"x",
        ".git/config": b"x",
        ".env": secret,
        "certs/server.pem": b"synthetic",
        ".env.example": b"DB_USER=\n",
    }
    run = _start(tmp_path, files)
    assert set(_members(run)) == {"prd.md", ".env.example"}
    source = run.inventory()["sources"][0]
    omitted = "\n".join(source["omissions"])
    for name in ("node_modules/", ".git/", ".env:", "certs/server.pem"):
        assert name in omitted
    assert omitted.count("excluded by policy") == 4
    assert any(".env" in x and "excluded by policy" in x for x in run.state.manifest["limitations"])
    assert not any(b"synthetic-value-1" in p.read_bytes() for p in run.dir.rglob("*") if p.is_file())


def test_a_credential_file_chosen_by_name_is_the_owners_decision(tmp_path: Path) -> None:
    run = _start(tmp_path, {".env": b"FEATURE_X=on\n"}, selector="docs/.env")
    assert _members(run)[".env"]["readable"] is True


def test_a_member_that_changed_after_the_inventory_is_not_read_as_if_it_had_not(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(extract, "read_member_bytes", lambda *_: b"# Outra vers\xc3\xa3o\n")
    member = _members(_start(tmp_path, {"prd.md": b"# PRD\n"}))["prd.md"]
    assert member["readable"] is False and "changed" in member["reason"]
    assert "original_ref" not in member


def test_reading_gate_passes_with_policy_exclusions_and_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import tests.pipeline.helpers as h

    def workspace(root: Path) -> Path:
        ws = make_workspace(root)
        (ws / "decisoes" / "node_modules").mkdir()
        (ws / "decisoes" / "node_modules" / "a.js").write_text("x", encoding="utf-8")
        return ws

    monkeypatch.setattr(h, "make_workspace", workspace)
    run = designed_run(tmp_path)
    submit_review(run, review_payload(run))
    finalize(run)
    gate = next(g for g in run.read("output/gates.json")["gates"] if g["id"] == "G01")
    assert gate["status"] == "PASS" and "1 excluded by policy" in gate["reason"]
