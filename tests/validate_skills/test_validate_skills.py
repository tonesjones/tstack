"""Tests for scripts/validate_skills.py and release_notes.py: which v* tag they compare with. Stdlib only.

Run: python3 -m unittest discover -s tests/validate_skills
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class ReleaseTagTest(unittest.TestCase):
    """A repo with skills `one` and `two`. v1.1.0, which updates `one`, is on HEAD."""

    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.repo, True)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        (self.repo / "scripts").mkdir()
        for name in ("validate_skills.py", "release_notes.py"):
            shutil.copy(ROOT / "scripts" / name, self.repo / "scripts")
        self.git("init", "-q", "-b", "main")
        self.skill("one", "1.0.0")
        self.skill("two", "1.0.0")
        self.changelog("## 1.0.0\n\n- Add one 1.0.0 and two 1.0.0.\n")
        self.release("v1.0.0")
        self.skill("one", "1.1.0")
        self.changelog("## 1.1.0\n\n- one 1.1.0: better.\n")
        self.release("v1.1.0")

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "-c", "commit.gpgsign=false", *args],
                       cwd=self.repo, env=self.env, check=True, capture_output=True)

    def skill(self, name, version, body="Do it."):
        d = self.repo / "skills" / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Does {name}.\n---\n\n"
                                    f"Version: {version} (2026-01-01)\n\n{body}\n", encoding="utf-8")

    def changelog(self, text):
        (self.repo / "CHANGELOG.md").write_text("# Changelog\n\n" + text, encoding="utf-8")

    def release(self, tag):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", tag)
        self.git("tag", tag)

    def run_script(self, name):
        r = subprocess.run([sys.executable, f"scripts/{name}.py"], cwd=self.repo, env=self.env,
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def test_edits_after_a_release_do_not_fail_the_released_skills(self):
        self.skill("two", "1.1.0")
        self.changelog("## 1.2.0\n\n- two 1.1.0: better.\n")
        code, out = self.run_script("validate_skills")
        self.assertEqual(code, 0, out)
        self.assertIn("**Re-upload:** `two`.", self.run_script("release_notes")[1])

    def test_an_edit_after_a_release_needs_a_new_version(self):
        self.skill("one", "1.1.0", body="Do it differently.")
        code, out = self.run_script("validate_skills")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL one: changed since v1.1.0, but Version is still 1.1.0", out)

    def test_a_release_is_compared_with_the_tag_before_it(self):
        self.assertEqual(self.run_script("validate_skills")[0], 0)
        self.assertIn("**Re-upload:** `one`. Every other skill is unchanged since v1.0.0",
                      self.run_script("release_notes")[1])
        self.changelog("## 1.1.0\n\n- Something else.\n")
        self.git("commit", "-q", "-a", "-m", "no mention of one")
        self.git("tag", "-f", "v1.1.0")
        code, out = self.run_script("validate_skills")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL one: changed since last tag", out)

    def test_untracked_files_do_not_change_a_release_run(self):
        (self.repo / "skills" / "two" / "leftover.txt").write_text("x")
        self.assertIn("**Re-upload:** `one`.", self.run_script("release_notes")[1])


if __name__ == "__main__":
    unittest.main()
