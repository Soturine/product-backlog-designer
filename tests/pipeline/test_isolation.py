"""A copied artifact root is self-contained, and paths longer than 260 characters work."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

from pbd.pipeline.finalize import finalize
from pbd.pipeline.review import submit_review
from pbd.pipeline.run import Run, normalize_request, start
from tests.pipeline.helpers import designed_run
from tests.pipeline.test_review_finalize import review_payload


def _tree(root: Path) -> dict[str, str]:
    return {
        p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def test_a_copied_run_never_writes_to_the_original(tmp_path: Path) -> None:
    run = designed_run(tmp_path)
    original = run.state.root
    copy = tmp_path / "elsewhere" / "copy"
    shutil.copytree(original, copy)
    before = _tree(original)
    moved = Run.load(copy)
    submit_review(moved, review_payload(moved))
    finalize(moved)
    assert _tree(original) == before
    assert moved.path("output/backlog.json").is_relative_to(copy)
    assert str(original).replace("\\", "/") not in json.dumps(moved.state.manifest).replace("\\\\", "/")


def test_deep_directories_and_long_names_work(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    deep = ws / "/".join(["pasta-com-nome-bastante-comprido-" + "x" * 20] * 4)
    member = deep / ("requisitos-da-horta-comunitaria-" + "y" * 60 + ".md")
    assert len(str(member)) > 260
    try:
        deep.mkdir(parents=True)
        member.write_text("O membro reserva um canteiro livre.\n", encoding="utf-8")
    except OSError:  # Windows without long-path support cannot even create the source
        import pytest

        pytest.skip("this host cannot create paths longer than 260 characters")
    run = start(tmp_path / "out", ws, [(".", "functional")], normalize_request())
    texts = [p for p in run.path("sources/text").rglob("*") if p.is_file()]
    assert [p.read_text(encoding="utf-8").strip() for p in texts] == ["O membro reserva um canteiro livre."]
    assert Run.load(tmp_path / "out").run_id == run.run_id
