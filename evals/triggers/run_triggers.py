#!/usr/bin/env python3
"""Trigger-routing eval for the phase-1 skills. Installs unslop, technical-writing, and reflect into a
throwaway project, gives the child only the Skill tool, sends each prompt, and records which skill it loads first
(the child is stopped at the first Skill call). Built-in Claude Code skills stay visible as competitors.

Usage: run_triggers.py --model haiku --label current [--skills-dir skills] [--jobs 6] [--ids u1,t3]
Writes evals/triggers/results/<date>/<label>-<model>.json.

A prompt with a "fixture" tests a job in a real folder: the child also gets the file tools, and is stopped at its first
edit or delegation, which counts as starting work without a skill. Those prompts run only when --ids or --group names them.
"""
import argparse
import json
import os
import shutil
import subprocess
import re
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PHASE1 = ["unslop", "technical-writing", "reflect"]
JOB_SKILLS = PHASE1 + ["tokenomics"]
JOB_TOOLS = "Skill,Read,Glob,Grep,Edit,Write,Agent"


def env_for(home):
    env = {k: v for k, v in os.environ.items() if k not in (
        "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_REMOTE_SESSION_ID", "CLAUDE_CODE_CHILD_SESSION", "CLAUDECODE")}
    env.update(HOME=str(home), CLAUDE_CODE_SYNC_SKILLS="0", CLAUDE_CODE_SYNC_PLUGINS="0",
               CLAUDE_CODE_POST_TURN_MEMORY="0")
    return env


def one(p, model, skills_dir):
    base = Path(tempfile.mkdtemp(prefix="trig-"))
    work, home = base / "work", base / "home"
    home.mkdir()
    job = p.get("fixture")
    known = JOB_SKILLS if job else PHASE1
    if job == "incidents":
        subprocess.run([sys.executable, str(ROOT / "evals/tokenomics/cases/incidents/generate.py"), str(work)], check=True)
    elif job:
        shutil.copytree(ROOT / "evals/tokenomics/cases" / job / "fixture", work)
    for s in known:
        shutil.copytree(skills_dir / s, work / ".claude" / "skills" / s)
    # Windows ignores HOME, and the temp folder sits inside the real one. Keep the user's own skills and CLAUDE.md out.
    settings = base / "settings.json"
    settings.write_text(json.dumps({"claudeMdExcludes": [(Path.home() / ".claude/CLAUDE.md").as_posix()]}))
    t0 = time.time()
    proc = subprocess.Popen(["claude", "-p", p["prompt"], "--model", model, "--output-format", "stream-json",
                             "--verbose", "--tools", JOB_TOOLS if job else "Skill", "--permission-mode",
                             "bypassPermissions", "--no-session-persistence", "--setting-sources", "project",
                             "--strict-mcp-config", "--settings", str(settings)],
                            cwd=work, env=env_for(home), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            stdin=subprocess.DEVNULL, text=True, encoding="utf-8")
    called, err, said, started, seen = [], None, "", None, None
    try:
        for line in proc.stdout:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("type") == "assistant":
                for c in d["message"].get("content", []):
                    if c.get("type") == "tool_use" and c.get("name") == "Skill":
                        called.append(c["input"].get("skill"))
                    elif c.get("type") == "tool_use" and c.get("name") == "Read" and re.search(
                            r"skills[\\/][\w-]+[\\/]SKILL\.md$", str(c["input"].get("file_path"))):
                        called.append(Path(c["input"]["file_path"]).parent.name)  # read the file instead of loading it
                    elif c.get("type") == "tool_use" and c.get("name") in ("Edit", "Write", "Agent"):
                        started = started or c["name"]
                    elif c.get("type") == "text":
                        said += c["text"]
            elif d.get("type") == "user" and not called:
                # A "/name" prompt expands the skill directly, with no Skill tool call.
                content = d["message"].get("content")
                texts = [content] if isinstance(content, str) else [
                    c.get("text", "") for c in content or [] if isinstance(c, dict)]
                for t in texts:
                    m = re.search(r"Base directory for this skill: \S*/skills/([\w-]+)", t or "")
                    if m:
                        called.append(m.group(1))
            if d.get("type") == "system" and d.get("subtype") == "init":
                seen = d.get("skills")
            if d.get("type") == "result":
                if d.get("is_error") or d.get("terminal_reason") == "api_error":
                    err = str(d.get("result"))[:200]
                break
            # A job can load several skills, so keep going until the wanted one loads or the work starts.
            if (called and not job) or started or any(str(c).split(":")[-1] in p["ok"] for c in called):
                break
            if time.time() - t0 > 240:
                err = "timeout"
                break
    finally:
        proc.kill()
        proc.wait()
        shutil.rmtree(base, ignore_errors=True)
    wanted = [c for c in called if job and str(c).split(":")[-1] in p["ok"]]
    first = next((c.split(":")[-1] for c in wanted or called if c and c.split(":")[-1] in known), None)
    other = [c for c in called if c and (c.split(":")[-1] not in known or job and c.split(":")[-1] != first)]
    got = first or "none"
    return {"id": p["id"], "prompt": p["prompt"], "ok": p["ok"], "tag": p.get("tag"), "got": got,
            "other_skills": other, "pass": got in p["ok"], "error": err, "seconds": round(time.time() - t0, 1), "said": said[:240],
            "started_with": started, "skills_listed": seen}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--label", default="current")
    ap.add_argument("--skills-dir", default=str(ROOT / "skills"))
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--ids")
    ap.add_argument("--group", help="run only the prompts with this group, such as tuning or held-out")
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--rep-start", type=int, default=1)
    ap.add_argument("--date", default="2026-10-05")
    a = ap.parse_args()
    prompts = json.load(open(HERE / "prompts.json", encoding="utf-8"))["prompts"]
    if a.ids:
        prompts = [p for p in prompts if p["id"] in a.ids.split(",")]
    elif a.group:
        prompts = [p for p in prompts if p.get("group") == a.group]
    else:
        prompts = [p for p in prompts if not p.get("fixture")]
    with ThreadPoolExecutor(a.jobs) as ex:
        rows = list(ex.map(lambda pr: dict(one(pr[0], a.model, Path(a.skills_dir)), rep=pr[1]),
                           [(p, k) for k in range(a.rep_start, a.rep_start + a.reps) for p in prompts]))
    out = HERE / "results" / a.date / ("%s-%s.json" % (a.label, a.model))
    out.parent.mkdir(parents=True, exist_ok=True)
    old = {(r["id"], r.get("rep", 1)): r for r in json.load(open(out))["rows"]} if out.exists() else {}
    old.update({(r["id"], r["rep"]): r for r in rows})
    rows = sorted(old.values(), key=lambda r: (r["id"], r["rep"]))
    json.dump({"model": a.model, "label": a.label, "rows": rows}, open(out, "w"), indent=1)
    for r in rows:
        print("%s %-3s #%d got=%-17s ok=%s %s%s" % ("PASS" if r["pass"] else "FAIL", r["id"], r["rep"], r["got"], r["ok"],
                                              r["tag"] or "", " ERR " + r["error"] if r["error"] else ""))
    errs = sum(1 for r in rows if r["error"])
    print("pass %d/%d (errors %d)" % (sum(r["pass"] for r in rows), len(rows), errs))


if __name__ == "__main__":
    main()
