#!/usr/bin/env python3
"""Antigravity PreToolUse guard. A guardrail against mistakes, NOT a security boundary."""
import json
import os
import re
import sys

BLOCKED = [
    (r"\bgh\s+pr\s+(merge|review)\b", "Only the owner approves and merges."),
    (r"\bgit\s+push\b.*(\s--force|\s-f\b|\bmain\b|\s\+\S)", "No force-push and no push to main."),
    (r"\bgit\s+add\b.*(\s-f\b|--force)", "Ignored files (data/) must not be committed."),
    (r"\brm\s+-\w*(rf|fr)\w*\s+(/|~|\$HOME)", "Destructive delete blocked."),
]

def decide(p):
    call = p.get("toolCall") or {}
    name, args = call.get("name", ""), call.get("args") or {}
    cmd = args.get("CommandLine", "")
    for pattern, why in BLOCKED:
        if re.search(pattern, cmd):
            return "deny", why
    roots = [os.path.realpath(w) for w in p.get("workspacePaths") or []]
    if not any("foumar-lab" in r for r in roots):
        targets = [cmd] + [v for v in args.values() if isinstance(v, str) and "\n" not in v
                           and v.startswith(("/", "~", "."))]
        if any("foumar-lab" in t for t in targets):
            return "deny", "Sessions for the public repository do not touch the private one."
    if any("/_foumar/verify/" in r + "/" for r in roots):
        if name not in ("read_file", "write_file", "view_file", "grep_search", "write_to_file"):
            return "deny", "The Verifier may only read its clone and write its verdict."
        paths = [v for k, v in args.items()
                 if k not in ("Content", "CodeContent", "Replacement", "Target")
                 and isinstance(v, str) and "\n" not in v and not v.startswith("{")
                 and (v.startswith(("/", "~", ".")) or ".." in v)]
        if not paths:
            return "deny", "No path argument recognised."
        for v in paths:
            v = os.path.expanduser(v)
            full = os.path.realpath(v if os.path.isabs(v) else os.path.join(roots[0], v))
            if not any(full == r or full.startswith(r + os.sep) for r in roots):
                return "deny", "Outside the verifier's clone."
            if name in ("write_file", "write_to_file") and not full.endswith(
                "/.verify/verdict.json"
            ):
                return "deny", "The Verifier writes only .verify/verdict.json."
    return "allow", ""

if __name__ == "__main__":
    try:
        decision, reason = decide(json.load(sys.stdin))
    except Exception as exc:
        decision, reason = "deny", f"guard error: {exc}"
    print(json.dumps({"decision": decision, "reason": reason}))
