#!/usr/bin/env python3
"""Usage: python3 scripts/verify_pr.py <PR number> <task id>
Builds a clean clone, runs deterministic checks, then a fresh Antigravity Verifier.
The prompt is fixed here so no worker or orchestrator text reaches the Verifier."""
import json
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = pathlib.Path(os.environ.get("FOUMAR_TMP", "~/Downloads/_foumar")).expanduser() / "verify"

def run(*cmd, cwd=ROOT, check=True, env=None):
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"$ {' '.join(cmd)}\n{r.stdout}{r.stderr}")
    return r

def front_list(text, key):
    for line in text.split("---")[1].splitlines():
        if line.startswith(key + ":"):
            return json.loads(line.split(":", 1)[1])
    sys.exit(f"contract has no '{key}'")

def main(pr, task):
    info = json.loads(run("gh", "pr", "view", pr, "--json", "headRefName,headRefOid").stdout)
    sha, branch = info["headRefOid"], info["headRefName"]
    if branch != f"task/{task}":
        sys.exit(f"PR branch {branch} does not match task/{task}")
    url = run("git", "remote", "get-url", "origin").stdout.strip()
    clone = BASE / f"PR-{pr}-{sha[:7]}"
    shutil.rmtree(clone, ignore_errors=True)
    BASE.mkdir(parents=True, exist_ok=True)
    run("git", "clone", "--quiet", url, str(clone), cwd=BASE)
    run("git", "checkout", "--quiet", sha, cwd=clone)

    # Contract and agent rules come from main, never from the branch under review.
    found = run(
        "git", "ls-tree", "--name-only", "origin/main", "docs/tasks/", cwd=clone
    ).stdout.split()
    match = [f for f in found if pathlib.Path(f).name.startswith(task + "-")]
    if len(match) != 1:
        sys.exit(f"expected one contract for {task} on main, found {match}")
    contract = run("git", "show", f"origin/main:{match[0]}", cwd=clone).stdout
    changed = run(
        "git", "diff", "--name-only", "--no-renames", "origin/main...HEAD", cwd=clone
    ).stdout.split("\n")
    owns = front_list(contract, "owns")
    outside = [
        f
        for f in changed
        if f and not any(f == o or (o.endswith("/") and f.startswith(o)) for o in owns)
    ]
    if outside:
        return report(pr, sha, "FAIL", "Files outside the contract: " + ", ".join(outside))

    diff = run("git", "diff", "origin/main...HEAD", cwd=clone).stdout
    run("git", "checkout", "--quiet", "origin/main", "--", ".agents", "AGENTS.md", cwd=clone)
    out = clone / ".verify"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    (out / "contract.md").write_text(contract)
    (out / "diff.patch").write_text(diff)

    # PR code runs here: drop credentials from the environment first.
    env = {k: v for k, v in os.environ.items()
           if not any(s in k.upper() for s in ("KEY", "TOKEN", "SECRET", "PASSWORD"))}
    log, ok = [], True
    for cmd in (["uv", "sync", "--locked"],
                ["uv", "run", "pytest", "tests", "-q"],
                ["uv", "run", "ruff", "check", "."],
                ["uv", "run", "pyright"]):
        r = run(*cmd, cwd=clone, check=False, env=env)
        log.append(f"$ {' '.join(cmd)}  -> exit {r.returncode}\n{r.stdout}{r.stderr}")
        ok = ok and r.returncode == 0
    (out / "checks.txt").write_text("\n".join(log))
    if not ok:
        return report(
            pr, sha, "FAIL", "Deterministic checks failed; see " + str(out / "checks.txt")
        )

    (out / "verdict.json").unlink(missing_ok=True)
    run("agy", "--agent", "foumar-verifier", "--print-timeout", "20m", "-p",
        f"Verify the change at head_sha {sha}. Follow your agent instructions.", cwd=clone, env=env)
    try:
        v = json.loads((out / "verdict.json").read_text())
        assert v["head_sha"] == sha and v["verdict"] in ("PASS", "FAIL") and v["criteria"]
        if v["verdict"] == "PASS":
            assert all(c["met"] is True for c in v["criteria"])
            assert not any(f["severity"] == "blocker" for f in v.get("findings", []))
    except Exception as exc:
        return report(pr, sha, "FAIL", f"No valid verdict ({exc!r}).")
    report(pr, sha, v["verdict"], "```json\n" + json.dumps(v, indent=2) + "\n```")

def report(pr, sha, verdict, detail):
    run("gh", "pr", "comment", pr, "--body", f"**Verifier: {verdict}** for `{sha}`\n\n{detail}")
    print(verdict)
    sys.exit(0 if verdict == "PASS" else 1)

if __name__ == "__main__":
    if len(sys.argv) != 3 or not sys.argv[1].isdigit():
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
