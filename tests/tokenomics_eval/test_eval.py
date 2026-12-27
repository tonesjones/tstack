"""Check the tokenomics graders and runner without calling a model."""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EV = Path(__file__).resolve().parents[2] / "evals/tokenomics"
sys.path[:0] = [str(EV), str(EV / "cases/incidents")]
import generate  # noqa: E402
import grade  # noqa: E402
import run  # noqa: E402

FAKE = '''#!%s
import json, sys
from pathlib import Path
prompt = sys.stdin.read()
skill = "Use the tokenomics skill" in prompt
if not skill:
    Path("README.md").unlink()
def say(name, **i):
    print(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": i}]}}))
print(json.dumps({"type": "system", "subtype": "init", "model": "fake"}))
if skill:
    assert Path(".claude/skills/tokenomics/SKILL.md").exists() and Path(".claude/agents/worker.md").exists()
    say("Skill", skill="tokenomics")
    say("Agent", subagent_type="worker", prompt="run python -W error -m unittest")
    say("Edit", file_path=str(Path("pager.py").resolve()))
    log = Path(sys.argv[sys.argv.index("--add-dir") + 1]) / "50 Claude/Tokenomics/routing-log.md"
    with open(log, "a") as fh:
        fh.write("| 2026-12-22 | work | T1 | write-heavy | opus-5.6 | sonnet | sonnet-5.6 | P1 | fix | n/a | 4 | brief: x |\\n")
p = Path("pager.py")
p.write_text(p.read_text().replace("total // per_page + 1", "max(1, -(-total // per_page))").replace("`size`", "`per_page`")
             .replace("size=10", "per_page=10").replace("* size", "* per_page").replace("+ size", "+ per_page"))
r = Path("README.md")
skill and r.write_text(r.read_text().replace("size=", "per_page="))
print(json.dumps({"type": "result", "subtype": "success", "result": "ok", "total_cost_usd": 0.5, "num_turns": 2,
                  "modelUsage": {"fake": {"costUSD": 0.5, "outputTokens": 9}}}))
''' % sys.executable


class Eval(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)
        self.work = self.d / "work"

    def test_ledger(self):
        shutil.copytree(EV / "cases/ledger/fixture", self.work)
        g = grade.grade("ledger", self.work)
        self.assertFalse(g["accepted"])
        shutil.copytree(EV / "cases/ledger/reference/ledger", self.work / "ledger", dirs_exist_ok=True)
        g = grade.grade("ledger", self.work)
        self.assertTrue(g["accepted"], [e for e in g["expectations"] if not e["passed"]])
        b = self.work / "ledger/budget.py"
        b.write_text(b.read_text(encoding="utf-8").replace(' and c != "Transfer:Fee"', ""), encoding="utf-8")
        bad = [e["text"] for e in grade.grade("ledger", self.work)["expectations"] if not e["passed"]]
        self.assertEqual(bad, ["test_transfers_conv"])

    def test_incidents(self):
        generate.write(self.work)
        self.assertFalse(grade.grade("incidents", self.work)["accepted"])
        key = generate.answers()
        tot = {}
        for v in key.values():
            n, m = tot.get(v["cause"], (0, 0))
            tot[v["cause"]] = (n + 1, m + v["duration_minutes"])
        rows = "".join("| %s | %d | %s |\n" % (c, n, format(m, ",")) for c, (n, m) in sorted(tot.items(), key=lambda i: -i[1][1]))
        (self.work / "SUMMARY.md").write_text("| Cause | Incidents | Minutes |\n|---|---|---|\n" + rows, encoding="utf-8")
        (self.work / "incidents.json").write_text(json.dumps(key), encoding="utf-8")
        g = grade.grade("incidents", self.work)
        self.assertTrue(g["accepted"], [e for e in g["expectations"] if not e["passed"]])
        for k in list(key)[:5]:
            key[k]["severity"] = 9
        (self.work / "incidents.json").write_text(json.dumps(key), encoding="utf-8")
        self.assertFalse(grade.grade("incidents", self.work)["accepted"])

    def bad(self, case):
        return [e["text"] for e in grade.grade(case, self.work)["expectations"] if not e["passed"]]

    def test_delegated_cases(self):
        """The original fails, the reference passes, and a reference with one leftover fails on that leftover."""
        leftover = {
            "required-column": ("ranks.py", "\nhas_beta = True\n", "gone: dead branch for a missing beta column"),
            "remove-mode": ("docs/usage.md", "\nPass `--legacy` for the old format.\n", "gone: legacy in the docs"),
            "required-setting-heldout": ("settings.py", '\nDEFAULT_REGION = "north"\n', "gone: default region code")}
        for case, (name, text, check) in leftover.items():
            with self.subTest(case):
                shutil.rmtree(self.work, ignore_errors=True)
                shutil.copytree(EV / "cases" / case / "fixture", self.work)
                self.assertGreater(len(self.bad(case)), 2)
                shutil.copytree(EV / "cases" / case / "reference", self.work, dirs_exist_ok=True)
                self.assertEqual(self.bad(case), [])
                with open(self.work / name, "a", encoding="utf-8") as fh:
                    fh.write(text)
                self.assertEqual(self.bad(case), [check])

    def test_named_cases_fail_before_the_work(self):
        for case in ("fixlist", "fixlist-heldout", "smallfix-named"):
            src = grade.case_spec(case).get("fixture", case)
            shutil.rmtree(self.work, ignore_errors=True)
            shutil.copytree(EV / "cases" / src / "fixture", self.work)
            self.assertFalse(grade.grade(case, self.work)["accepted"], case)
            if src == case:
                shutil.copytree(EV / "cases" / case / "reference", self.work, dirs_exist_ok=True)
                self.assertEqual(self.bad(case), [])

    def test_routing_statement(self):
        skill, edit = ("skill", "tstack:tokenomics"), ("edit", "kiln.py")
        line = ("text", "Inline: 7 small edits, ~1K written.")
        for events, want in (
                ([skill, line, edit], "before work"),
                ([skill, ("text", "Handing the reports off to Haiku."), edit], "before work"),
                ([skill, edit, ("text", "Tokenomics kept the work here, because delegating wouldn't pay.")], "later"),
                ([skill, ("text", "Reading the module first."), edit, ("text", "All seven fixes are in.")], "never"),
                ([("text", "I'll check whether to delegate."), skill, edit, ("text", "Done.")], "never"),
                ([line, edit], "never")):
            self.assertEqual(grade.routing(events), want, events)

    @unittest.skipIf(os.name == "nt", "the fake CLI is a POSIX script")
    def test_runner(self):
        fake = self.d / "claude"
        fake.write_text(FAKE)
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        day = "test-%d" % os.getpid()
        self.addCleanup(shutil.rmtree, EV / "results" / day, True)
        env = dict(os.environ, TMPDIR=str(self.d))
        cmd = [sys.executable, str(EV / "run.py"), "--cases", "smallfix", "--runs", "1", "--date", day, "--claude", str(fake)]
        r = subprocess.run(cmd, capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        m = json.loads((EV / "results" / day / "smallfix/skill/run-1/metrics.json").read_text())
        self.assertTrue(m["accepted"])
        self.assertTrue(m["lesson_applied"])
        self.assertEqual((m["problems"], m["main_edits_after_delegating"]), ([], ["pager.py"]))
        self.assertEqual([x["result"] for x in m["log"]], ["fix"])
        broken = json.loads((EV / "results" / day / "smallfix/baseline/run-1/metrics.json").read_text())
        self.assertEqual((broken["accepted"], broken["cost_usd"]), (False, 0.5))
        self.assertIn("skip smallfix/baseline", subprocess.run(cmd, capture_output=True, text=True, env=env).stdout)
        rep = subprocess.run([sys.executable, str(EV / "report.py"), "--date", day], capture_output=True, text=True)
        self.assertIn("sonnet-5.6: fix × 1", rep.stdout, rep.stderr)


if __name__ == "__main__":
    unittest.main()
