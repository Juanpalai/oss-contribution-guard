#!/usr/bin/env python3
"""Unit tests for find_duplicates.py (no network, dry-run and pure helpers)."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import find_duplicates  # noqa: E402


class CommandBuilderTest(unittest.TestCase):
    def test_exact_command_list_from_args(self):
        commands = find_duplicates.build_commands(
            "octo/demo", keywords="parse error", files="src/config.py"
        )
        expected = [
            [
                "gh", "issue", "list", "--repo", "octo/demo", "--state", "all",
                "--search", "parse error", "--limit", "50",
                "--json", "number,title,state,url",
            ],
            [
                "gh", "pr", "list", "--repo", "octo/demo", "--state", "all",
                "--search", "parse error", "--limit", "50",
                "--json", "number,title,state,url,body",
            ],
            [
                "gh", "issue", "list", "--repo", "octo/demo", "--state", "all",
                "--search", "config.py", "--limit", "50",
                "--json", "number,title,state,url",
            ],
            [
                "gh", "pr", "list", "--repo", "octo/demo", "--state", "all",
                "--search", "config.py", "--limit", "50",
                "--json", "number,title,state,url,body",
            ],
            [
                "git", "ls-remote", "--heads",
                "https://github.com/octo/demo.git",
            ],
        ]
        self.assertEqual(commands, expected)

    def test_issue_adds_body_search_and_view(self):
        commands = find_duplicates.build_commands("octo/demo", issue=42)
        searches = [command[command.index("--search") + 1] for command in commands
                    if "--search" in command]
        self.assertIn("42", searches)
        self.assertIn("42 in:body", searches)
        self.assertIn(
            ["gh", "issue", "view", "42", "--repo", "octo/demo", "--comments"],
            commands,
        )
        self.assertEqual(
            commands[-1],
            ["git", "ls-remote", "--heads", "https://github.com/octo/demo.git"],
        )

    def test_keyword_expansion(self):
        terms = find_duplicates.expand_keywords(
            123,
            " parse error , empty config ",
            "src/config.py, docs/guide.md",
        )
        self.assertEqual(
            terms,
            ["123", "parse error", "empty config", "config.py", "guide.md"],
        )

    def test_keyword_expansion_deduplicates_case_insensitively(self):
        terms = find_duplicates.expand_keywords(
            7, "Config, config", "src\\config.py"
        )
        self.assertEqual(terms, ["7", "Config", "config.py"])

    def test_dry_run_main_prints_commands_without_network(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = find_duplicates.main(
                [
                    "--repo", "octo/demo", "--issue", "7",
                    "--keywords", "config", "--dry-run",
                ]
            )
        output = stdout.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("DRY RUN", output)
        self.assertIn(
            "gh issue view 7 --repo octo/demo --comments",
            output,
        )
        self.assertIn(
            "git ls-remote --heads https://github.com/octo/demo.git",
            output,
        )


class RepoInferenceTest(unittest.TestCase):
    def test_repo_from_remote_variants(self):
        self.assertEqual(
            find_duplicates.repo_from_remote(
                "https://github.com/owner/name.git"
            ),
            "owner/name",
        )
        self.assertEqual(
            find_duplicates.repo_from_remote("git@github.com:owner/name.git"),
            "owner/name",
        )
        self.assertEqual(
            find_duplicates.repo_from_remote(
                "ssh://git@github.com/owner/name"
            ),
            "owner/name",
        )

    def test_repo_from_non_github_remote_fails(self):
        with self.assertRaises(RuntimeError):
            find_duplicates.repo_from_remote(
                "https://gitlab.com/owner/name.git"
            )

    def test_infer_repo_without_origin_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(RuntimeError) as caught:
                find_duplicates.infer_repo(tmp)
        self.assertIn("origin", str(caught.exception))

    def test_validate_repo_rejects_bad_names(self):
        with self.assertRaises(RuntimeError):
            find_duplicates.validate_repo("not-a-repo")
        self.assertEqual(
            find_duplicates.validate_repo("owner/name"), "owner/name"
        )


def empty_results():
    return {
        "issues": [],
        "prs": [],
        "branches": [],
        "claims": [],
        "errors": [],
    }


class VerdictTest(unittest.TestCase):
    def assert_verdict(self, results, expected):
        verdict, reason = find_duplicates.classify_verdict(results)
        self.assertEqual(verdict, expected)
        self.assertTrue(reason)

    def test_safe_when_nothing_found(self):
        self.assert_verdict(empty_results(), "SAFE")

    def test_claim_wins(self):
        results = empty_results()
        results["claims"] = ["/claim"]
        self.assert_verdict(results, "CLAIMED")

    def test_open_pr_is_duplicate_likely(self):
        results = empty_results()
        results["prs"] = [
            {"number": 1, "title": "Fix", "state": "OPEN", "url": ""}
        ]
        self.assert_verdict(results, "DUPLICATE-LIKELY")

    def test_merged_pr_is_duplicate_likely(self):
        results = empty_results()
        results["prs"] = [
            {"number": 2, "title": "Fix", "state": "MERGED", "url": ""}
        ]
        self.assert_verdict(results, "DUPLICATE-LIKELY")

    def test_closed_unmerged_is_unclear(self):
        results = empty_results()
        results["prs"] = [
            {"number": 3, "title": "Try", "state": "CLOSED", "url": ""}
        ]
        self.assert_verdict(results, "UNCLEAR")

    def test_matching_branch_is_duplicate_likely(self):
        results = empty_results()
        results["branches"] = ["fix/parse-error"]
        self.assert_verdict(results, "DUPLICATE-LIKELY")

    def test_open_issue_hit_is_unclear(self):
        results = empty_results()
        results["issues"] = [
            {"number": 8, "title": "Maybe", "state": "OPEN", "url": ""}
        ]
        self.assert_verdict(results, "UNCLEAR")

    def test_query_errors_are_unclear(self):
        results = empty_results()
        results["errors"] = [{"command": ["gh"], "error": "boom"}]
        self.assert_verdict(results, "UNCLEAR")


class ParsingTest(unittest.TestCase):
    def test_parse_branches_filters_by_terms(self):
        output = (
            "aaa\trefs/heads/main\n"
            "bbb\trefs/heads/fix/parse-error\n"
            "ccc\trefs/heads/unrelated\n"
        )
        branches = find_duplicates.parse_branches(
            output, ["parse error", "config.py"]
        )
        self.assertEqual(branches, ["fix/parse-error"])

    def test_parse_claims(self):
        output = (
            "# Crash on empty config\n\n"
            "/claim\n"
            "I'll take this.\n"
            "Unrelated comment.\n"
            "Working on this now.\n"
        )
        claims = find_duplicates.parse_claims(output)
        self.assertEqual(len(claims), 3)


if __name__ == "__main__":
    unittest.main()
