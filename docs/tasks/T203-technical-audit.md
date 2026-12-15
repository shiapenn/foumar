---
id: T203
owns: ["src/foumar_core/graders/technical/", "tests/unit/technical/"]
---
# T203: Technical audit

**Run by:** foumar-worker. **Depends on (merged):** T101.

**Read:** `docs/architecture/`.

## Acceptance criteria
- **AC1** Checks `noindex` (meta and header), canonical, sitemap, JSON-LD validity.
- **AC2** `llms.txt` is `info` only.
- **AC3** Each failure carries URL or file and the exact offending text.
- **AC4** Tests use fixtures, with no network.
- **AC5** Any fetch is limited to the configured site; private and link-local addresses are refused, including after redirects, unless that exact local preview is configured.

## Checks
`uv run pytest tests -q`, `uv run ruff check .`, `uv run pyright`
