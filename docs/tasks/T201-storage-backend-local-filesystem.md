---
id: T201
owns: ["src/foumar_core/storage/", "tests/unit/storage/"]
---
# T201: Storage backend (local filesystem)

**Run by:** foumar-worker. **Depends on (merged):** T101.

**Read:** `docs/architecture/`.

## Acceptance criteria
- **AC1** `StorageBackend` interface plus local implementation.
- **AC2** Root resolution order matches the data contract.
- **AC3** A `workspace_id` or run id that would escape the root is rejected.
- **AC4** Writes are atomic and an existing report is never overwritten.
- **AC5** Creating the data root writes a `.gitignore` containing `*` inside it.

## Checks
`uv run pytest tests -q`, `uv run ruff check .`, `uv run pyright`
