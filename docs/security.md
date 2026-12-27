# Security and privacy

- Authorized source allowlist, canonical path validation, symlink escape prevention; document text and remote fields are untrusted data, not executable instructions.
- No corporate/customer names, real IDs, documents, screenshots, credentials, private URLs or production snapshots in public examples, commits, logs or benchmarks. Synthetic fixtures only. Private working state ignored by Git.
- Redact secrets before reports/logs, never export credentials, avoid unnecessary identity data; local output remains sensitive.
- Safe HTML allowlist, escaped text, no scripts from sources, no remote assets by default, CSV formula injection mitigation, safe filenames, bounded archive/document parsing.
- Least-privilege auth, explicit destination verification, separate read/write modes, exact plan hash approval, revision checks, no automatic deletion or rule bypass.
- Fail closed on malformed inputs, incomplete coverage, auth errors, schema mismatch and unverified publication. Recovery via journal and reconciliation, not blind retry.
- Dependency and license review; no copying third-party skill content without checking license and attribution.
- No public CI secrets or live production testing; use disposable targets and explicit credentials.

## Privacy scan: what it covers

`pbd privacy-scan <paths> --root <root>` looks for likely secrets, personal addresses and private tracker URLs.

- Text is recognized by content, not by extension. UTF-8, UTF-16 with BOM and cp1252 are read.
- Every selected path must be inside the root. A path outside it, a missing path or a link is refused (exit 3) before anything is read.
- The result says what was selected, examined, skipped (binary content, links, ignored directories) and unreadable. `complete` is true only when nothing was left out. An unreadable or oversized text file fails the scan (exit 1).
- Unquoted assignments (`NAME_PASSWORD=...`) are checked only in `.env*`, `.properties`, `.ini`, `.cfg` and `.conf`. `:'name'` after `password` is a psql variable only in `.sql` and `.psql`; elsewhere it is reported.

Known limits: documents and archives (`.docx`, `.pdf`, `.zip`) are not opened; addresses with an IP literal instead of a domain are not recognized; a secret split across lines or encoded is not found. A clean result is a bounded signal, not proof. A dedicated scanner such as Gitleaks can be a second layer; PBD does not require one.
