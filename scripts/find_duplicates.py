#!/usr/bin/env python3
"""Search issues, pull requests and branches for work that predates yours.

Read-only by design. It runs only ``gh ... list``, ``gh issue view`` and
``git ls-remote`` queries; it never comments, claims, pushes or authenticates.
Use ``--dry-run`` to inspect the exact commands without network access.
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

ISSUE_FIELDS = "number,title,state,url"
PR_FIELDS = "number,title,state,url,body"
SEARCH_LIMIT = "50"
CLAIM_RE = re.compile(
    r"(?i)(/claim\b|\bclaim(?:ing)? this\b|\bworking on this\b|"
    r"\bi(?:'ll| will) take this\b|\btaking this\b|\bassign me\b|\bi'?m on it\b)"
)
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def repo_from_remote(url):
    """Extract OWNER/NAME from a GitHub remote URL."""
    url = url.strip()
    if url.endswith(".git"):
        url = url[:-4]
    match = re.search(r"github\.com[:/]+([^/]+)/([^/]+)$", url)
    if not match:
        raise RuntimeError("remote is not a GitHub repository: {!r}".format(url))
    return "{}/{}".format(match.group(1), match.group(2))


def infer_repo(cwd="."):
    """Infer OWNER/NAME from the ``origin`` remote, with a clear error."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(cwd), "remote", "get-url", "origin"],
            capture_output=True, text=True,
        )
    except FileNotFoundError:
        raise RuntimeError("git is not installed or not on PATH")
    if proc.returncode != 0:
        detail = (proc.stderr or "").strip()
        message = (
            "could not infer repository: no usable 'origin' remote in {}. "
            "Pass --repo OWNER/NAME.".format(cwd)
        )
        raise RuntimeError(message + (" git said: " + detail if detail else ""))
    return repo_from_remote(proc.stdout)


def validate_repo(repo):
    if not REPO_RE.match(repo or ""):
        raise RuntimeError("invalid repository {!r}; expected OWNER/NAME".format(repo))
    return repo


def _split_csv(value):
    return [part.strip() for part in (value or "").split(",") if part.strip()]


def expand_keywords(issue=None, keywords="", files=""):
    """Combine issue number, free keywords and file names, de-duplicated."""
    terms = [str(issue)] if issue is not None else []
    terms.extend(_split_csv(keywords))
    terms.extend(Path(path.replace("\\", "/")).name for path in _split_csv(files))
    unique, seen = [], set()
    for term in terms:
        key = term.casefold()
        if key and key not in seen:
            seen.add(key)
            unique.append(term)
    return unique


def _issue_list(repo, term):
    return [
        "gh", "issue", "list", "--repo", repo, "--state", "all",
        "--search", term, "--limit", SEARCH_LIMIT, "--json", ISSUE_FIELDS,
    ]


def _pr_list(repo, term):
    return [
        "gh", "pr", "list", "--repo", repo, "--state", "all",
        "--search", term, "--limit", SEARCH_LIMIT, "--json", PR_FIELDS,
    ]


def build_commands(repo, issue=None, keywords="", files=""):
    """Build the complete list of read-only commands, in a stable order."""
    commands = []
    for term in expand_keywords(issue=issue, keywords=keywords, files=files):
        commands.append(_issue_list(repo, term))
        commands.append(_pr_list(repo, term))
    if issue is not None:
        term = "{} in:body".format(issue)
        commands.append(_issue_list(repo, term))
        commands.append(_pr_list(repo, term))
        commands.append(["gh", "issue", "view", str(issue), "--repo", repo, "--comments"])
    commands.append(
        ["git", "ls-remote", "--heads", "https://github.com/{}.git".format(repo)]
    )
    return commands


def run_command(command):
    return subprocess.run(command, capture_output=True, text=True)


def check_gh():
    """Return an error message when gh is missing or unauthenticated."""
    try:
        version = run_command(["gh", "--version"])
    except FileNotFoundError:
        return "gh is not installed or not on PATH"
    if version.returncode != 0:
        return "gh could not be executed: {}".format((version.stderr or "").strip())
    auth = run_command(["gh", "auth", "status"])
    if auth.returncode != 0:
        detail = (auth.stderr or auth.stdout or "").strip().splitlines()
        return "gh is not authenticated" + (": " + detail[0] if detail else "")
    return None


def _json_list(output):
    try:
        data = json.loads(output)
    except (TypeError, ValueError):
        return []
    return data if isinstance(data, list) else []


def _add_unique(items, item, key):
    if not any(str(existing.get(key)) == str(item.get(key)) for existing in items):
        items.append(item)


def _branch_matches(name, terms):
    lowered = name.lower()
    return any(
        term.lower() in lowered or term.lower().replace(" ", "-") in lowered
        for term in terms
    )


def parse_branches(output, terms):
    branches = []
    for line in output.splitlines():
        if "refs/heads/" in line:
            name = line.split("refs/heads/", 1)[1].strip()
            if name and _branch_matches(name, terms):
                branches.append(name)
    return branches


def parse_claims(output):
    claims = []
    for line in output.splitlines():
        stripped = line.strip()
        if stripped and CLAIM_RE.search(stripped) and stripped not in claims:
            claims.append(stripped[:300])
    return claims


def run_queries(commands, terms):
    results = {"issues": [], "prs": [], "branches": [], "claims": [], "errors": []}
    for command in commands:
        try:
            proc = run_command(command)
        except FileNotFoundError:
            results["errors"].append({"command": command, "error": "command not found"})
            continue
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout or "").strip().splitlines()
            results["errors"].append({
                "command": command,
                "error": detail[0] if detail else "command failed",
            })
            continue
        if command[:3] == ["gh", "issue", "list"]:
            for item in _json_list(proc.stdout):
                _add_unique(results["issues"], {
                    "number": item.get("number"), "title": item.get("title", ""),
                    "state": str(item.get("state", "")).upper(),
                    "url": item.get("url", ""),
                }, "number")
        elif command[:3] == ["gh", "pr", "list"]:
            for item in _json_list(proc.stdout):
                _add_unique(results["prs"], {
                    "number": item.get("number"), "title": item.get("title", ""),
                    "state": str(item.get("state", "")).upper(),
                    "url": item.get("url", ""), "body": item.get("body", "") or "",
                }, "number")
        elif command[:3] == ["gh", "issue", "view"]:
            for claim in parse_claims(proc.stdout):
                if claim not in results["claims"]:
                    results["claims"].append(claim)
        elif command[:2] == ["git", "ls-remote"]:
            results["branches"] = parse_branches(proc.stdout, terms)
    return results


def classify_verdict(results):
    """Return (verdict, reason) from collected search results."""
    prs = results.get("prs", [])
    open_prs = [pr for pr in prs if pr.get("state") == "OPEN"]
    merged = [pr for pr in prs if pr.get("state") == "MERGED"]
    closed = [pr for pr in prs if pr.get("state") == "CLOSED"]
    open_issues = [i for i in results.get("issues", []) if i.get("state") == "OPEN"]

    if results.get("claims"):
        return "CLAIMED", "the issue has {} claim-like comment(s); treat it as taken".format(
            len(results["claims"]))
    if open_prs:
        return "DUPLICATE-LIKELY", "{} open PR(s) already reference this work".format(
            len(open_prs))
    if results.get("branches"):
        return "DUPLICATE-LIKELY", "{} matching remote branch(es) exist".format(
            len(results["branches"]))
    if merged:
        return "DUPLICATE-LIKELY", "a merged PR already covers this; the issue should be closed"
    if closed:
        return "UNCLEAR", "{} closed-unmerged PR(s) exist; read the review before retrying".format(
            len(closed))
    if open_issues:
        return "UNCLEAR", "{} open issue hit(s) with the same terms; check for overlap".format(
            len(open_issues))
    if results.get("errors"):
        return "UNCLEAR", "{} query/queries failed; the picture is incomplete".format(
            len(results["errors"]))
    return "SAFE", "no open PR, merged PR, claim, matching branch or open issue hit found"


def _print_hits(label, items, render):
    print("{}:".format(label))
    if not items:
        print("  none")
    for item in items:
        print("  " + render(item))


def _pr_text(pr):
    return "#{} {} {}".format(pr["number"], pr["title"], pr["url"])


def print_report(repo, terms, results, verdict, reason):
    prs = results["prs"]
    print("Duplicate check for {}".format(repo))
    print("Searched: {}".format(", ".join(terms) or "(no terms)"))
    print("")
    _print_hits("Open PRs (strong duplicate signal - do not start)",
                [pr for pr in prs if pr["state"] == "OPEN"], _pr_text)
    _print_hits("Closed-unmerged PRs (read the review before retrying)",
                [pr for pr in prs if pr["state"] == "CLOSED"], _pr_text)
    _print_hits("Merged PRs (the issue should already be closed)",
                [pr for pr in prs if pr["state"] == "MERGED"], _pr_text)
    _print_hits("Matching remote branches", results["branches"], lambda name: name)
    _print_hits("Claim-like comments", results["claims"], lambda text: text)
    if results["issues"]:
        _print_hits("Issue search hits (for context)", results["issues"],
                    lambda issue: "#{} [{}] {}".format(
                        issue["number"], issue["state"], issue["title"]))
    if results["errors"]:
        _print_hits("Query errors", results["errors"],
                    lambda error: "{}: {}".format(
                        " ".join(shlex.quote(part) for part in error["command"]),
                        error["error"]))
    print("")
    print("Verdict: {} - {}".format(verdict, reason))


def build_parser():
    parser = argparse.ArgumentParser(
        description=(
            "Read-only duplicate check across issues, PRs and remote branches. "
            "Exit codes: 0 safe/advisory, 1 duplicate, claimed or query error."
        )
    )
    parser.add_argument("--repo", help="OWNER/NAME (default: inferred from origin)")
    parser.add_argument("--issue", type=int, help="issue number to search around")
    parser.add_argument("--keywords", default="", help="comma-separated keywords")
    parser.add_argument("--files", default="", help="comma-separated affected paths")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the read-only commands and run nothing")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.issue is None and not args.keywords.strip() and not args.files.strip():
        parser.error("provide at least one of --issue, --keywords or --files")

    try:
        repo = validate_repo(args.repo) if args.repo else infer_repo(".")
    except RuntimeError as exc:
        print("error: {}".format(exc), file=sys.stderr)
        return 1

    commands = build_commands(repo, args.issue, args.keywords, args.files)
    terms = expand_keywords(args.issue, args.keywords, args.files)

    if args.dry_run:
        print("Repository: {}".format(repo))
        print("DRY RUN: the following read-only commands would run:")
        for command in commands:
            print("  " + shlex.join(command))
        return 0

    gh_error = check_gh()
    if gh_error:
        print("error: {}".format(gh_error), file=sys.stderr)
        print("hint: re-run with --dry-run to inspect commands without network access.",
              file=sys.stderr)
        return 1

    results = run_queries(commands, terms)
    verdict, reason = classify_verdict(results)
    if args.json:
        print(json.dumps({"repo": repo, "terms": terms, "verdict": verdict,
                          "reason": reason, "results": results},
                         indent=2, ensure_ascii=False))
    else:
        print_report(repo, terms, results, verdict, reason)
    unsafe = verdict in ("DUPLICATE-LIKELY", "CLAIMED") or results["errors"]
    return 1 if unsafe else 0


if __name__ == "__main__":
    sys.exit(main())
