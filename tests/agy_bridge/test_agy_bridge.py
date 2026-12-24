"""Tests for skills/antigravity-delegate/scripts/agy_bridge.py against a fake agy. Stdlib only.

Run: python3 -m unittest discover -s tests/agy_bridge
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRIDGE = ROOT / "skills" / "antigravity-delegate" / "scripts" / "agy_bridge.py"
FAKE = Path(__file__).resolve().parent / "fake_agy.py"


class BridgeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        launcher = self.tmp / ("agy.cmd" if os.name == "nt" else "agy")
        if os.name == "nt":
            launcher.write_text(f'@"{sys.executable}" "{FAKE}" %*\n')
        else:
            launcher.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE}" "$@"\n')
            launcher.chmod(0o755)
        self.calls = self.tmp / "calls.jsonl"
        clean = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FAKE_AGY_"))}
        self.env = dict(clean, AGY_BIN=str(launcher), AGY_BRIDGE_HOME=str(self.tmp / "home"),
                        FAKE_AGY_CALLS=str(self.calls), PYTHONUTF8="1")
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.write("app.py", "one\ntwo\n")
        self.commit("init")

    def git(self, *args):
        r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                            "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args],
                           cwd=self.repo, check=True, capture_output=True, text=True)
        return r.stdout.strip()

    def write(self, name, text):
        p = self.repo / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")

    def commit(self, message):
        self.git("add", "-A", "-f")
        self.git("commit", "-q", "-m", message)

    def bridge(self, command, *args, **env):
        where = [] if command == "status" else ["--cd", str(self.repo)]
        r = subprocess.run([sys.executable, str(BRIDGE), command, *where, *args], capture_output=True,
                           encoding="utf-8", env=dict(self.env, **env), cwd=self.tmp, stdin=subprocess.DEVNULL)
        parts = r.stdout.split("--- agy receipt: ", 1)
        return r, json.loads(parts[1]) if len(parts) > 1 else None

    def call(self):
        """The one model call the bridge made."""
        lines = self.calls.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1)
        return json.loads(lines[0])

    def assertNothingSent(self):
        self.assertFalse(self.calls.exists())

    # status

    def test_status_shows_quota_but_not_the_account(self):
        r, _ = self.bridge("status")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("80% left", r.stdout)
        self.assertNotIn("@", r.stdout)
        self.assertNothingSent()

    def test_status_when_signed_out(self):
        r, _ = self.bridge("status", FAKE_AGY_MODE="signed-out")
        self.assertEqual(r.returncode, 1)
        self.assertIn("not signed in", r.stdout)

    # answers

    def test_run_prints_answer_and_receipt(self):
        r, receipt = self.bridge("run", "--prompt", "what is this?", "--model", "m1", "--effort", "low",
                                 PYTHONUTF8="0", PYTHONIOENCODING="cp1252")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("app.py:2 high: wrong ✓", r.stdout)
        self.assertEqual(receipt["tools_used"], ["read_file"])
        self.assertEqual(receipt["quota_before"][0]["remaining"], 0.8)
        argv = self.call()["argv"]
        self.assertEqual(argv[argv.index("--mode") + 1], "plan")
        self.assertEqual(argv[argv.index("--model") + 1], "m1")
        self.assertIn("what is this?", self.call()["prompt"])

    def test_long_answer_is_clipped_and_saved(self):
        text = "\n".join(f"finding {i}" for i in range(100))
        r, receipt = self.bridge("run", "--prompt", "x", "--max-output", "200", FAKE_AGY_TEXT=text)
        self.assertIn("more characters not printed", r.stdout)
        self.assertNotIn("finding 99", r.stdout)
        self.assertIn("finding 99", Path(receipt["final"]).read_text(encoding="utf-8"))

    def test_unusable_answers_are_never_a_success(self):
        for mode, code in (("denied", 4), ("denied-partial", 4), ("empty", 4), ("quota-mid-run", 3), ("error", 1)):
            with self.subTest(mode):
                r, receipt = self.bridge("run", "--prompt", "x", FAKE_AGY_MODE=mode)
                self.assertEqual(r.returncode, code)
                self.assertEqual(receipt["exit"], code)
                self.assertIn("NOT A COMPLETE ANSWER", r.stderr)

    def test_no_quota_sends_nothing(self):
        r, receipt = self.bridge("run", "--prompt", "x", FAKE_AGY_MODE="no-quota")
        self.assertEqual(r.returncode, 3)
        self.assertIn("resets 2026-12-27T01:49:38Z", r.stderr)
        self.assertIsNone(receipt)
        self.assertNothingSent()

    def test_signed_out_sends_nothing(self):
        r, _ = self.bridge("run", "--prompt", "x", FAKE_AGY_MODE="signed-out")
        self.assertNotEqual(r.returncode, 0)
        self.assertNothingSent()

    def test_unknown_usage_format_does_not_block(self):
        r, receipt = self.bridge("run", "--prompt", "x", FAKE_AGY_MODE="usage-unknown")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(receipt["quota_before"], [])

    def test_a_hang_is_killed(self):
        # The bridge waits 15 seconds past --timeout, so -13 makes it stop agy after 2.
        started = time.monotonic()
        r, receipt = self.bridge("run", "--prompt", "x", "--timeout", "-13", FAKE_AGY_MODE="hang")
        self.assertEqual(r.returncode, 124)
        self.assertEqual(receipt["problem"], "timed out")
        self.assertLess(time.monotonic() - started, 30)

    # isolation

    def test_edits_stay_in_the_copy_and_are_reported(self):
        _, receipt = self.bridge("run", "--prompt", "x", FAKE_AGY_MODE="edits")
        self.assertEqual(receipt["copy_files_changed"], ["app.py"])
        self.assertEqual((self.repo / "app.py").read_text(), "one\ntwo\n")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertFalse(Path(self.call()["cwd"]).exists())

    def test_copy_leaves_out_secrets_ignored_files_and_agent_config(self):
        self.write(".gitignore", "ignored.txt\n")
        self.write("ignored.txt", "x")
        for name in (".env", "deploy/prod.pem", ".gemini/settings.json", "sub/.agents/hooks.json"):
            self.write(name, "SECRET")
        self.write(".env.example", "KEY=")
        self.write("new.py", "new\n")
        _, receipt = self.bridge("run", "--prompt", "x")
        self.assertEqual(sorted(self.call()["files"]), [".env.example", ".gitignore", "app.py", "new.py"])
        self.assertEqual(receipt["left_out"], [".env", ".gemini/settings.json", "deploy/prod.pem",
                                               "sub/.agents/hooks.json"])

    # review

    def test_uncommitted_covers_staged_unstaged_and_untracked(self):
        self.write("staged.py", "staged line\n")
        self.git("add", "staged.py")
        self.write("app.py", "one\nTWO\n")
        self.write("brand new.py", "untracked line\n")
        before = self.git("status", "--porcelain")
        r, _ = self.bridge("review", "--uncommitted", "--focus", "auth")
        self.assertEqual(r.returncode, 0, r.stderr)
        prompt = self.call()["prompt"]
        for text in ("+staged line", "-two", "+TWO", "+untracked line", "Focus: auth"):
            self.assertIn(text, prompt)
        self.assertEqual(self.git("status", "--porcelain"), before)

    def test_diff_withholds_secrets(self):
        self.write(".env", "TOKEN=hunter2\n")
        self.write("app.py", "changed\n")
        self.commit("oops")
        _, receipt = self.bridge("review", "--commit", "HEAD")
        call = self.call()
        self.assertNotIn("hunter2", json.dumps(call))
        self.assertIn("+changed", call["prompt"])
        self.assertEqual(receipt["left_out"], [".env"])

    def test_diff_of_only_secrets_sends_nothing(self):
        self.write(".env", "TOKEN=hunter2\n")
        r, _ = self.bridge("review", "--uncommitted")
        self.assertIn("withheld: .env", r.stderr)
        self.assertNothingSent()

    def test_base_reviews_the_branch_and_its_committed_files(self):
        self.git("switch", "-q", "-c", "feature")
        self.write("feature.py", "feature\n")
        self.commit("feature")
        self.git("switch", "-q", "main")
        self.write("main-only.py", "main\n")
        self.commit("main moved")
        self.git("switch", "-q", "feature")
        self.write("app.py", "uncommitted\n")
        self.bridge("review", "--base", "main")
        call = self.call()
        self.assertIn("+feature", call["prompt"])
        self.assertNotIn("main-only", call["prompt"])
        self.assertEqual(call["files"]["app.py"].replace("\r\n", "\n"), "one\ntwo\n")

    def test_first_commit_can_be_reviewed(self):
        self.bridge("review", "--commit", "HEAD")
        self.assertIn("+two", self.call()["prompt"])

    def test_path_limits_the_diff(self):
        self.write("a/x.py", "in a\n")
        self.write("b/y.py", "in b\n")
        self.bridge("review", "--uncommitted", "--path", "a")
        self.assertIn("+in a", self.call()["prompt"])
        self.assertNotIn("+in b", self.call()["prompt"])

    def test_large_and_empty_diffs_send_nothing(self):
        r, _ = self.bridge("review", "--uncommitted")
        self.assertIn("nothing to review", r.stderr)
        self.write("app.py", "x\n" * 500)
        r, _ = self.bridge("review", "--uncommitted", "--max-diff", "100")
        self.assertIn("Narrow it with --path", r.stderr)
        self.assertNothingSent()

    def test_a_ref_that_looks_like_an_option_is_rejected(self):
        r, _ = self.bridge("review", "--commit=--output=pwned")
        self.assertNotEqual(r.returncode, 0)
        self.assertNothingSent()
        self.assertFalse((self.repo / "pwned").exists())


if __name__ == "__main__":
    unittest.main()
