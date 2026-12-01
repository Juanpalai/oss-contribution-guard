#!/usr/bin/env python3
"""Audit a git diff against a small, reviewable scope budget.

Read-only: it reads a saved diff or runs ``git diff BASE...HEAD``. It never
stages, commits, pushes or changes the working tree. Documentation, tests,
lockfiles and moved lines are excluded from the line budget; CI, dependency,
lockfile and licence changes are reported as forbidden.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

DOC_SUFFIXES = {".md", ".rst", ".txt"}
TEST_SEGMENTS = {"test", "tests", "spec", "specs", "__tests__"}
LOCKFILE_NAMES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock",
    "pipfile.lock", "go.sum", "cargo.lock", "gemfile.lock",
}
MANIFEST_NAMES = {"package.json", "cargo.toml", "pyproject.toml", "go.mod", "gemfile"}
CI_NAMES = {
    ".gitlab-ci.yml", ".travis.yml", "azure-pipelines.yml", "jenkinsfile",
    ".appveyor.yml", ".drone.yml", ".cirrus.yml",
}
CI_DIRS = {".circleci", ".buildkite"}
MASS_FORMATTING_RATIO = 0.8
MASS_FORMATTING_MIN_LINES = 8


def normalize_path(path):
    """Normalise a repository-relative path for comparisons."""
    path = str(path).replace("\\", "/").strip()
    while path.startswith("./"):
        path = path[2:]
    return path.lstrip("/")


def _clean_header(value):
    value = value.strip()
    if value == "/dev/null":
        return value
    if len(value) >= 2 and value.startswith('"') and value.endswith('"'):
        value = value[1:-1].replace('\\"', '"').replace("\\\\", "\\").replace("\\t", "\t")
    if value.startswith(("a/", "b/")):
        value = value[2:]
    return value


def parse_diff(diff_text):
    """Parse a unified diff into files with their hunks."""
    files, current, in_hunk = [], None, False
    for raw in diff_text.splitlines():
        if raw.startswith("diff --git "):
            if current is not None:
                files.append(current)
            current = {"path": None, "old_path": None, "hunks": [], "binary": False}
            match = re.match(r"diff --git a/(.+) b/(.+)$", raw)
            if match:
                current["path"] = match.group(2)
            in_hunk = False
            continue
        if current is None:
            continue
        if not in_hunk and raw.startswith("--- "):
            current["old_path"] = _clean_header(raw[4:])
        elif not in_hunk and raw.startswith("+++ "):
            new_path = _clean_header(raw[4:])
            if new_path != "/dev/null":
                current["path"] = new_path
            elif current["old_path"] not in (None, "/dev/null"):
                current["path"] = current["old_path"]
        elif raw.startswith("@@"):
            in_hunk = True
            current["hunks"].append({"removed": [], "added": []})
        elif raw.startswith(("Binary files ", "GIT binary patch")):
            current["binary"] = True
        elif in_hunk:
            hunk = current["hunks"][-1]
            if raw.startswith("+"):
                hunk["added"].append(raw[1:])
            elif raw.startswith("-"):
                hunk["removed"].append(raw[1:])
    if current is not None:
        files.append(current)
    return files


def count_file_lines(file_diff):
    """Return line counters for one parsed file, excluding moved lines."""
    added = [line for hunk in file_diff["hunks"] for line in hunk["added"]]
    removed = [line for hunk in file_diff["hunks"] for line in hunk["removed"]]
    moved = sum((Counter(added) & Counter(removed)).values())
    return {
        "added": len(added), "removed": len(removed), "moved": moved,
        "counted": len(added) + len(removed) - (2 * moved),
    }


def whitespace_ratio(file_diff):
    """Fraction of paired changed lines that differ only in whitespace."""
    total = ws_only = 0
    for hunk in file_diff["hunks"]:
        removed, added = hunk["removed"], hunk["added"]
        total += max(len(removed), len(added))
        for old, new in zip(removed, added):
            if old != new and old.strip() and new.strip():
                if " ".join(old.split()) == " ".join(new.split()):
                    ws_only += 1
    return ws_only / float(total) if total else 0.0


def _is_lockfile(name):
    return name in LOCKFILE_NAMES or fnmatch.fnmatch(name, "requirements*.txt")


def _is_test(parts):
    return any(part in TEST_SEGMENTS for part in parts)


def classify_path(path):
    """Return forbidden reasons and the line-count exclusion for a path."""
    path = normalize_path(path)
    lowered = path.lower()
    parts = [part for part in lowered.split("/") if part]
    name = parts[-1] if parts else ""
    forbidden = []
    if lowered.startswith(".github/workflows/"):
        forbidden.append("CI workflow")
    elif any(part in CI_DIRS for part in parts[:-1]) or name in CI_NAMES:
        forbidden.append("CI configuration")
    if _is_lockfile(name):
        forbidden.append("lockfile")
    if name in MANIFEST_NAMES:
        forbidden.append("dependency manifest")
    if name.startswith(("license", "licence", "copying")):
        forbidden.append("licence file")

    excluded = None
    if _is_lockfile(name):
        excluded = "lockfile"
    elif _is_test(parts[:-1]) or name.startswith("test_"):
        excluded = "test"
    elif Path(name).suffix.lower() in DOC_SUFFIXES:
        excluded = "documentation"
    return {"forbidden": forbidden, "excluded": excluded}


def _violation(code, message, path=None):
    item = {"code": code, "message": message}
    if path is not None:
        item["path"] = path
    return item


def audit_diff(diff_text, max_lines=300, max_files=5, scope_files=None):
    """Audit a unified diff and return a structured result."""
    scope = {normalize_path(item) for item in (scope_files or [])}
    parsed = parse_diff(diff_text)
    entries, violations, warnings = [], [], []
    total_counted = 0

    for file_diff in parsed:
        path = normalize_path(file_diff["path"] or "unknown")
        classification = classify_path(path)
        counts = count_file_lines(file_diff)
        ws_ratio = whitespace_ratio(file_diff)
        excluded = classification["excluded"]
        counted = 0 if excluded else counts["counted"]
        total_counted += counted
        mass_formatting = (
            ws_ratio > MASS_FORMATTING_RATIO
            and counts["added"] + counts["removed"] >= MASS_FORMATTING_MIN_LINES
        )
        entries.append({
            "path": path, "added": counts["added"], "removed": counts["removed"],
            "moved": counts["moved"], "counted": counted, "excluded": excluded,
            "forbidden": classification["forbidden"], "mass_formatting": mass_formatting,
            "whitespace_ratio": round(ws_ratio, 3),
            "in_scope": None if not scope else path in scope,
            "binary": file_diff["binary"],
        })
        if classification["forbidden"]:
            violations.append(_violation(
                "forbidden-path",
                "{}: forbidden path ({})".format(path, ", ".join(classification["forbidden"])),
                path))
        if mass_formatting:
            violations.append(_violation(
                "mass-formatting",
                "{}: {:.0%} of changed lines differ only in whitespace".format(path, ws_ratio),
                path))
        if scope and path not in scope:
            warnings.append(_violation(
                "outside-scope", "{}: changed but not listed in --scope-files".format(path),
                path))

    if len(parsed) > max_files:
        violations.append(_violation(
            "too-many-files", "{} changed files exceed the budget of {}".format(
                len(parsed), max_files)))
    if total_counted > max_lines:
        violations.append(_violation(
            "too-many-lines", "{} counted lines exceed the budget of {}".format(
                total_counted, max_lines)))

    return {
        "files": entries, "violations": violations, "warnings": warnings,
        "budget": {"max_lines": max_lines, "max_files": max_files},
        "totals": {"files": len(parsed), "counted_lines": total_counted},
        "ok": not violations,
    }


def detect_base(repo):
    """Detect the default branch, falling back to ``main``."""
    proc = subprocess.run(
        ["git", "-C", str(repo), "symbolic-ref", "--short", "refs/remotes/origin/HEAD"],
        capture_output=True, text=True)
    if proc.returncode == 0 and proc.stdout.strip():
        name = proc.stdout.strip()
        return name.split("/", 1)[1] if name.startswith("origin/") else name
    try:
        remote = subprocess.run(
            ["git", "-C", str(repo), "remote", "show", "origin"],
            capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired):
        remote = None
    if remote is not None and remote.returncode == 0:
        match = re.search(r"HEAD branch:\s*(\S+)", remote.stdout)
        if match:
            return match.group(1)
    return "main"


def get_diff(repo, base):
    """Run the read-only diff command and return its text."""
    proc = subprocess.run(
        ["git", "-C", str(repo), "diff", "{}...HEAD".format(base), "--", "."],
        capture_output=True, text=True)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError("git diff failed for base {!r}: {}".format(
            base, detail or "unknown error"))
    return proc.stdout


def print_report(result, base):
    budget, totals = result["budget"], result["totals"]
    print("Scope audit against {}".format(base))
    print("Budget: {} files, {} counted lines".format(
        budget["max_files"], budget["max_lines"]))
    print("Changed: {} files, {} counted lines".format(
        totals["files"], totals["counted_lines"]))
    for entry in result["files"]:
        notes = []
        if entry["excluded"]:
            notes.append("excluded: " + entry["excluded"])
        if entry["moved"]:
            notes.append("moved lines: {}".format(entry["moved"]))
        if entry["forbidden"]:
            notes.append("FORBIDDEN")
        if entry["mass_formatting"]:
            notes.append("MASS FORMATTING")
        suffix = " ({})".format(", ".join(notes)) if notes else ""
        print("  {}: +{} / -{}, {} counted{}".format(
            entry["path"], entry["added"], entry["removed"], entry["counted"], suffix))
    for title, items in (("Violations", result["violations"]),
                         ("Warnings", result["warnings"])):
        if items:
            print("")
            print(title + ":")
            for item in items:
                print("  - " + item["message"])
    print("")
    print("Result: {}".format("PASS" if result["ok"] else "FAIL"))


def build_parser():
    parser = argparse.ArgumentParser(
        description=(
            "Read-only scope audit of git diff BASE...HEAD. Docs, tests, lockfiles "
            "and moved lines are excluded from the line budget. Exit 1 on a "
            "violation, 0 when clean or warnings only."
        )
    )
    parser.add_argument("--repo", default=".", help="repository path (default: .)")
    parser.add_argument("--base", help="base ref (default: detected branch, else main)")
    parser.add_argument("--max-lines", type=int, default=300,
                        help="counted line budget (default: 300)")
    parser.add_argument("--max-files", type=int, default=5,
                        help="changed file budget (default: 5)")
    parser.add_argument("--scope-files", default="",
                        help="comma-separated files declared in scope")
    parser.add_argument("--diff-file", help="audit a saved unified diff")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.max_lines < 0 or args.max_files < 0:
        parser.error("--max-lines and --max-files must be non-negative")
    scope = [item.strip() for item in args.scope_files.split(",") if item.strip()]

    try:
        if args.diff_file:
            diff_text = Path(args.diff_file).read_text(encoding="utf-8", errors="replace")
            base_label = args.base or "<diff-file>"
        else:
            repo = Path(args.repo)
            if not repo.is_dir():
                raise RuntimeError("repository path is not a directory: {}".format(repo))
            base_label = args.base or detect_base(repo)
            diff_text = get_diff(repo, base_label)
    except (OSError, RuntimeError) as exc:
        print("error: {}".format(exc), file=sys.stderr)
        return 1

    result = audit_diff(diff_text, args.max_lines, args.max_files, scope)
    result["base"] = base_label
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print_report(result, base_label)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
