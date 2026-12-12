"""Offline tests for scripts/check_versions.py
(docs/decisions/0047-MADR-move-toolchain-to-go-1-27-5.md, state-table row 24).
Standard library only.

Usage: python3 scripts/check_versions_test.py
    Each case copies the tree into a temporary directory, applies one plant
    (its OLD text must occur exactly once), runs the checker on the copy and
    checks the exit status and that the output names the file the plant
    broke. A failed case is a FAIL line naming it, and the run goes on.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.environ.get("SCRIPT") or os.path.join(HERE, "check_versions.py")


def run_checker(root):
    proc = subprocess.run([sys.executable, SCRIPT, root], capture_output=True, text=True, check=False)
    return proc.returncode, proc.stdout + proc.stderr


class CheckVersions(unittest.TestCase):
    def copy_tree(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        dst = os.path.join(tmp.name, "tree")
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns(".git"))
        return dst

    def plant(self, dst, rel, old, new):
        path = os.path.join(dst, rel)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        count = text.count(old)
        if count != 1:
            self.fail(f"FAIL plant refused: {old!r} occurs {count} times in {rel}, want 1")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace(old, new))

    def expect_caught(self, rel, old, new, named):
        dst = self.copy_tree()
        self.plant(dst, rel, old, new)
        code, out = run_checker(dst)
        self.assertNotEqual(code, 0, f"FAIL plant in {rel} not caught: exit {code}\n{out}")
        for name in named:
            self.assertIn(name, out, f"FAIL plant in {rel}: output does not name {name}\n{out}")

    def test_clean_tree_agrees(self):
        code, out = run_checker(self.copy_tree())
        self.assertEqual(code, 0, f"FAIL clean tree: exit {code}\n{out}")

    def test_plant_old_toolchain(self):
        self.expect_caught("go.mod", "toolchain go1.27.5", "toolchain go1.27.4", ["ci.yml", "AGENTS.md"])

    def test_plant_old_floor_in_go_mod(self):
        self.expect_caught("go.mod", "\ngo 1.26.12\n", "\ngo 1.26.11\n", ["ci.yml", "stamp_test.go"])

    def test_plant_stray_floor_test_in_ci(self):
        self.expect_caught(".github/workflows/ci.yml", "= go1.26.12", "= go1.26.11", ["ci.yml"])

    # The two plants below sit outside the go126 job, so check_ci cannot see
    # them: only the token sweep can, and the output must say so.
    def test_plant_stray_go_prefixed_toolchain_token(self):
        self.expect_caught(".github/workflows/ci.yml", "name: CI\n",
                           "name: CI\n# stray: GOTOOLCHAIN=go1.27.4\n",
                           ["ci.yml:2: 1.27.4 is neither"])

    def test_plant_extra_floor_test_line(self):
        self.expect_caught(".github/workflows/ci.yml", "name: CI\n",
                           "name: CI\n# extra: test x = go1.26.11\n",
                           ["ci.yml:2: 1.26.11 is neither"])

    # A token followed by a period was missed by the first lookahead
    # (0047-PLAN deviation, 2026-12-11): a sentence end and an archive name.
    def test_plant_token_at_sentence_end(self):
        self.expect_caught(".github/workflows/ci.yml", "name: CI\n",
                           "name: CI\n# stray: built with go1.27.4.\n",
                           ["ci.yml:2: 1.27.4 is neither"])

    def test_plant_token_in_archive_name(self):
        self.expect_caught(".github/workflows/ci.yml", "name: CI\n",
                           "name: CI\n# stray: go1.27.4.linux-amd64.tar.gz\n",
                           ["ci.yml:2: 1.27.4 is neither"])

    def test_library_version_is_not_a_go_token(self):
        dst = self.copy_tree()
        self.plant(dst, ".github/workflows/ci.yml", "name: CI\n", "name: CI\n# lib v1.26.3 and v1.27.4\n")
        code, out = run_checker(dst)
        self.assertEqual(code, 0, f"FAIL v-prefixed library version flagged: exit {code}\n{out}")

    def test_plant_stray_fixture_pin(self):
        self.expect_caught("selfupdate/e2e_running_test.go", "go 1.26.12", "go 1.26.11", ["e2e_running_test.go"])

    def test_plant_stale_prose(self):
        self.expect_caught("README.md", "built and tested with Go 1.27.5", "built and tested with Go 1.27.4",
                           ["README.md"])

    def test_plant_stale_guide_migration_step(self):
        self.expect_caught("docs/guides/migrating-from-mcplib-selfupdate.md",
                           "Require go-selfupdate-lib `v1.26.4`, with `go 1.26.12`",
                           "Require go-selfupdate-lib `v1.26.3`, with `go 1.26.11`",
                           ["migrating-from-mcplib-selfupdate.md"])

    def test_plant_refused_when_old_missing(self):
        dst = self.copy_tree()
        with self.assertRaises(self.failureException):
            self.plant(dst, "go.mod", "toolchain go9.9.9", "toolchain go1.27.4")


if __name__ == "__main__":
    unittest.main(verbosity=2)
