---
id: T204
owns: ["src/foumar_core/graders/dom/", "tests/unit/dom/"]
---
# T204: DOM inspection and empty-shell detection

**Run by:** foumar-worker. **Depends on (merged):** T101.

**Read:** `docs/architecture/`.

## Acceptance criteria
- **AC1** Detects an empty client-side shell from raw HTML.
- **AC2** Without the browser extra the result is `unverified`, not a crash or a pass.
- **AC3** With it, rendering is behind an injectable function so tests need no browser.
- **AC4** Any fetch is limited to the configured site; private and link-local addresses are refused, including after redirects, unless that exact local preview is configured.

## Checks
`uv run pytest tests -q`, `uv run ruff check .`, `uv run pyright`
