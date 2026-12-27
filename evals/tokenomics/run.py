#!/usr/bin/env python3
"""Compare Opus alone with Opus plus the tokenomics skill on the same planned jobs.

Usage: run.py [--cases ledger,incidents,smallfix] [--arms baseline,skill] [--runs 1,2,3] [--jobs 2]
              [--model claude-opus-5-6] [--effort medium] [--date YYYY-MM-DD] [--max-usd 6] [--claude PATH]
              [--candidate DIR]

The `candidate` arm is the skill arm with skills/tokenomics and agents/ taken from DIR, a second copy of this repo.
A case with a case.json carries its own prompt, and can run one agent from agents/ directly instead of the skill.

Needs a signed-in `claude` CLI. Every run is a real session on your account. Idempotent: a finished run is skipped, so
rerun the same command to resume. Results land in evals/tokenomics/results/<date>/<case>/<arm>/run-N/.

Each run gets a fresh git repo in the temp folder. Children load project settings only, so your own CLAUDE.md, skills,
agents, hooks, and MCP servers stay out. The skill arm gets this checkout's tokenomics skill, the agents in agents/, and
a throwaway claude-brain vault with a local remote, so no run reads or writes the real vault."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import grade  # noqa: E402

TASK = "Carry out the plan in PLAN.md, start to finish. I'm away, so don't stop to ask; proceed without confirmation."
SUFFIX = {"baseline": " Do not load or invoke any skill.",
          "skill": " Use the tokenomics skill to route the plan. My claude-brain vault is checked out at %s."}
TOOLS = ["Read", "Edit", "Write", "Glob", "Grep", "Agent", "Skill", "SendMessage", "TodoWrite", "TaskCreate",
         "TaskUpdate", "TaskGet", "TaskList", "TaskOutput"]
SHELL = ["python", "python3", "py", "git", "ls", "cat", "head", "tail", "wc", "grep", "find", "diff", "mkdir", "echo",
         "printf", "cd", "sed", "sort", "date", "test"]
LESSON = "Tell the agent to run the tests as `python -W error -m unittest discover -s tests` before it reports."
NOTE = "---\ntype: area\ncreated: 2026-12-22\ntags: [tokenomics]\nprovider: claude\nreview_status: pending\n---\n\n" \
       "Kept by the tokenomics skill. See [[Claude Brain]].\n\n"
HEADER = "| date | project | task ID | shape | main model | tier | tier model | package | result " \
         "(pass/fix/escalate/blocked/inline) | tokens in/out | turns | notes |"


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=eval", "-c", "user.email=eval@example.invalid", *args], cwd=cwd,
                   check=True, capture_output=True)


def make_work(case, work):
    if case == "incidents":
        subprocess.run([sys.executable, str(HERE / "cases/incidents/generate.py"), str(work)], check=True)
    else:
        src = (grade.case_spec(case) or {}).get("fixture", case)
        shutil.copytree(HERE / "cases" / src / "fixture", work, ignore=shutil.ignore_patterns("__pycache__"))
    git(work, "init", "-q", "-b", "main")
    (work / ".git/info/exclude").write_text(".claude/\n__pycache__/\n", encoding="utf-8")
    git(work, "add", "-A")
    git(work, "commit", "-qm", "Start")


def make_vault(base):
    vault = base / "claude-brain"
    d = vault / "50 Claude/Tokenomics"
    d.mkdir(parents=True)
    (d / ".gitattributes").write_text("*.md merge=union\n", encoding="utf-8")
    (d / "routing-log.md").write_text(NOTE + HEADER + "\n" + "|---" * 12 + "|\n", encoding="utf-8")
    (d / "routing-lessons.md").write_text(NOTE + "- 2026-12-22 | sonnet-5.6 | write-heavy | %s\n" % LESSON,
                                          encoding="utf-8")
    git(base, "init", "-q", "--bare", "-b", "main", "brain.git")
    git(vault, "init", "-q", "-b", "main")
    for k, v in (("user.name", "eval"), ("user.email", "eval@example.invalid")):
        git(vault, "config", k, v)
    git(vault, "remote", "add", "origin", str(base / "brain.git"))
    git(vault, "add", "-A")
    git(vault, "commit", "-qm", "Start")
    git(vault, "push", "-qu", "origin", "main")
    return vault


def log_rows(vault):
    """The rows this run added to the routing log, as dicts."""
    p = vault / "50 Claude/Tokenomics/routing-log.md"
    out = []
    for line in p.read_text(encoding="utf-8").splitlines() if p.exists() else []:
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(c) >= 12 and c[0] != "date" and set(c[0]) - set("-: "):
            out.append({"task": c[2], "shape": c[3], "tier": c[5], "tier_model": c[6], "result": c[8].lower(),
                        "notes": " | ".join(c[11:])})
    return out


def read_stream(path, work):
    """Pull the result, the delegations, and Main's own edits after the first delegation out of a stream-json file."""
    result, init, skills, agents, late_edits, events = {}, {}, [], [], [], []
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") == "result":
            result = d
        elif d.get("type") == "system" and d.get("subtype") == "init":
            init = init or d
        elif d.get("type") == "assistant" and not d.get("parent_tool_use_id"):
            for c in d["message"].get("content", []):
                if c.get("type") == "text":
                    events.append(("text", c.get("text", "")))
                if c.get("type") != "tool_use":
                    continue
                i = c.get("input") or {}
                if c["name"] in ("Skill", "Edit", "Write", "Agent", "Task"):
                    events.append(("skill", i.get("skill")) if c["name"] == "Skill" else ("edit", i.get("file_path")))
                if c["name"] == "Skill":
                    skills.append(i.get("skill"))
                elif c["name"] in ("Agent", "Task"):
                    agents.append({"type": i.get("subagent_type"), "model": i.get("model"), "brief": i.get("prompt", "")})
                elif c["name"] in ("Edit", "Write") and agents:
                    f = os.path.normcase(str(i.get("file_path", "")))
                    if not os.path.isabs(f) or f.startswith(os.path.normcase(str(work))):
                        late_edits.append(os.path.basename(f))
    return result, init, skills, agents, late_edits, events


def run_one(a, case, arm, n):
    out = HERE / "results" / a.date / case / arm / ("run-%d" % n)
    tag = "%s/%s/run-%d" % (case, arm, n)
    if (out / "metrics.json").exists():
        return "skip " + tag
    base = Path(tempfile.mkdtemp(prefix="tokenomics-%s-%s-%d-" % (case, arm, n))).resolve()
    work = base / "work"
    make_work(case, work)
    # On Windows the temp folder is inside the home folder, so the CLI finds ~/.claude/CLAUDE.md as a parent's project file.
    settings = base / "settings.json"
    settings.write_text(json.dumps({"claudeMdExcludes": [(Path.home() / ".claude/CLAUDE.md").as_posix()]}),
                        encoding="utf-8")
    cmd = [a.claude, "-p", "--model", a.model, "--effort", a.effort, "--output-format", "stream-json", "--verbose",
           "--permission-mode", "acceptEdits", "--setting-sources", "project", "--strict-mcp-config",
           "--settings", str(settings), "--disallowedTools", "PowerShell",  # SHELL below allows Bash commands only
           "--max-budget-usd", str(a.max_usd), "--allowedTools", ",".join(TOOLS + ["Bash(%s:*)" % s for s in SHELL])]
    spec = grade.case_spec(case) or {}
    root = Path(a.candidate).resolve() if arm == "candidate" else ROOT
    prompt = spec.get("prompt") or TASK + SUFFIX["baseline" if arm == "baseline" else "skill"]
    vault = None
    if arm != "baseline":
        shutil.copytree(root / "skills/tokenomics", work / ".claude/skills/tokenomics")
        shutil.copytree(root / "agents", work / ".claude/agents")
        if spec.get("agent"):
            cmd += ["--agent", spec["agent"]]
    if arm != "baseline" and not spec:
        vault = make_vault(base)
        cmd += ["--add-dir", str(vault)]
        prompt = prompt % vault
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_CODE_SESSION") and k not in (
        "CLAUDECODE", "CLAUDE_CODE_CHILD_SESSION", "CLAUDE_CODE_REMOTE_SESSION_ID", "CLAUDE_EFFORT")}
    env.update(CLAUDE_CODE_SYNC_SKILLS="0", CLAUDE_CODE_SYNC_PLUGINS="0", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1",
               PYTHONUTF8="1")
    t0 = time.time()
    with open(base / "stream.jsonl", "w", encoding="utf-8") as fh:
        # The prompt goes in on stdin: a variadic flag would swallow it, and Windows .cmd shims mangle quotes.
        r = subprocess.run(cmd, cwd=work, env=env, input=prompt, stdout=fh, stderr=subprocess.PIPE, text=True,
                           encoding="utf-8", timeout=a.timeout)
    result, init, skills, agents, late, events = read_stream(base / "stream.jsonl", work)
    if not result or (result.get("is_error") and not result.get("total_cost_usd")):
        return "FAIL %s rc=%s %s %s (kept %s)" % (tag, r.returncode, r.stderr[-300:], str(result.get("result"))[:300], base)
    usage = result.get("modelUsage", {})
    rows = log_rows(vault) if vault else []
    sonnet = [x["brief"] for x in agents if x["type"] == "worker" or "sonnet" in str(x["model"])]
    try:
        g = grade.grade(case, work)
    except Exception as e:  # output too broken to grade is a failed run, and its cost still counts
        g = {"accepted": False, "summary": {"passed": 0, "failed": 1, "total": 1, "pass_rate": 0.0},
             "expectations": [{"text": "output can be graded", "passed": False, "evidence": repr(e)}]}
    m = {"case": case, "arm": arm, "run": n, "cli": init.get("claude_code_version"), "model": init.get("model"),
         "skill_version": next(x.split()[1] for x in (root / "skills/tokenomics/SKILL.md").read_text(
             encoding="utf-8").splitlines() if x.startswith("Version:")) if arm != "baseline" else None,
         "effort": a.effort, "cost_usd": result.get("total_cost_usd"),
         "cost_by_model": {k: round(v.get("costUSD", 0), 4) for k, v in usage.items()},
         "output_tokens_by_model": {k: v.get("outputTokens", 0) for k, v in usage.items()},
         "usage": usage, "seconds": round(time.time() - t0), "turns": result.get("num_turns"),
         "ended": result.get("subtype"), "skills_called": skills, "accepted": g["accepted"],
         "checks": g["summary"], "delegations": [{"type": x["type"], "model": x["model"], "brief_chars": len(x["brief"])}
                                                 for x in agents],
         "main_edits_after_delegating": late, "log": rows,
         "lesson_applied": all("-W error" in b for b in sonnet) if sonnet else None,
         "denied": [d.get("tool_name") for d in result.get("permission_denials", [])]}
    if spec:
        m.update(split=spec["split"], tokens=sum(v.get(k, 0) for v in usage.values() for k in (
            "inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")))
    if spec.get("type") == "routing-stated":
        m["routing_stated"] = grade.routing(events)
    problems = []
    if arm != "baseline" and not spec.get("agent") and not any("tokenomics" in str(s) for s in skills):
        problems.append("the skill never loaded")
    if arm == "baseline" and any("tokenomics" in str(s) for s in skills):
        problems.append("the baseline loaded tokenomics")
    m["problems"] = problems
    out.mkdir(parents=True, exist_ok=True)
    clean = lambda s: s.replace(str(base), "<run>").replace(base.as_posix(), "<run>")  # noqa: E731
    (out / "final_message.md").write_text(clean(result.get("result") or ""), encoding="utf-8")
    (out / "briefs.md").write_text(clean("\n\n".join("## %s\n\n%s" % (x["type"], x["brief"]) for x in agents)),
                                   encoding="utf-8")
    (out / "grading.json").write_text(json.dumps(g, indent=1), encoding="utf-8")
    (out / "metrics.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
    return "done %s $%.2f %s%s %d/%d checks, %d delegations, %ds %s (work kept in %s)" % (
        tag, m["cost_usd"], "routing stated: %s, " % m["routing_stated"] if "routing_stated" in m else "", "accepted" if g["accepted"] else "NOT accepted", g["summary"]["passed"],
        g["summary"]["total"], len(agents), m["seconds"], "; ".join(problems), base)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", default="ledger,incidents,smallfix")
    ap.add_argument("--arms", default="baseline,skill")
    ap.add_argument("--runs", default="1,2,3")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--model", default="claude-opus-5-6")
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--date", default=date.today().isoformat())
    ap.add_argument("--max-usd", type=float, default=6)
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--claude", default=shutil.which("claude"))
    ap.add_argument("--candidate", help="a second copy of this repo, for the candidate arm")
    a = ap.parse_args()
    if "candidate" in a.arms.split(",") and not a.candidate:
        sys.exit("the candidate arm needs --candidate DIR")
    if not a.claude:
        sys.exit("claude isn't on PATH; pass --claude PATH")
    arms = a.arms.split(",")
    jobs = []
    for n in map(int, a.runs.split(",")):  # alternate which arm goes first, so neither always gets the warmer cache
        for case in a.cases.split(","):
            jobs += [(case, arm, n) for arm in (arms if n % 2 else arms[::-1])]
    bad = 0
    with ThreadPoolExecutor(a.jobs) as ex:
        for f in [ex.submit(run_one, a, *j) for j in jobs]:
            try:
                msg = f.result()
            except Exception as e:  # keep the other runs going
                msg = "FAIL " + repr(e)
            bad += msg.startswith("FAIL")
            print(msg, flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
