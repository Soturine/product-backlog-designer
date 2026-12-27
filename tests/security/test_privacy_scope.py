"""The scanner must say what it examined: an unscanned file or a path outside the root is never 'clean'."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from pbd.cli import EXIT_INVALID, EXIT_OK, EXIT_REFUSED, main
from pbd.security.privacy import scan_paths, scan_text

# assembled at run time: this repository scans its own files
SECRET = "pass" + 'word = "synthetic-value"'


def _scan(capsys, root: Path, *paths: str) -> tuple[int, dict]:
    code = main(["privacy-scan", "--root", str(root), *paths])
    out = capsys.readouterr().out
    return code, json.loads(out) if out.strip() else {}


@pytest.mark.parametrize(
    "name",
    [
        "q.md",
        "q.ts",
        "q.tsx",
        "q.sql",
        "q.go",
        "q.rs",
        "q.java",
        "q.less",
        "q.scss",
        "q.xml",
        "q.ipynb",
        ".env",
        ".env.local",
        "app.properties",
        "Dockerfile",
        "no_extension",
        "q.unknownext",
    ],
)
def test_the_same_secret_is_found_whatever_the_extension(tmp_path, name):
    (tmp_path / name).write_text(SECRET, encoding="utf-8")
    assert [f.rule for f in scan_paths([tmp_path / name], tmp_path)] == ["generic_secret_assignment"]


@pytest.mark.parametrize("encoding", ["utf-8-sig", "utf-16", "cp1252"])
def test_other_encodings_are_read(tmp_path, encoding):
    (tmp_path / "a.txt").write_bytes(("ação\n" + SECRET).encode(encoding))
    found = scan_paths([tmp_path / "a.txt"], tmp_path)
    assert [(f.line, f.rule) for f in found] == [(2, "generic_secret_assignment")]


def test_report_separates_examined_from_skipped(tmp_path, capsys):
    (tmp_path / "a.ts").write_text("const a = 1", encoding="utf-8")
    (tmp_path / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00")
    (tmp_path / "pack.zip").write_bytes(b"PK\x03\x04\x00")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "x.js").write_text(SECRET, encoding="utf-8")
    code, out = _scan(capsys, tmp_path, ".")
    assert code == EXIT_OK and out["findings"] == []
    assert out["selected_files"] == 3 and out["scanned_files"] == 1
    assert out["complete"] is False
    assert {s["path"] for s in out["skipped"]} == {"logo.png", "pack.zip", "node_modules/"}
    assert all(s["reason"] for s in out["skipped"])


def test_an_oversized_file_is_reported_not_ignored(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr("pbd.security.privacy.MAX_SCAN_BYTES", 10)
    (tmp_path / "big.txt").write_text("x" * 11, encoding="utf-8")
    code, out = _scan(capsys, tmp_path, "big.txt")
    assert code == EXIT_INVALID  # a text file nobody examined cannot be certified
    assert out["unreadable"] == [{"path": "big.txt", "reason": "larger than the scan limit"}]


def test_a_clean_text_tree_is_complete(tmp_path, capsys):
    (tmp_path / "a.sql").write_text("select 1", encoding="utf-8")
    code, out = _scan(capsys, tmp_path, "a.sql")
    assert code == EXIT_OK and out["complete"] is True and out["skipped"] == []


@pytest.mark.parametrize("kind", ["absolute", "relative", "directory", "missing"])
def test_a_path_outside_the_root_or_missing_is_refused(tmp_path, capsys, kind):
    root = tmp_path / "root"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    (outside / "s.md").write_text(SECRET, encoding="utf-8")
    raw = {
        "absolute": str(outside / "s.md"),
        "relative": "../outside/s.md",
        "directory": str(outside),
        "missing": "typo.md",
    }[kind]
    code = main(["privacy-scan", "--root", str(root), raw])
    captured = capsys.readouterr()
    assert code == EXIT_REFUSED and captured.err.startswith("refused:") and captured.out == ""
    assert "synthetic" not in captured.err


def _link(link: Path, target: Path) -> None:
    if os.name == "nt" and target.is_dir():
        done = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True)
        if done.returncode:
            pytest.skip("junctions unavailable")
        return
    try:
        link.symlink_to(target, target_is_directory=target.is_dir())
    except OSError:
        pytest.skip("symlinks unavailable")


def test_links_are_never_followed(tmp_path, capsys):
    root, outside = tmp_path / "root", tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    (outside / "s.md").write_text(SECRET, encoding="utf-8")
    (root / "ok.md").write_text("ok", encoding="utf-8")
    _link(root / "linked", outside)
    code, out = _scan(capsys, root, ".")
    assert code == EXIT_OK and out["findings"] == []
    assert out["skipped"] == [{"path": "linked/", "reason": "link not followed"}]
    assert main(["privacy-scan", "--root", str(root), "linked"]) == EXIT_REFUSED


def test_scan_paths_refuses_a_path_outside_the_root(tmp_path):
    (tmp_path / "root").mkdir()
    (tmp_path / "s.md").write_text(SECRET, encoding="utf-8")
    with pytest.raises(ValueError, match="outside"):
        scan_paths([tmp_path / "s.md"], tmp_path / "root")


# --- what a line means depends on the format -------------------------------------------------------
def test_a_psql_variable_is_a_reference_only_in_sql():
    reference = "alter role app password :'app_" + "password';"
    assert scan_text(reference, "db/roles.sql") == []
    assert [f.rule for f in scan_text(reference, "notes.md")] == ["generic_secret_assignment"]
    literal = "alter role app password = '" + "hunter2hunter2';"
    assert [f.rule for f in scan_text(literal, "db/roles.sql")] == ["generic_secret_assignment"]


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("DB_PASSWORD=" + "s3cretValue99", ["env_secret_assignment"]),
        ("export API_TOKEN=" + "abcd1234efgh", ["env_secret_assignment"]),
        ("DB_PASSWORD=", []),
        ("DB_PASSWORD=${VAULT_PASSWORD}", []),
        ("DB_PASSWORD=<your-password>", []),
        ("DB_PASSWORD=changeme", []),
        ("PASSWORD_MIN_LENGTH=12345678", []),
        ("TOKEN_URL=https://auth.example.com/token", []),
    ],
)
def test_env_files_assign_secrets_without_quotes(line, expected):
    assert [f.rule for f in scan_text(line, ".env.local")] == expected
    assert scan_text(line, "notes.md") == []  # prose and code keep the quoted rule


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("postgres://app:s3cretValue(at)db.internal.corp/x", ["url_credentials"]),
        ("postgres://app:s3cretValue(at)db.example.com/x", []),
        ("https://${USER}:${PASS}(at)host.corp/x", []),
        ("https://host.corp:8443/a(at)b", []),
    ],
)
def test_credentials_inside_a_url(url, expected):
    assert [f.rule for f in scan_text(url.replace("(at)", "@"))] == expected


def test_findings_never_echo_the_value(tmp_path):
    (tmp_path / "a.ts").write_text(SECRET, encoding="utf-8")
    out = subprocess.run(
        [sys.executable, "-m", "pbd", "privacy-scan", "--root", str(tmp_path), "a.ts"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert out.returncode == EXIT_INVALID and "synthetic" not in out.stdout + out.stderr


def test_declared_limits_of_the_address_rule():
    # an address with an IP literal is not recognized: documented in docs/security.md
    assert scan_text("person(at)[192.0.2.10] and person(at)192.0.2.10".replace("(at)", "@")) == []
