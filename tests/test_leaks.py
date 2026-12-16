"""Leak prevention tests for tracked files and commit metadata."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Patterns are assembled from pieces so this test file itself does not trigger them.
API_KEY_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("OpenAI-style key", re.compile(r"\b" + "sk" + r"-[A-Za-z0-9]{20,}\b")),
    ("Anthropic-style key", re.compile(r"\b" + "sk-ant" + r"-[A-Za-z0-9_-]{20,}\b")),
    ("Google API key", re.compile(r"\b" + "AIza" + r"[0-9A-Za-z_-]{35}\b")),
    ("GitHub classic PAT", re.compile(r"\b" + "ghp" + r"_[A-Za-z0-9]{36}\b")),
    ("GitHub OAuth token", re.compile(r"\b" + "gho" + r"_[A-Za-z0-9]{36}\b")),
    ("AWS access key", re.compile(r"\b" + "AKIA" + r"[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\b" + "xox" + r"[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE " + "KEY-----")),
)

PERSONAL_PATH_PATTERN = re.compile(
    r"(?:/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/|C:\\Users\\[A-Za-z0-9._-]+\\)"
)

EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
ALLOWED_EMAIL_DOMAINS = (
    "@users.noreply.github.com",
    "@example.com",
    "@example.org",
    "@example.net",
)


def _git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout


def find_path_leaks(tracked_paths: list[str]) -> list[str]:
    """Check tracked repository paths against forbidden locations and extensions."""
    leaks: list[str] = []
    for raw_path in tracked_paths:
        if not raw_path:
            continue
        p = Path(raw_path)
        parts = p.parts
        if ".foumar" in parts:
            leaks.append(f"tracked .foumar path: {raw_path}")
        if any(part == ".env" or part.startswith(".env.") for part in parts):
            leaks.append(f"tracked .env path: {raw_path}")
        if p.suffix == ".jsonl" and not raw_path.startswith("tests/fixtures/"):
            leaks.append(f"tracked .jsonl outside tests/fixtures/: {raw_path}")
    return leaks


def find_content_leaks(text: str, label: str) -> list[str]:
    """Scan text for API keys, personal filesystem paths, or personal email addresses."""
    leaks: list[str] = []
    for name, pattern in API_KEY_PATTERNS:
        if pattern.search(text):
            leaks.append(f"{label}: matched {name}")
    if PERSONAL_PATH_PATTERN.search(text):
        leaks.append(f"{label}: contains personal filesystem path")
    for match in EMAIL_PATTERN.finditer(text):
        email = match.group(0).lower()
        if not email.endswith(ALLOWED_EMAIL_DOMAINS):
            leaks.append(f"{label}: contains non-noreply email address")
            break
    return leaks


GITHUB_COMMITTER_EMAIL = "noreply" + "@github.com"  # committer on commits GitHub itself creates


def find_commit_metadata_leaks(email_lines: list[str]) -> list[str]:
    """Verify commit author/committer emails use GitHub no-reply addresses."""
    leaks: list[str] = []
    for line in email_lines:
        parts = line.strip().split()
        if len(parts) < 3:
            continue
        sha, author_email, committer_email = parts[0], parts[1].lower(), parts[2].lower()
        for role, email in (("author", author_email), ("committer", committer_email)):
            if email.endswith("@users.noreply.github.com"):
                continue
            if role == "committer" and email == GITHUB_COMMITTER_EMAIL:
                continue
            leaks.append(f"commit {sha[:7]} {role} email is not GitHub no-reply")
    return leaks


def test_no_tracked_path_or_content_leaks() -> None:
    tracked = [line for line in _git("ls-files").splitlines() if line]
    leaks = find_path_leaks(tracked)

    for rel_path in tracked:
        full_path = REPO_ROOT / rel_path
        if not full_path.is_file():
            continue
        try:
            content = full_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        leaks.extend(find_content_leaks(content, rel_path))

    assert leaks == [], "Leak check failed:\n" + "\n".join(leaks)


def test_commit_metadata_uses_noreply_address() -> None:
    # --no-merges: CI checks out GitHub's synthetic PR merge commit, which this test cannot own.
    lines = _git("log", "--no-merges", "--format=%H %ae %ce").splitlines()
    leaks = find_commit_metadata_leaks(lines)
    assert leaks == [], "Commit metadata leak check failed:\n" + "\n".join(leaks)


def test_leak_detector_catches_forbidden_paths_and_patterns() -> None:
    path_leaks = find_path_leaks(
        [
            ".foumar/report.json",
            ".env",
            ".env.local",
            "data/queries.jsonl",
            "tests/fixtures/sample.jsonl",
        ]
    )
    assert len(path_leaks) == 4
    assert not any("tests/fixtures/sample.jsonl" in leak for leak in path_leaks)

    fake_key = "sk-" + "a1b2c3d4e5f6g7h8i9j0k1l2"
    fake_path = "/Users/" + "alice/secret"
    fake_email = "alice" + "@company.org"
    assert find_content_leaks(f"token = {fake_key}", "mem")
    assert find_content_leaks(f"path = {fake_path}", "mem")
    assert find_content_leaks(f"contact = {fake_email}", "mem")
    assert not find_content_leaks(
        "contact = 12345+alice@users.noreply.github.com", "mem"
    )
    assert find_commit_metadata_leaks([f"abcdef1 {fake_email} {fake_email}"])
    noreply = "12345+alice@users.noreply.github.com"
    gh_committer = GITHUB_COMMITTER_EMAIL
    assert not find_commit_metadata_leaks([f"abcdef1 {noreply} {gh_committer}"])
    assert find_commit_metadata_leaks([f"abcdef1 {gh_committer} {noreply}"])
    assert not find_commit_metadata_leaks(
        ["abcdef1 12345+alice@users.noreply.github.com 12345+alice@users.noreply.github.com"]
    )
