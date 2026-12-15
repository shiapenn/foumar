---
id: T301
owns: ["src/foumar_mcp/server/", "tests/unit/mcp/"]
---
# T301: MCP stdio server

**Run by:** foumar-worker. **Depends on (merged):** T201, T202, T203, T204.

**Read:** `docs/architecture/`.

## Acceptance criteria
- **AC1** Exposes the three audit tools with typed results.
- **AC2** No grading logic in this package.
- **AC3** No reliance on MCP sessions.
- **AC4** An in-process client test lists and calls each tool.
- **AC5** A tool path that resolves outside the project root is rejected.

## Checks
`uv run pytest tests -q`, `uv run ruff check .`, `uv run pyright`
