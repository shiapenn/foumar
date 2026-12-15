---
id: T302
owns: ["src/foumar_core/cli/", "templates/", "tests/regression/"]
---
# T302: Regression CLI and user workflow template

**Run by:** foumar-worker. **Depends on (merged):** T201, T202, T203, T204.

**Read:** `docs/architecture/`.

## Acceptance criteria
- **AC1** Exit code is non-zero only for blocking failures.
- **AC2** Makes no LLM call (test asserts no provider import).
- **AC3** Template runs on every PR and exits early itself; it uses no path filter.
- **AC4** Template grants least-privilege `permissions`.
- **AC5** Template never uses `pull_request_target`, uses no secrets, pins third-party actions by SHA.
- **AC6** By default no report content goes to logs, artifacts, commits or PR text.

## Checks
`uv run pytest tests -q`, `uv run ruff check .`, `uv run pyright`
