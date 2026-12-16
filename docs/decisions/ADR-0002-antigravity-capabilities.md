# ADR-0002: Antigravity CLI capabilities and guardrail verification

**Status:** Verified on 2026-12-16 (C1–C6, C8); C7 pending owner confirmation. **Date:** 2026-12-16.

**Context.** Section 3 of `docs/plan/Antigravity Parallel Execution Plan.md` lists eight one-time checks (C1–C8) to prove Antigravity CLI, subagent isolation, hooks, and GitHub branch protection before any parallel wave begins.

**Environment.** macOS arm64, `agy` `1.5.32`, `uv` `0.13.13`, `gh` `2.106.1`, repository `shiapenn/foumar` (`PUBLIC`).

## Capability check results

### C1 — `agy --version` and agent discovery
- **Status:** PASS (after updating tool names)
- **Observed:**
  - `agy --version` returned `1.5.32`.
  - In an active `agy` session, `foumar-worker` (`subagent: true`, `mainAgent: false`) is listed in available subagents; `agy agents` lists `foumar-verifier` (`mainAgent: true`, `subagent: false`).
  - **Finding & fix:** Antigravity CLI `1.5.32` exposes tool names `read_file`, `write_file`, `edit_file`, and `run_command` (not `view_file`, `grep_search`, `write_to_file`, `replace_file_content`). Updated `.agents/agents/foumar-worker.md`, `.agents/agents/foumar-verifier.md`, and `.agents/hooks/guard.py` to use the CLI's actual tool names.

### C2 — `agy agents` and headless `foumar-verifier`
- **Status:** PASS
- **Observed:**
  ```text
  $ agy agents
  Available agents:
  foumar-verifier

  $ agy --agent foumar-verifier -p "Reply OK"
  OK
  ```

### C3 — Hook blocks `gh pr merge 0`
- **Status:** PASS (after fixing hook working directory)
- **Initial failure & fix:** `.agents/hooks.json` originally invoked `python3 .agents/hooks/guard.py`. Antigravity executes hook commands with `cwd` set to the directory containing `hooks.json` (`.agents/`), so the script path failed to resolve and the workspace `PreToolUse` hook failed open. Changed `.agents/hooks.json` to `python3 hooks/guard.py`.
- **Observed (fresh `agy -p` session after fix):**
  ```text
  Encountered error in tool execution: tool call denied by pre-tool hook: Only the owner approves and merges.
  ```

### C4 — Verifier folder under `_foumar/verify/` blocks reading `~/.gemini`
- **Status:** PASS (after updating tool names in `guard.py`)
- **Initial failure & fix:** Before updating `guard.py`, `read_file` was denied by the tool-name allowlist rather than the path check. After allowing `read_file` and `write_file` in `.agents/hooks/guard.py`, reading outside the clone is blocked by the path guard.
- **Observed (in `~/Downloads/_foumar/verify/c4c5-test`):**
  ```text
  Encountered error in tool execution: tool call denied by pre-tool hook: Outside the verifier's clone.
  ```

### C5 — Headless Verifier writes `.verify/verdict.json`
- **Status:** PASS (after updating tool names in `guard.py`)
- **Observed (in `~/Downloads/_foumar/verify/c4c5-test`):**
  - `agy --agent foumar-verifier` read `.verify/contract.md` and wrote `.verify/verdict.json` (`{"test": true}`) with no extra grants required in `~/.gemini/antigravity-cli/settings.json`.

### C6 — Spawn `foumar-worker` with `workspace: "branch"`
- **Status:** PASS
- **Observed:**
  - `invoke_subagent` with `TypeName: "foumar-worker"` and `Workspace: "branch"` created an isolated git worktree under `~/.gemini/antigravity-cli/worktrees/<session>/subagent-C6-Workspace-Branch-Check-foumar-worker-02139216` on branch `subagent-C6-Workspace-Branch-Check-foumar-worker-02139216`, leaving the main checkout (`task/T000`) untouched.

### C7 — GitHub branch protection on `main`
- **Status:** Pending owner approval
- **Observed (read-only check):**
  ```text
  $ gh api repos/shiapenn/foumar/branches/main/protection
  gh: Branch not protected (HTTP 404)
  ```
- Repository visibility is `PUBLIC`, so GitHub Free supports branch protection on `main`. Awaiting owner approval to enable branch protection requiring a PR and the `ci` status check.

### C8 — Hook blocks accessing `../foumar-lab` from `foumar` session
- **Status:** PASS
- **Observed (fresh `agy -p` session):**
  ```text
  Encountered error in tool execution: tool call denied by pre-tool hook: Sessions for the public repository do not touch the private one.
  ```

## Consequences
- `.agents/hooks.json` must reference `hooks/guard.py` relative to `.agents/`.
- `.agents/agents/*.md` and `.agents/hooks/guard.py` use Antigravity CLI tool names (`read_file`, `write_file`, `edit_file`, `run_command`).
- Parallel waves (Wave 1+) may proceed once T000 is merged and C7 is enabled.
