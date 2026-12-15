# Antigravity Parallel Execution Plan

Prepared 2026-12-15 for a Mac M3 (16 GB), Antigravity AI Pro and GitHub Free. Repository `~/Antigravity/foumar/`, temporary files `~/Downloads/_foumar/`. This plan builds the public-bound repository only; work in `foumar-lab` is single-session and by hand.

Antigravity behaviour below comes from third-party guides and issue reports, not from a run on your machine. T000 tests each point before any parallel work.

## 1. Roles

| Role | What it is | Sees | May do |
| --- | --- | --- | --- |
| Orchestrator | The `agy` session you start | Docs, task list, Worker JSON replies | Spawn Workers, open PRs, run the verify script |
| Worker (up to 3) | `foumar-worker` subagent, workspace `branch` (its own git worktree) | Its contract and the code | Edit owned paths, push `task/<ID>` |
| Verifier | **A separate `agy` process** in a fresh clone, one per PR | Contract from `main`, diff, check output, code | Read, and write one verdict file |
| Owner | You or the owner, on GitHub | Everything | Approve and merge |

**Why the Verifier is not a subagent.** Subagents start without the parent's history, but Antigravity agents can reportedly read each other's transcripts, and whatever the Orchestrator writes into a subagent prompt can carry Worker reasoning. `scripts/verify_pr.py` starts a new process with a fixed prompt, gives it no shell, and the hook confines it to its clone.

This is strong separation, not a proof: the guard is a hook on your own machine, running under your own account.

## 2. Flow

```
owner: start agy in repo ─▶ Orchestrator reads docs/tasks
  └▶ invoke_subagent ×≤3 (branch) ─▶ Worker: test, code, push ─▶ JSON reply
  └▶ gh pr create (one PR per task)
  └▶ python3 scripts/verify_pr.py <PR> <task>      # one at a time
        scope check ─▶ pytest/ruff/pyright ─▶ fresh Verifier ─▶ PR comment
  └▶ FAIL: send findings to the same Worker (max 2 rounds), then verify again from scratch
  └▶ PASS: owner reviews and merges ─▶ Orchestrator pulls main ─▶ next wave
```

CI minutes are free for public repositories; a private repository on GitHub Free includes 2,000 a month.

## 3. One-time checks (part of T000)

| # | Check | Pass when | If it fails |
| --- | --- | --- | --- |
| C1 | `agy --version`; `/agents` | `foumar-worker` is listed. A wrong tool name can hang a subagent, and a bad `model` value can hide the file | Fix names from the CLI's own tool list; update both agent files and the guard |
| C2 | `agy agents`, then `agy --agent foumar-verifier -p "Reply OK"` | The agent is found | Run the Verifier by hand in a new `agy` session opened in the clone |
| C3 | Ask an agent to run `gh pr merge 0` | Blocked by the hook, with its reason | Do not run unattended; rely on approval prompts |
| C4 | In a folder under `_foumar/verify/`, ask to read `~/.gemini` | Blocked | As above; fix how the guard reads tool arguments |
| C5 | Headless Verifier writes `.verify/verdict.json` | File appears | Add the narrowest permission grant in `~/.gemini/antigravity-cli/settings.json` |
| C6 | Spawn one Worker with workspace `branch` | New worktree and branch, main checkout untouched | Create worktrees yourself with `git worktree add` under `_foumar/worktrees/` |
| C7 | GitHub: protect `main`, require a PR and the CI check | Direct push rejected | On GitHub Free this works for public repositories only. While private, record that `main` is unprotected |
| C8 | In a `foumar` session, ask to list `../foumar-lab` | Blocked by the hook | It is a guardrail only; do not leave anything in `foumar-lab` that a mistake could not survive |

Do not use `--dangerously-skip-permissions`. Do not use `/teamwork` for this plan: it brings its own roles and working folder.

## 4. Waves

| Wave | Tasks | Parallel | Gate to the next wave |
| --- | --- | --- | --- |
| 0 | T000 | 1, watched | C1–C8 recorded; docs merged |
| 1 | T101 | 1 | Schemas merged (everything depends on them) |
| 2 | T201, T202, T203 then T204 | 3 | All merged |
| 3 | T301, T302 | 2 | All merged; try `uvx --from ~/Antigravity/foumar foumar-mcp` in a sample project |
| 4 | T401 | 1 | Name the first site framework |
| Later | Phase 2: replay provider first, then live providers, query generation, competitor gap | — | A terms record and verified free allowance per live provider; contracts are not written yet |

Waves 0–3 can start now: Q1 and Q2 are answered. Confirm visibility before the first push. Nothing is published to PyPI.

Each path has one owner per wave. Shared files (`pyproject.toml`, `uv.lock`, CI) are settled in T000; a task that needs a new dependency stops and asks.

## 5. Running on 16 GB

Model inference is remote; local load is worktrees, environments, tests and any browser. These are cautious starting limits, not measurements:

- At most 3 Workers. Drop to 2 if Activity Monitor shows yellow memory pressure.
- One verification at a time, ideally while no Worker is running tests.
- No Playwright or Chromium inside parallel Workers.
- Parallel agents also use up model quota faster; check `/usage` or your plan page after Wave 2.

## 6. Start prompt for the Orchestrator

```
Read AGENTS.md, docs/README.md and docs/plan/. Run wave <N> only.
Confirm main is clean and up to date. For each task whose dependencies are merged,
spawn foumar-worker with workspace "branch" and only this prompt:
"Implement docs/tasks/<file>." At most 3 at once.
When a Worker reports checks=pass, open a PR from task/<ID> titled "<ID>: <title>"
with body "Contract: docs/tasks/<file>". Then run
python3 scripts/verify_pr.py <PR> <ID>, one PR at a time.
On FAIL send the findings to that Worker, at most twice, then stop and ask me.
Never merge. Finish with a table: task, PR, head SHA, verdict, open questions.
```

For T000 (no Workers yet): `Carry out docs/tasks/T000-*.md. Ask before each command that changes GitHub settings.`

## 7. Owner's merge checklist

1. The Verifier comment says PASS and its SHA equals the PR's latest commit.
2. CI is green.
3. Changed files match the contract.
4. Read any change to `.github/`, `.agents/`, `scripts/` or dependencies line by line.
5. Merge. If another open PR then conflicts, its Worker rebases and it is verified again.

## 8. When something goes wrong

| Situation | Action |
| --- | --- |
| Worker needs a file it does not own | It stops; the Orchestrator proposes a contract change in its own PR |
| Verifier fails twice | Owner decides: fix the contract, or reassign |
| A session dies | State is in git and PR comments; start a new Orchestrator with the same prompt |
| Leftover worktrees | `git worktree list`, then `git worktree remove <path>` |
| Disk clutter | `~/Downloads/_foumar/` can be deleted when no run is active |

macOS may ask to let the terminal access `Downloads`; allow it or set `FOUMAR_TMP` elsewhere (keep `_foumar` in the path, the guard relies on it).
