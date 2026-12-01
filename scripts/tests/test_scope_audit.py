#!/usr/bin/env python3
"""Unit tests for scope_audit.py (temp git repositories and in-memory diffs)."""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import scope_audit  # noqa: E402


def git(repo, *args):
    proc = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True
    )
    if proc.returncode != 0:
        raise AssertionError(
            "git {} failed: {}".format(" ".join(args), proc.stderr.strip())
        )
    return proc


class RepoTestCase(unittest.TestCase):
    def new_repo(self, files):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        repo = Path(tmp.name)
        git(repo, "init", "-q")
        git(repo, "config", "user.email", "test@example.com")
        git(repo, "config", "user.name", "Test User")
        for relative, content in files.items():
            self.write(repo, relative, content)
        self.commit(repo, "initial")
        base = git(repo, "rev-parse", "HEAD").stdout.strip()
        return repo, base

    def write(self, repo, relative, content):
        path = repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def commit(self, repo, message):
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", message)


class ScopeAuditRepoTest(RepoTestCase):
    def test_small_in_scope_change_passes(self):
        repo, base = self.new_repo(
            {
                "src/app.py": "def add(a, b):\n    return a + b\n",
                "README.md": "# Demo\n",
            }
        )
        self.write(
            repo,
            "src/app.py",
            "def add(a, b):\n    # keep it simple\n    return a + b\n",
        )
        self.commit(repo, "clarify add")

        diff_text = scope_audit.get_diff(repo, base)
        self.assertIn("src/app.py", diff_text)
        result = scope_audit.audit_diff(
            diff_text, scope_files=["src/app.py"]
        )
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["totals"]["counted_lines"], 1)
        self.assertEqual(result["warnings"], [])

    def test_workflow_change_is_a_violation(self):
        repo, base = self.new_repo({"README.md": "# Demo\n"})
        self.write(repo, ".github/workflows/ci.yml", "name: CI\non: [push]\n")
        self.commit(repo, "add CI")

        result = scope_audit.audit_diff(scope_audit.get_diff(repo, base))
        self.assertFalse(result["ok"])
        self.assertIn(
            ".github/workflows/ci.yml",
            [entry["path"] for entry in result["files"]],
        )
        self.assertIn(
            "forbidden-path",
            [violation["code"] for violation in result["violations"]],
        )

    def test_lockfile_is_forbidden_but_lines_are_excluded(self):
        repo, base = self.new_repo({"README.md": "# Demo\n"})
        self.write(repo, "package-lock.json", '{\n  "lockfileVersion": 3\n}\n')
        self.commit(repo, "add lockfile")

        result = scope_audit.audit_diff(scope_audit.get_diff(repo, base))
        self.assertFalse(result["ok"])
        self.assertEqual(result["totals"]["counted_lines"], 0)
        entry = result["files"][0]
        self.assertEqual(entry["excluded"], "lockfile")
        self.assertIn("lockfile", entry["forbidden"])

    def test_over_budget_lines_is_a_violation(self):
        repo, base = self.new_repo({"src/app.py": "x = 0\n"})
        body = "".join("value_{} = {}\n".format(i, i) for i in range(20))
        self.write(repo, "src/app.py", body)
        self.commit(repo, "grow file")

        result = scope_audit.audit_diff(
            scope_audit.get_diff(repo, base), max_lines=5
        )
        self.assertFalse(result["ok"])
        self.assertIn(
            "too-many-lines",
            [violation["code"] for violation in result["violations"]],
        )

    def test_moved_lines_are_excluded_from_count(self):
        initial = (
            "alpha\nbravo\ncharlie\ndelta\necho\n"
            "foxtrot\ngolf\nhotel\nindia\njuliet\n"
        )
        reordered = (
            "golf\nhotel\nindia\njuliet\n"
            "alpha\nbravo\ncharlie\ndelta\necho\nfoxtrot\n"
        )
        repo, base = self.new_repo({"src/app.py": initial})
        self.write(repo, "src/app.py", reordered)
        self.commit(repo, "move block")

        result = scope_audit.audit_diff(scope_audit.get_diff(repo, base))
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["totals"]["counted_lines"], 0)
        self.assertGreater(result["files"][0]["moved"], 0)

    def test_diff_file_mode_via_main(self):
        repo, base = self.new_repo({"src/app.py": "x = 0\n"})
        self.write(repo, "src/app.py", "x = 1\n")
        self.commit(repo, "change value")

        diff_path = repo / "change.patch"
        diff_path.write_text(
            scope_audit.get_diff(repo, base), encoding="utf-8"
        )
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = scope_audit.main(
                [
                    "--repo", str(repo), "--base", base,
                    "--diff-file", str(diff_path),
                ]
            )
        self.assertEqual(code, 0)
        self.assertIn("Result: PASS", stdout.getvalue())

    def test_diff_file_violation_returns_one(self):
        diff_text = (
            "diff --git a/.github/workflows/ci.yml b/.github/workflows/ci.yml\n"
            "--- a/.github/workflows/ci.yml\n"
            "+++ b/.github/workflows/ci.yml\n"
            "@@ -1 +1,2 @@\n"
            " name: CI\n"
            "+# changed\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "saved.diff"
            path.write_text(diff_text, encoding="utf-8")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = scope_audit.main(["--diff-file", str(path), "--json"])
            payload = json.loads(stdout.getvalue())
        self.assertEqual(code, 1)
        self.assertFalse(payload["ok"])


class ScopeAuditParseTest(unittest.TestCase):
    def test_parse_new_and_deleted_files(self):
        diff_text = (
            "diff --git a/new.py b/new.py\n"
            "new file mode 100644\n"
            "--- /dev/null\n"
            "+++ b/new.py\n"
            "@@ -0,0 +1,2 @@\n"
            "+one\n"
            "+two\n"
            "diff --git a/old.py b/old.py\n"
            "deleted file mode 100644\n"
            "--- a/old.py\n"
            "+++ /dev/null\n"
            "@@ -1 +0,0 @@\n"
            "-gone\n"
        )
        files = scope_audit.parse_diff(diff_text)
        self.assertEqual([entry["path"] for entry in files], ["new.py", "old.py"])
        self.assertEqual(scope_audit.count_file_lines(files[0])["counted"], 2)
        self.assertEqual(scope_audit.count_file_lines(files[1])["counted"], 1)

    def test_docs_and_tests_are_excluded(self):
        diff_text = (
            "diff --git a/README.md b/README.md\n"
            "--- a/README.md\n"
            "+++ b/README.md\n"
            "@@ -1 +1,3 @@\n"
            " # Title\n"
            "+new docs\n"
            "+more docs\n"
            "diff --git a/tests/test_thing.py b/tests/test_thing.py\n"
            "--- a/tests/test_thing.py\n"
            "+++ b/tests/test_thing.py\n"
            "@@ -1 +1,3 @@\n"
            "-old\n"
            "+new\n"
            "+assert True\n"
        )
        result = scope_audit.audit_diff(diff_text)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["totals"]["counted_lines"], 0)
        self.assertEqual(
            [entry["excluded"] for entry in result["files"]],
            ["documentation", "test"],
        )

    def test_moved_lines_excluded_in_memory(self):
        diff_text = (
            "diff --git a/src/x.py b/src/x.py\n"
            "--- a/src/x.py\n"
            "+++ b/src/x.py\n"
            "@@ -1,3 +1,3 @@\n"
            "-a\n"
            "-b\n"
            "-c\n"
            "+d\n"
            "+a\n"
            "+b\n"
        )
        result = scope_audit.audit_diff(diff_text)
        self.assertEqual(result["files"][0]["moved"], 2)
        self.assertEqual(result["totals"]["counted_lines"], 2)

    def test_mass_whitespace_formatting_is_a_violation(self):
        removed = "".join("-value = {}\n".format(i) for i in range(10))
        added = "".join("+  value = {}\n".format(i) for i in range(10))
        diff_text = (
            "diff --git a/src/x.py b/src/x.py\n"
            "--- a/src/x.py\n"
            "+++ b/src/x.py\n"
            "@@ -1,10 +1,10 @@\n"
            + removed
            + added
        )
        result = scope_audit.audit_diff(diff_text)
        self.assertFalse(result["ok"])
        self.assertIn(
            "mass-formatting",
            [violation["code"] for violation in result["violations"]],
        )

    def test_outside_scope_is_only_a_warning(self):
        diff_text = (
            "diff --git a/src/a.py b/src/a.py\n"
            "--- a/src/a.py\n"
            "+++ b/src/a.py\n"
            "@@ -1 +1,2 @@\n"
            " a = 1\n"
            "+b = 2\n"
            "diff --git a/src/b.py b/src/b.py\n"
            "--- a/src/b.py\n"
            "+++ b/src/b.py\n"
            "@@ -1 +1,2 @@\n"
            " x = 1\n"
            "+y = 2\n"
        )
        result = scope_audit.audit_diff(diff_text, scope_files=["src/a.py"])
        self.assertTrue(result["ok"], result)
        self.assertEqual(
            [warning["code"] for warning in result["warnings"]],
            ["outside-scope"],
        )
        self.assertEqual(result["warnings"][0]["path"], "src/b.py")

    def test_too_many_files_is_a_violation(self):
        chunks = []
        for index in range(6):
            path = "src/file{}.py".format(index)
            chunks.append(
                "diff --git a/{0} b/{0}\n"
                "--- a/{0}\n"
                "+++ b/{0}\n"
                "@@ -1 +1,2 @@\n"
                " x = 0\n"
                "+y = 1\n".format(path)
            )
        result = scope_audit.audit_diff("".join(chunks), max_files=5)
        self.assertFalse(result["ok"])
        self.assertIn(
            "too-many-files",
            [violation["code"] for violation in result["violations"]],
        )

    def test_classify_path(self):
        workflow = scope_audit.classify_path(".github/workflows/ci.yml")
        self.assertEqual(workflow["forbidden"], ["CI workflow"])

        lockfile = scope_audit.classify_path("package-lock.json")
        self.assertEqual(lockfile["forbidden"], ["lockfile"])
        self.assertEqual(lockfile["excluded"], "lockfile")

        manifest = scope_audit.classify_path("pyproject.toml")
        self.assertIn("dependency manifest", manifest["forbidden"])

        licence = scope_audit.classify_path("LICENSE")
        self.assertIn("licence file", licence["forbidden"])

        self.assertEqual(
            scope_audit.classify_path("tests/test_x.py")["excluded"], "test"
        )
        self.assertEqual(
            scope_audit.classify_path("docs/guide.md")["excluded"],
            "documentation",
        )


if __name__ == "__main__":
    unittest.main()
