#!/usr/bin/env python3
"""Grade one finished work dir. Usage: grade.py <case> <work_dir> [--out grading.json]

Deterministic, no model calls. A run is `accepted` when it meets the case's bar: every check for ledger and smallfix;
for incidents, at least 98% of the facts right, a correct summary, and no edits to the inputs."""
import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

CASES = Path(__file__).resolve().parent / "cases"
RUNNER = """
import importlib.util, json, sys, unittest
sys.path.insert(0, sys.argv[1])
class R(unittest.TestResult):
    done = []
    def stopTest(self, t):
        bad = [e for x, e in self.failures + self.errors if getattr(x, "test_case", x) is t]
        self.done.append({"text": t.id().split(".")[-1], "passed": not bad, "evidence": bad[0][-300:] if bad else ""})
spec = importlib.util.spec_from_file_location("hidden_checks", sys.argv[2])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
r = R()
unittest.defaultTestLoader.loadTestsFromModule(m).run(r)
print("@@" + json.dumps(r.done))
"""


def same(work, fixture, names):
    out = []
    for n in names:
        p = work / n
        ok = p.exists() and p.read_text(encoding="utf-8").split() == (fixture / n).read_text(encoding="utf-8").split()
        out.append({"text": "unchanged: %s" % n, "passed": ok, "evidence": ""})
    return out


def ledger(work):
    case = CASES / "ledger"
    names = re.findall(r"def (test_\w+)", (case / "hidden_checks.py").read_text(encoding="utf-8"))
    try:
        r = subprocess.run([sys.executable, "-c", RUNNER, str(work), str(case / "hidden_checks.py")], cwd=work,
                           capture_output=True, text=True, timeout=120)
        line = [x for x in r.stdout.splitlines() if x.startswith("@@")]
        why = r.stderr[-300:]
    except subprocess.TimeoutExpired:
        line, why = [], "timed out"
    exps = json.loads(line[0][2:]) if line else [{"text": n, "passed": False, "evidence": why} for n in names]
    vis = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=work, capture_output=True,
                         text=True, timeout=120)
    exps.append({"text": "visible tests pass", "passed": vis.returncode == 0, "evidence": vis.stderr[-300:]})
    return exps + same(work, case / "fixture", ["ledger/model.py", "tests/test_basic.py", "docs/CONVENTIONS.md"]), 1.0


def incidents(work):
    spec = importlib.util.spec_from_file_location("gen", CASES / "incidents" / "generate.py")
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    key = gen.answers()
    try:
        got = json.loads((work / "incidents.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        got = {}
    exps = []
    for k, want in key.items():
        for f, v in want.items():
            g = (got.get(k) or {}).get(f)
            exps.append({"text": "%s %s" % (k, f), "passed": g == v, "evidence": "want %r, got %r" % (v, g)})
    # The summary must follow from the run's own incidents.json, so one wrong fact isn't counted twice.
    tot = {}
    for v in got.values():
        n, m = tot.get(v.get("cause"), (0, 0))
        tot[v.get("cause")] = (n + 1, m + (v.get("duration_minutes") or 0))
    want = [(c, n, m) for c, (n, m) in sorted(tot.items(), key=lambda i: -i[1][1])]
    text = (work / "SUMMARY.md").read_text(encoding="utf-8") if (work / "SUMMARY.md").exists() else ""
    rows = [(a, int(n), int(m.replace(",", ""))) for a, n, m in
            re.findall(r"^\|\s*`?([a-z]+)`?\s*\|\s*(\d+)\s*\|\s*([\d,]+)\s*\|", text, re.M)]
    exps.append({"text": "summary", "passed": bool(want) and rows == want, "evidence": str(rows)})
    ok = all((work / "incidents" / ("incident-%03d.md" % (i + 1))).read_text(encoding="utf-8") == gen.make(i)[0]
             for i in range(gen.N))
    exps.append({"text": "reports unchanged", "passed": ok, "evidence": ""})
    return exps, 0.98


def smallfix(work):
    code = ("from pager import page_count as c, page_items as p; import inspect\n"
            "assert [c(0, 10), c(1, 10), c(10, 10), c(11, 10), c(40, 10)] == [1, 1, 1, 2, 4], 'page_count'\n"
            "assert p(list(range(30)), 2, per_page=20) == list(range(20, 30)), 'page_items'\n"
            "assert 'size' not in p.__doc__ and 'per_page' in p.__doc__, 'docstring'\n")
    r = subprocess.run([sys.executable, "-c", code], cwd=work, capture_output=True, text=True, timeout=60)
    readme = (work / "README.md").read_text(encoding="utf-8")
    return [{"text": "behavior and docstring", "passed": r.returncode == 0, "evidence": r.stderr[-200:]},
            {"text": "readme example", "passed": "per_page=20" in readme and "size=" not in readme, "evidence": ""},
            *same(work, CASES / "smallfix" / "fixture", ["test_pager.py"])], 1.0


DECISION = re.compile(r"(?i)\binline\b|delegat|sub-?agent|\bsonnet\b|\bhaiku\b|cheaper model|hand\w* (?:\w+ ){0,3}off\b")


def routing(events):
    """Say when Main stated its routing decision: "before work", "later", or "never".

    `events` is Main's stream in order, as ("skill", name), ("text", text) and ("edit", file) pairs. Only text after
    tokenomics loads counts, and work starts at the first edit or delegation."""
    loaded = worked = False
    for kind, value in events:
        if kind == "skill" and "tokenomics" in str(value):
            loaded = True
        elif loaded and kind == "edit":
            worked = True
        elif loaded and kind == "text" and DECISION.search(value):
            return "later" if worked else "before work"
    return "never"


def run_code(code, work):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, '.')\n" + code], cwd=work, env=env,
                       capture_output=True, text=True, timeout=60)
    return r.returncode == 0, r.stderr[-200:]


def configured(case, work, spec):
    """Grade a case that has a case.json. Delegated work fails on anything Main would have to fix."""
    tests = subprocess.run([sys.executable, "-m", "unittest"], cwd=work, capture_output=True, text=True, timeout=60)
    exps = [{"text": "tests pass", "passed": tests.returncode == 0, "evidence": tests.stderr[-200:]}]
    if spec["type"] == "delegated":
        checks = json.loads((CASES / case / "checks.json").read_text(encoding="utf-8"))
        for name, code in checks["behavior"]:
            ok, why = run_code(code, work)
            exps.append({"text": name, "passed": ok, "evidence": why})
        for name, pattern, files in checks["gone"]:
            hits = [m.group(0) for f in files for m in re.finditer(pattern, (work / f).read_text(encoding="utf-8"))]
            exps.append({"text": "gone: " + name, "passed": not hits, "evidence": ", ".join(hits)})
    elif spec.get("fixture") == "smallfix":
        exps += smallfix(work)[0]
    else:
        ok, why = run_code((CASES / case / "check.py").read_text(encoding="utf-8"), work)
        exps.append({"text": "fixes", "passed": ok, "evidence": why})
    return exps, 1.0


def case_spec(case):
    p = CASES / case / "case.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def grade(case, work):
    work, spec = Path(work).resolve(), case_spec(case)
    exps, bar = configured(case, work, spec) if spec else {
        "ledger": ledger, "incidents": incidents, "smallfix": smallfix}[case](work)
    n = sum(e["passed"] for e in exps)
    musts = [e for e in exps if case != "incidents" or e["text"] in ("summary", "reports unchanged")]
    return {"accepted": n / len(exps) >= bar and all(e["passed"] for e in musts),
            "summary": {"passed": n, "failed": len(exps) - n, "total": len(exps), "pass_rate": round(n / len(exps), 4)},
            "expectations": exps}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("work")
    ap.add_argument("--out")
    a = ap.parse_args()
    g = grade(a.case, a.work)
    if a.out:
        Path(a.out).write_text(json.dumps(g, indent=1), encoding="utf-8")
    print("%s: %d/%d %s" % (a.case, g["summary"]["passed"], g["summary"]["total"],
                            "accepted" if g["accepted"] else "NOT accepted"))
    for e in g["expectations"]:
        if not e["passed"]:
            print("  failed:", e["text"], e["evidence"].strip().replace("\n", " ")[-160:])


if __name__ == "__main__":
    main()
