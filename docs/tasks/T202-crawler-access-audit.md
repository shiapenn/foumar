---
id: T202
owns: ["src/foumar_core/graders/crawlers/", "tests/unit/crawlers/"]
---
# T202: Crawler access audit

**Run by:** foumar-worker. **Depends on (merged):** T101.

**Read:** `docs/architecture/`.

## Acceptance criteria
- **AC1** Evaluates `robots.txt` per named user agent and cites the matching line.
- **AC2** An unreachable file yields `unverified`.
- **AC3** The result never states that allowed means indexed.
- **AC4** Tests use fixtures, with no network.

## Checks
`uv run pytest tests -q`, `uv run ruff check .`, `uv run pyright`
