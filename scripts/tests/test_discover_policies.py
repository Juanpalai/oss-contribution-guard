#!/usr/bin/env python3
"""Unit tests for discover_policies.py (no network, temp directories only)."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import discover_policies  # noqa: E402


def write_file(root, relative, content):
    path = Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


class DiscoverPoliciesTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

        write_file(
            self.root,
            "README.md",
            "# Demo project\n\n"
            "We welcome AI-assisted contributions, but please disclose them.\n\n"
            "See CONTRIBUTING.md for details.\n",
        )
        write_file(
            self.root,
            "CONTRIBUTING.md",
            "## How to contribute\n\nOpen an issue before starting work.\n",
        )
        write_file(
            self.root,
            ".github/PULL_REQUEST_TEMPLATE.md",
            "<!-- PR template -->\n\n## Checklist\n\n- [ ] I ran the tests\n",
        )
        write_file(
            self.root,
            ".github/workflows/ci.yml",
            "name: CI\non: [push]\n",
        )
        write_file(
            self.root,
            "src/unrelated.py",
            "# This bot and agent line must not be scanned.\n",
        )

    def test_find_policy_files_includes_expected_paths(self):
        found = discover_policies.find_policy_files(self.root)
        relative = [path.relative_to(self.root).as_posix() for path in found]

        self.assertIn("README.md", relative)
        self.assertIn("CONTRIBUTING.md", relative)
        self.assertIn(".github/PULL_REQUEST_TEMPLATE.md", relative)
        self.assertIn(".github/workflows/ci.yml", relative)
        self.assertNotIn("src/unrelated.py", relative)
        self.assertEqual(relative, sorted(relative))

    def test_summary_is_first_meaningful_paragraph(self):
        readme = self.root / "README.md"
        summary = discover_policies.summarise_file(readme)
        self.assertIn("We welcome AI-assisted contributions", summary)
        self.assertNotIn("Demo project", summary)
        self.assertLessEqual(len(summary), 160)

    def test_ai_signals_are_reported_with_path_and_line(self):
        report = discover_policies.build_report(self.root)
        signals = report["signals"]
        readme_signals = [
            signal for signal in signals if signal["path"] == "README.md"
        ]
        self.assertTrue(readme_signals)
        self.assertIn("AI-assisted", readme_signals[0]["text"])
        self.assertEqual(readme_signals[0]["line"], 3)

        paths = {signal["path"] for signal in signals}
        self.assertNotIn("src/unrelated.py", paths)

    def test_empty_directory_exits_zero(self):
        empty = self.root / "empty"
        empty.mkdir()
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = discover_policies.main(["--root", str(empty)])
        self.assertEqual(code, 0)
        self.assertIn("no policy files found", stdout.getvalue())

    def test_json_output_is_valid(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = discover_policies.main(
                ["--root", str(self.root), "--json"]
            )
        self.assertEqual(code, 0)
        report = json.loads(stdout.getvalue())
        self.assertEqual(report["root"], str(self.root.resolve()))
        self.assertTrue(report["files"])
        self.assertTrue(report["signals"])
        self.assertIn("README.md", [entry["path"] for entry in report["files"]])

    def test_missing_root_returns_error(self):
        missing = self.root / "does-not-exist"
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = discover_policies.main(["--root", str(missing)])
        self.assertEqual(code, 1)
        self.assertIn("not a directory", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
