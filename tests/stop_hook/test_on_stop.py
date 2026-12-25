#!/usr/bin/env python3
"""Tests for .claude/hooks/on_stop.py against throwaway git repos.
Run: python3 -m unittest discover -s tests/stop_hook
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[2] / ".claude" / "hooks" / "on_stop.py"
# Stands in for the real validator: fails while skills/broken exists.
VALIDATOR = "import pathlib, sys\nbad = pathlib.Path('skills/broken').exists()\nprint('FAIL broken' if bad else 'OK')\nsys.exit(bad)\n"


class OnStop(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "repo"
        self.write("scripts/validate_skills.py", VALIDATOR)
        self.write("skills/ok", "x")
        self.git("init", "-q")
        self.commit()
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def write(self, name, text, root=None):
        p = (root or self.repo) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "-c", "commit.gpgsign=false", *args],
                       cwd=self.repo, check=True, capture_output=True)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")

    def stop(self, cwd=None, **payload):
        payload["cwd"] = str(cwd or self.repo)
        return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload),
                              capture_output=True, text=True,
                              env={**os.environ, "CLAUDE_PROJECT_DIR": str(self.repo)})

    def test_passing_change_can_stop(self):
        self.write("skills/new", "x")
        self.assertEqual(self.stop().returncode, 0)

    def test_untracked_failure_blocks_with_reason_and_stdout(self):
        self.write("skills/broken", "x")
        r = self.stop()
        self.assertEqual(r.returncode, 2)
        self.assertIn("FAIL broken", r.stderr)
        self.assertTrue(r.stdout.strip())

    def test_committed_failure_blocks(self):
        self.write("skills/broken", "x")
        self.commit()
        self.assertEqual(self.stop().returncode, 2)

    def test_failure_already_on_main_does_not_block(self):
        self.write("skills/broken", "x")
        self.commit()
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.assertEqual(self.stop().returncode, 0)

    def test_unrelated_change_skips_checks(self):
        self.write("skills/broken", "x")
        self.commit()
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.write("README.md", "x")
        self.assertEqual(self.stop().returncode, 0)

    def test_bridge_change_runs_that_bridge_s_tests(self):
        self.write("tests/agy_bridge/test_x.py",
                   "import unittest\nclass T(unittest.TestCase):\n    def test_x(self):\n        self.fail('agy broke')\n")
        self.assertIn("agy broke", self.stop().stderr)

    def test_gives_up_after_three_tries_then_starts_over(self):
        self.write("skills/broken", "x")
        self.assertEqual(self.stop(stop_hook_active=False).returncode, 2)
        for _ in range(2):
            self.assertEqual(self.stop(stop_hook_active=True).returncode, 2)
        r = self.stop(stop_hook_active=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("systemMessage", json.loads(r.stdout))
        self.assertEqual(self.stop(stop_hook_active=False).returncode, 2)

    def test_new_turn_resets_the_count(self):
        self.write("skills/broken", "x")
        for _ in range(5):
            self.assertEqual(self.stop(stop_hook_active=False).returncode, 2)

    def test_running_subagent_skips_checks(self):
        self.write("skills/broken", "x")
        tasks = [{"id": "1", "status": "running", "agent_type": "worker"}]
        self.assertEqual(self.stop(background_tasks=tasks).returncode, 0)

    def test_checks_the_worktree_claude_is_in(self):
        tree = self.repo.parent / "tree"
        self.git("worktree", "add", "-q", str(tree), "-b", "side")
        self.write("skills/broken", "x", root=tree)
        self.assertEqual(self.stop(cwd=tree).returncode, 2)
        self.assertEqual(self.stop().returncode, 0)

    def test_cwd_outside_the_repo_falls_back_to_the_project(self):
        self.write("skills/broken", "x")
        self.assertEqual(self.stop(cwd=self.repo.parent).returncode, 2)


if __name__ == "__main__":
    unittest.main()
