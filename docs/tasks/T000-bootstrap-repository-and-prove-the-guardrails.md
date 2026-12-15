---
id: T000
owns: ["src/", "tests/", "skills/", "evals/", "templates/", "pyproject.toml", "uv.lock", "docs/decisions/", ".agents/", ".github/", "scripts/", "AGENTS.md", ".gitignore"]
---
# T000: Bootstrap repository and prove the guardrails

**Run by:** single agent, owner watching. **Depends on (merged):** none.

**Read:** `docs/architecture/`.

## Acceptance criteria
- **AC1** Project skeleton (`src/`, `tests/`, `pyproject.toml`) with the three packages, `uv.lock`, and every Launch dependency declared so later tasks need not edit `pyproject.toml`; `pytest`, `ruff`, `pyright` pass.
- **AC2** `.gitignore` excludes `.foumar/`, `.verify/`, `.env*`, `.venv/`.
- **AC3** `tests/test_boundaries.py` fails on a deliberately bad import, including any import of `foumar_lab`.
- **AC4** CI workflow runs the three checks on every PR.
- **AC5** Each capability check in section 3 of the plan is recorded with its real output in `docs/decisions/ADR-0002-antigravity-capabilities.md`.
- **AC6** A leak test fails if `.foumar/`, `.env*`, `*.jsonl` outside `tests/fixtures/` or an API-key pattern is tracked; CI runs it.
- **AC7** No personal file paths or e-mail addresses are in tracked files or commit metadata (use the GitHub no-reply address).

## Checks
`uv run pytest tests -q`, `uv run ruff check .`, `uv run pyright`
