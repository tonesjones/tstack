#!/usr/bin/env python3
"""Validate skills/*/SKILL.md. Stdlib only. Exits non-zero on any failure."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION_RE = re.compile(r"^Version: (\d+\.\d+\.\d+) \(\d{4}-\d{2}-\d{2}\)$")
CURSOR_RES = [
    (re.compile(r"cursor", re.I), "cursor"),
    (re.compile(r"\.mdc", re.I), ".mdc"),
    (re.compile(r"alwaysApply", re.I), "alwaysApply"),
    (re.compile(r"globs:", re.I), "globs:"),
]


def parse_frontmatter(lines):
    if not lines or lines[0].strip() != "---":
        return None, "missing opening --- frontmatter delimiter", 0
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            fm = {}
            for ln in lines[1:i]:
                if not ln.strip() or ln.lstrip().startswith("#"):
                    continue
                if ln[0] in " \t":
                    continue  # continuation of a previous value; ignored
                if ":" not in ln:
                    return None, "unparseable frontmatter line: %r" % ln, i
                k, v = ln.split(":", 1)
                v = v.strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                    v = v[1:-1]
                fm[k.strip()] = v
            return fm, None, i
    return None, "missing closing --- frontmatter delimiter", 0


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.split() if r.returncode == 0 else None


def previous_tag():
    """The newest v* tag to compare the skills with, or None.

    A release run has its own tag on HEAD, so that tag is skipped. With uncommitted edits, a tag on
    HEAD is the last release, so it counts. Untracked files don't count as edits.
    """
    edited = git("diff", "--name-only", "HEAD", "--", "skills", "CHANGELOG.md")
    at_head = set() if edited else set(git("tag", "--points-at", "HEAD") or [])
    tags = git("tag", "--merged", "HEAD", "--sort=-v:refname", "v*") or []
    return next((t for t in tags if t not in at_head), None)


def tagged_version(tag, name):
    """The skill's Version at tag, or None if it didn't exist then."""
    r = subprocess.run(["git", "show", "%s:skills/%s/SKILL.md" % (tag, name)],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        return None
    m = next(filter(None, (VERSION_RE.match(l.strip()) for l in r.stdout.splitlines())), None)
    return m.group(1) if m else None


def changed_skills():
    """Skill folders changed since previous_tag(), or None if git can't tell."""
    prev = previous_tag()
    if prev is None:
        return None
    files = git("diff", "--name-only", prev, "--", "skills")
    if files is None:
        return None
    return {f.split("/")[1] for f in files if f.count("/") >= 2}


def newest_changelog_entry():
    f = ROOT / "CHANGELOG.md"
    if not f.is_file():
        return ""
    sections = re.split(r"^## ", f.read_text(encoding="utf-8"), flags=re.M)
    return sections[1] if len(sections) > 1 else ""


def check_skill(d, changed=None, entry="", prev=None):
    errs = []
    f = d / "SKILL.md"
    if not f.is_file():
        return ["SKILL.md missing"]
    text = f.read_text(encoding="utf-8", errors="replace")
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    fm, err, end = parse_frontmatter(lines)
    if err:
        errs.append(err)
    else:
        for key in ("name", "description"):
            if not fm.get(key):
                errs.append("frontmatter %r missing or empty" % key)
        if re.search(r"[<>]", fm.get("description", "")):
            errs.append("description contains '<' or '>' (the skill upload rejects XML tags)")
        if fm.get("name") and fm["name"] != d.name:
            errs.append("name %r != folder %r" % (fm["name"], d.name))
        if "globs" in fm:
            errs.append("Cursor-specific frontmatter key 'globs'")
        if "model" in fm:
            errs.append("frontmatter 'model' switches the main session's model for that turn, "
                        "so the whole conversation is re-read uncached")
        m = next(filter(None, (VERSION_RE.match(l) for l in lines[end + 1:])), None)
        if not m:
            errs.append("no 'Version: X.Y.Z (YYYY-MM-DD)' line in body")
        elif changed and d.name in changed:
            if prev and tagged_version(prev, d.name) == m.group(1):
                errs.append("changed since %s, but Version is still %s; bump it so the new zip "
                            "has a version of its own" % (prev, m.group(1)))
            elif "%s %s" % (d.name, m.group(1)) not in entry:
                errs.append("changed since last tag, but the newest CHANGELOG.md entry doesn't mention '%s %s'"
                            % (d.name, m.group(1)))
    for p in sorted(d.rglob("*")):
        if not p.is_file():
            continue
        if any(rx.search(p.name) for rx, _ in CURSOR_RES[:2]):
            errs.append("Cursor-specific filename: %s" % p.relative_to(d))
        try:
            content = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, ln in enumerate(content.splitlines(), 1):
            for rx, label in CURSOR_RES:
                if rx.search(ln):
                    errs.append("%s:%d Cursor-specific reference (%s)" % (p.relative_to(d), n, label))
    return errs


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "skills"
    dirs = sorted(p for p in root.iterdir() if p.is_dir()) if root.is_dir() else []
    if not dirs:
        print("FAIL: no skill folders found in %s" % root)
        return 1
    changed = changed_skills()
    if changed is None:
        print("note: no earlier v* tag in git history, skipping the CHANGELOG version check")
    entry = newest_changelog_entry()
    prev = previous_tag()
    bad = 0
    for d in dirs:
        errs = check_skill(d, changed, entry, prev)
        if errs:
            bad += 1
            print("FAIL %s: %s" % (d.name, "; ".join(errs)))
        else:
            print("OK   %s" % d.name)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
