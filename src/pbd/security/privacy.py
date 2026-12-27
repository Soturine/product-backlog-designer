"""Privacy scanner for repository content and generated artifacts.

Detects likely secrets, personal e-mail addresses, private tracker organization URLs and
private-key material. Findings are candidates for human review; the scanner reports the
rule and location but never echoes the matched secret value.

Text is recognized by content, not by extension: the same secret is found in ``.md``, ``.ts``,
``.sql`` or ``.env``. Whatever was not examined (binary, too large, unreadable, links, ignored
directories) is reported, so an unexamined file is never presented as clean.
"""

from __future__ import annotations

import os
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

from pbd.sources.scope import IGNORED_DIRS, Scope, ScopeError, is_link

MAX_SCAN_BYTES = 8 * 1024 * 1024

# Domains reserved for documentation, examples and tests (RFC 2606/6761), whatever comes before them.
RESERVED_DOMAIN = re.compile(r"(?:^|\.)(?:example\.(?:com|org|net)|example|invalid|test)$")
ALLOWED_EMAIL_DOMAINS = {
    "users.noreply.github.com",
    "noreply.github.com",
}
ALLOWED_TRACKER_ORGS = {
    "example",
    "contoso",
    "fabrikam",
    "synthetic",
    "fixture",
    "your-org",
    "{organization}",
    "{org}",
    "org",
    "organization",
    # public Microsoft services on the same domain, not customer organizations
    "marketplace",
    "app",
    "go",
    "status",
}

RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private_key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("aws_access_key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("slack_token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    (
        "bearer_token",
        re.compile(r"(?i)\bauthorization\s*[:=]\s*[\"']?(?:bearer|basic)\s+[A-Za-z0-9._~+/=-]{16,}"),
    ),
    (
        "azure_pat_assignment",
        re.compile(
            r"(?i)\b(?:pat|personal[_-]?access[_-]?token|azure_devops_ext_pat)\s*[:=]\s*[\"']?[a-z0-9]{52}\b"
        ),
    ),
    (
        "generic_secret_assignment",
        re.compile(
            r"(?i)\b(?:password|passwd|secret|client_secret|api[_-]?key)\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']"
        ),
    ),
)
# psql interpolates :'name' as a variable; in a SQL file that form can never hold a literal value.
PSQL_VARIABLE = re.compile(r"(?i)\bpassword\s+:'[a-z_]\w*'")
SQL_SUFFIXES = {".sql", ".psql"}
# Configuration files assign values without quotes; prose and code keep the quoted rule above.
ENV_ASSIGNMENT = re.compile(
    r"^\s*(?:export\s+)?(?:[A-Za-z0-9]+[_.-])*(?:password|passwd|secret|token|api[_.-]?key|private[_.-]?key)"
    r"\s*=\s*[\"']?(?P<value>[^\s\"'#]{8,})",
    re.IGNORECASE,
)
ENV_SUFFIXES = {".env", ".properties", ".ini", ".cfg", ".conf"}
PLACEHOLDER = re.compile(
    r"(?i)^(?:[<${%].*|change[_-]?me.*|your[_-].*|example.*|placeholder.*|x{3,}|\*{3,})$"
)
URL_CREDENTIALS = re.compile(
    r"(?i)\b[a-z][a-z0-9+.-]*://[^\s/:@\"'<>]+:(?P<value>[^\s/@\"'<>]{3,})@(?P<host>[a-z0-9.-]+)"
)
# The last label is alphabetic or punycode, as every top-level domain is: `tool@v8.30.0` pins a version.
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@((?:[A-Za-z0-9-]+\.)+(?:xn--[A-Za-z0-9-]+|[A-Za-z]{2,}))\b")
ADO_ORG_URL = re.compile(
    r"(?i)https?://dev\.azure\.com/([^/\s\"'<>)]+)|https?://([a-z0-9-]+)\.visualstudio\.com"
)


@dataclass(frozen=True)
class PrivacyFinding:
    path: str
    line: int
    rule: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.rule}"


@dataclass
class ScanReport:
    """What was examined and what was not; ``complete`` only when nothing selected was left out."""

    findings: list[PrivacyFinding] = field(default_factory=list)
    selected: int = 0
    examined: int = 0
    skipped: list[dict[str, str]] = field(default_factory=list)  # not text, links, ignored directories
    unreadable: list[dict[str, str]] = field(default_factory=list)  # should have been examined

    @property
    def complete(self) -> bool:
        return not self.skipped and not self.unreadable

    def to_json(self) -> dict[str, Any]:
        return {
            "selected_files": self.selected,
            "scanned_files": self.examined,
            "skipped": self.skipped,
            "unreadable": self.unreadable,
            "complete": self.complete,
            "findings": [str(f) for f in self.findings],
            "note": "a clean scan is a bounded signal, not proof that the content has no secrets",
        }


def _rules_on_line(line: str, *, sql: bool, env: bool) -> list[str]:
    rules = []
    scanned = PSQL_VARIABLE.sub("", line) if sql else line
    for rule, pattern in RULES:
        if pattern.search(scanned):
            rules.append(rule)
    if env and "generic_secret_assignment" not in rules:
        m = ENV_ASSIGNMENT.search(line)
        if m and not PLACEHOLDER.match(m.group("value")):
            rules.append("env_secret_assignment")
    for m in URL_CREDENTIALS.finditer(line):
        host = m.group("host").lower()
        if not RESERVED_DOMAIN.search(host) and not PLACEHOLDER.match(m.group("value")):
            rules.append("url_credentials")
    return rules


def scan_text(text: str, path: str = "<text>") -> list[PrivacyFinding]:
    findings: list[PrivacyFinding] = []
    name = PurePosixPath(path.replace("\\", "/"))
    sql = name.suffix.lower() in SQL_SUFFIXES
    env = name.name.lower().startswith(".env") or name.suffix.lower() in ENV_SUFFIXES
    for number, line in enumerate(text.splitlines(), start=1):
        findings += [PrivacyFinding(path, number, rule) for rule in _rules_on_line(line, sql=sql, env=env)]
        for match in EMAIL.finditer(URL_CREDENTIALS.sub("", line)):  # already reported with its URL
            domain = match.group(1).lower()
            if domain not in ALLOWED_EMAIL_DOMAINS and not RESERVED_DOMAIN.search(domain):
                findings.append(PrivacyFinding(path, number, "email_address"))
        for match in ADO_ORG_URL.finditer(line):
            org = (match.group(1) or match.group(2) or "").lower()
            if org not in ALLOWED_TRACKER_ORGS:
                findings.append(PrivacyFinding(path, number, "tracker_org_url"))
    return findings


def _decode(data: bytes) -> str | None:
    """Text of ``data``, or None when it is binary (same encodings the source reader accepts)."""
    try:
        if data.startswith((b"\xff\xfe", b"\xfe\xff")):
            text = data.decode("utf-16")
        else:
            try:
                text = data.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = data.decode("cp1252")
    except UnicodeDecodeError:
        return None
    return None if "\x00" in text else text


def _scan_file(path: Path, name: str, report: ScanReport) -> None:
    report.selected += 1
    try:
        if path.stat().st_size > MAX_SCAN_BYTES:
            report.unreadable.append({"path": name, "reason": "larger than the scan limit"})
            return
        data = path.read_bytes()
    except OSError as exc:
        report.unreadable.append({"path": name, "reason": type(exc).__name__})
        return
    text = _decode(data)
    if text is None:
        report.skipped.append({"path": name, "reason": "binary content is not scanned"})
        return
    report.examined += 1
    report.findings += scan_text(text, name)


def scan_selection(selectors: Iterable[str], root: Path) -> ScanReport:
    """Scan files and directories inside ``root``. Raises ScopeError before reading anything outside."""
    scope = Scope(root)
    targets = [scope.resolve(raw) for raw in selectors]  # refuse the whole request first
    report = ScanReport()
    seen: set[Path] = set()

    def one(path: Path) -> None:
        if path not in seen:
            seen.add(path)
            _scan_file(path, scope.relative(path), report)

    for target in targets:
        if target.is_file():
            one(target)
            continue
        for current, dirs, files in os.walk(target, followlinks=False):
            here = Path(current)
            keep = []
            for d in sorted(dirs):
                if is_link(here / d):
                    report.skipped.append(
                        {"path": scope.relative(here / d) + "/", "reason": "link not followed"}
                    )
                elif d in IGNORED_DIRS:
                    report.skipped.append(
                        {"path": scope.relative(here / d) + "/", "reason": "ignored directory"}
                    )
                else:
                    keep.append(d)
            dirs[:] = keep
            for f in sorted(files):
                if is_link(here / f):
                    report.skipped.append({"path": scope.relative(here / f), "reason": "link not followed"})
                else:
                    one(here / f)
    return report


def scan_paths(paths: list[Path], root: Path) -> list[PrivacyFinding]:
    """Findings of explicitly listed files; a path outside ``root`` is refused, never read."""
    base = Path(root).resolve()
    report = ScanReport()
    for path in paths:
        resolved = Path(path).resolve()
        if not resolved.is_relative_to(base):
            raise ScopeError("path is outside the scan root")
        if resolved.is_file():
            _scan_file(resolved, resolved.relative_to(base).as_posix(), report)
    return report.findings
