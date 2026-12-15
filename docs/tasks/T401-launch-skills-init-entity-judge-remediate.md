---
id: T401
owns: ["skills/", "tests/unit/skills/", "pyproject.toml"]
---
# T401: Launch Skills: init, entity-judge, remediate

**Run by:** foumar-worker. **Depends on (merged):** T301.

**Read:** `docs/architecture/`.

## Acceptance criteria
- **AC1** Each Skill is valid `SKILL.md` and also served as an MCP Prompt.
- **AC2** The built wheel contains the files from `skills/` (test inspects the wheel).
- **AC3** Judge output is validated against the verdict schema and labelled advisory until calibrated.
- **AC4** Remediate requires approval of `ground_truth` and forbids claims not found there or in the repository.

## Checks
`uv run pytest tests -q`, `uv run ruff check .`, `uv run pyright`
