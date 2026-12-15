---
id: T101
owns: ["src/foumar_core/schemas/", "src/foumar_core/interfaces/", "tests/unit/interfaces/", "tests/unit/schemas/"]
---
# T101: Schemas: config, report, evidence, verdict

**Run by:** foumar-worker. **Depends on (merged):** T000.

**Read:** `docs/architecture/`.

## Acceptance criteria
- **AC1** Pydantic v2 models reject unknown fields.
- **AC2** Every persisted model requires `schema_version` and `workspace_id` (pattern in the data contract).
- **AC3** Status is one of `pass`, `fail`, `info`, `unverified`; `fail` and `pass` require evidence.
- **AC4** JSON Schema export is covered by a test.
- **AC5** `Judge`, `QueryGenerator`, `GapAnalyzer` protocols exist; a plugin loads only when named in `FOUMAR_PLUGINS`, never by discovery.
- **AC6** Config schema defaults `max_cost_usd` to `0` and has no field for a key.

## Checks
`uv run pytest tests -q`, `uv run ruff check .`, `uv run pyright`
