#!/usr/bin/env python3
"""List and summarise contribution policy files in a local repository clone.

The script is strictly read-only: it reads local files and never stages,
commits, pushes or contacts a remote. Use it to build a quick map of the rules
a project expects contributors to follow, including any AI/agent policy.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

AI_SIGNAL_RE = re.compile(
    r"(?i)\b(ai|llm|bot|agent|automat|copilot|claude|gpt)\b"
)

ROOT_PATTERNS = [
    "README*",
    "CONTRIBUTING*",
    "AGENTS.md",
    "CLAUDE.md",
    "GOVERNANCE*",
    "SECURITY.md",
    "CODEOWNERS",
    ".coderabbit.yaml",
    ".pre-commit-config.yaml",
    "dependabot.yml",
    "renovate.json",
    "LICENSE*",
]

GITHUB_PATTERNS = [
    "CODEOWNERS",
    "SECURITY.md",
    "CONTRIBUTING*",
    "PULL_REQUEST_TEMPLATE*",
    "dependabot.yml",
    "renovate.json",
    ".coderabbit.yaml",
]

GITHUB_DIRS = ["ISSUE_TEMPLATE", "workflows"]

READ_LIMIT = 200_000
SUMMARY_LIMIT = 160


def _matches(name, patterns):
    """Case-insensitive fnmatch for a file name."""
    lowered = name.lower()
    return any(fnmatch.fnmatch(lowered, pattern.lower()) for pattern in patterns)


def _add_file(found, path):
    """Add a regular file to *found*, deduplicating by resolved path."""
    if path.is_file():
        found.append(path)


def find_policy_files(root):
    """Return policy files under *root*, sorted by relative path.

    The scan is intentionally shallow: the repository root plus the common
    locations under ``.github/``. It never walks the whole tree.
    """
    root = Path(root)
    found = []

    for entry in sorted(root.iterdir(), key=lambda item: item.name.lower()):
        if _matches(entry.name, ROOT_PATTERNS):
            _add_file(found, entry)

    github = root / ".github"
    if github.is_dir():
        for entry in sorted(github.iterdir(), key=lambda item: item.name.lower()):
            if _matches(entry.name, GITHUB_PATTERNS):
                _add_file(found, entry)
        for dirname in GITHUB_DIRS:
            directory = github / dirname
            if directory.is_dir():
                for entry in sorted(directory.rglob("*")):
                    _add_file(found, entry)

    unique = {}
    for path in found:
        try:
            key = path.resolve()
        except OSError:
            key = path.absolute()
        unique.setdefault(key, path)

    return sorted(unique.values(), key=lambda item: item.relative_to(root).as_posix())


def read_text(path, limit=READ_LIMIT):
    """Read a text file, returning None for binary or unreadable content."""
    try:
        data = path.read_bytes()[:limit]
    except OSError:
        return None
    if b"\x00" in data:
        return None
    return data.decode("utf-8", errors="replace")


def _truncate(text, limit=SUMMARY_LIMIT):
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def summarise_text(text):
    """Return the first meaningful paragraph of a document, truncated."""
    paragraph = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            if paragraph:
                break
            continue
        if line.startswith(("<!--", "-->", "#", "|", "```", "---", "![")):
            if paragraph:
                break
            continue
        if line.startswith("[![") or line.startswith("<"):
            if paragraph:
                break
            continue
        paragraph.append(line)
        if len(" ".join(paragraph)) > SUMMARY_LIMIT:
            break
    if not paragraph:
        return ""
    return _truncate(" ".join(paragraph))


def summarise_file(path):
    text = read_text(path)
    if text is None:
        return "(binary or unreadable file)"
    summary = summarise_text(text)
    return summary or "(no prose found)"


def collect_ai_signals(files, root):
    """Return lines in the found text files that mention AI/agents/bots."""
    signals = []
    for path in files:
        text = read_text(path)
        if text is None:
            continue
        relative = path.relative_to(root).as_posix()
        for number, line in enumerate(text.splitlines(), start=1):
            if AI_SIGNAL_RE.search(line):
                signals.append(
                    {"path": relative, "line": number, "text": line.strip()}
                )
    return signals


def _human_size(size):
    if size < 1024:
        return "{} B".format(size)
    return "{:.1f} KB".format(size / 1024.0)


def build_report(root):
    root = Path(root)
    files = find_policy_files(root)
    entries = []
    for path in files:
        entries.append(
            {
                "path": path.relative_to(root).as_posix(),
                "size": path.stat().st_size,
                "summary": summarise_file(path),
            }
        )
    signals = collect_ai_signals(files, root)
    return {
        "root": str(root.resolve()),
        "files": entries,
        "signals": signals,
    }


def print_report(report, verbose=False):
    files = report["files"]
    if not files:
        print("no policy files found")
        return
    print("Policy files in {}:".format(report["root"]))
    for entry in files:
        print(
            "  {} ({}) - {}".format(
                entry["path"], _human_size(entry["size"]), entry["summary"]
            )
        )
        if verbose:
            print("    absolute: {}".format(Path(report["root"]) / entry["path"]))
    signals = report["signals"]
    if signals:
        print("")
        print("AI/agent policy signals:")
        for signal in signals:
            print("  {}:{}: {}".format(signal["path"], signal["line"], signal["text"]))
    else:
        print("")
        print("no AI/agent policy signals found")


def build_parser():
    parser = argparse.ArgumentParser(
        description=(
            "Read-only map of contribution policy files (README, CONTRIBUTING, "
            "AGENTS.md, .github templates, bot configs, licences) in a clone."
        )
    )
    parser.add_argument(
        "--root", default=".", help="repository root to scan (default: .)"
    )
    parser.add_argument(
        "--json", action="store_true", help="emit machine-readable JSON"
    )
    parser.add_argument(
        "--verbose", action="store_true", help="also print absolute file paths"
    )
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    root = Path(args.root)
    if not root.is_dir():
        print("error: not a directory: {}".format(root), file=sys.stderr)
        return 1

    try:
        report = build_report(root)
    except OSError as exc:
        print("error: could not scan {}: {}".format(root, exc), file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print_report(report, verbose=args.verbose)
    return 0


if __name__ == "__main__":
    sys.exit(main())
