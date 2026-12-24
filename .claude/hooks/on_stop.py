#!/usr/bin/env python3
"""Stop hook: run the repo's checks before Claude can finish. Stdlib only.

Runs only when the branch changes something the checks cover. Exit 2 sends Claude
back with the failure. Any other non-zero exit would let it stop.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

MAX_TRIES = 3
BRIDGES = (("skills/codex-delegate/", "tests/codex_bridge/"),        # about 30 seconds
           ("skills/antigravity-delegate/", "tests/agy_bridge/"))    # about 12 seconds
VALIDATED = ("skills/", "scripts/validate_skills.py", "CHANGELOG.md")


def git(root, *args):
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.stdout.strip() if r.returncode == 0 else ""


def find_root(payload):
    """The checkout Claude is in. CLAUDE_PROJECT_DIR doesn't follow it into a worktree."""
    project = os.environ.get("CLAUDE_PROJECT_DIR") or "."
    cwd = payload.get("cwd") or project
    top = git(cwd, "rev-parse", "--show-toplevel") if os.path.isdir(cwd) else ""
    if top and (Path(top) / "scripts" / "validate_skills.py").is_file():
        return Path(top)
    return Path(project).resolve()


def changed_files(root):
    """Files that differ from origin/main: committed, uncommitted, and untracked."""
    base = git(root, "merge-base", "HEAD", "origin/main") or "HEAD"
    return (git(root, "diff", "--name-only", base).splitlines()
            + git(root, "ls-files", "--others", "--exclude-standard").splitlines())


def checks_for(files):
    checks = []
    if any(f.startswith(VALIDATED) for f in files):
        checks.append(["scripts/validate_skills.py"])
    for bridge in BRIDGES:
        if any(f.startswith(bridge) for f in files):
            checks.append(["-m", "unittest", "discover", "-s", bridge[1].rstrip("/")])
    return checks


def main():
    payload = json.load(sys.stdin)
    # A running subagent may have half-finished edits. The hook runs again when Claude next stops.
    if any("agent_type" in t for t in payload.get("background_tasks") or []):
        return 0
    root = find_root(payload)
    tries_file = root / git(root, "rev-parse", "--git-path", "claude-stop-tries")

    failures = []
    for args in checks_for(changed_files(root)):
        r = subprocess.run([sys.executable, *args], cwd=root, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            failures.append("python %s failed:\n%s" % (" ".join(args), r.stdout[-4000:]))
    if not failures:
        tries_file.unlink(missing_ok=True)
        return 0

    # stop_hook_active is false on the first stop of a turn, so the count starts over there.
    tries = 1
    if payload.get("stop_hook_active") and tries_file.is_file():
        tries = int(tries_file.read_text()) + 1
    if tries > MAX_TRIES:
        tries_file.unlink()
        print(json.dumps({"systemMessage": "The repo checks still fail after %d tries. "
                                           "Don't merge until they pass." % MAX_TRIES}))
        return 0
    tries_file.write_text(str(tries))
    # Claude Code ignores exit 2 when stdout is empty and stderr says "No such file".
    print("Repo checks failed")
    print("\n".join(failures) + "\nFix the cause. Don't edit a check to make it pass. If a check is "
          "wrong or you need the user, say what's blocking you.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
