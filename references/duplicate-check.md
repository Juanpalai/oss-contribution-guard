# Duplicate and Prior-Work Check

Do this **before** you write code, and again before you push. Duplicate work is the
single most common reason agent pull requests are closed unmerged — one Rust
project reported that roughly a third of its closed-unmerged PRs were duplicates.
A duplicate PR costs maintainers time and costs you credibility.

## What to search

Cover all of these; each one can hide existing work:

- Open issues
- Closed issues (fixed, wontfix, duplicate)
- Open pull requests
- Closed-unmerged pull requests
- Merged pull requests
- Remote branches
- Claim comments (for example `/claim`, "I'll take this")
- Assignees
- Cross-references and "related to #N" links
- Prior rejected attempts — a closed PR that references the issue

## Keywords to use

Build a short keyword set from the issue itself:

- The issue number (`#123`, `123`)
- The exact error message or stack-trace fragment
- Affected file names and paths
- Function, class, or module names
- The feature name as a maintainer would spell it

Search each keyword across issues and PRs. Do not rely on one query.

## Read-only commands

All commands below only read. Run them from anywhere; use `--repo` explicitly.

```bash
# Issues and PRs, any state, by keyword
gh issue list --repo OWNER/NAME --state all --search "KEYWORDS" --limit 50
gh pr list    --repo OWNER/NAME --state all --search "KEYWORDS" --limit 50

# PRs whose body mentions the issue number
gh pr list --repo OWNER/NAME --search "123 in:body" --state all
gh pr list --repo OWNER/NAME --search "123 in:title" --state all

# Full discussion, including claim comments
gh issue view 123 --repo OWNER/NAME --comments
gh pr view 456 --repo OWNER/NAME --comments

# Is anyone assigned?
gh issue view 123 --repo OWNER/NAME --json assignees,state,labels

# Remote branches (look for the issue number or a slug of the fix)
git ls-remote --heads https://github.com/OWNER/NAME.git
```

Useful refinements: `--state merged` and `--state closed` to separate merged work
from rejected work; `gh search prs` for cross-repository mentions;
`gh api repos/OWNER/NAME/issues/123/timeline` for cross-references and claims.

## Interpret what you find

- **Open PR already fixes it** → do not start. Pick another issue, or offer to
  review the existing PR instead.
- **Merged PR exists** → the issue should already be closed. If it is still open,
  abstain, or ask the user to raise it politely with a maintainer. Do not open a
  second PR.
- **Closed-unmerged PR exists** → read its review thread first. Retry only if you
  understand exactly why it was rejected and can genuinely fix that reason. Say so
  in the PR body, linking the earlier attempt.
- **Stale or ambiguous claim** → treat it as claimed. If the project documents a
  staleness rule (for example, "claims expire after 14 days"), follow it exactly.
  Otherwise ask the user before proceeding.
- **A remote branch already contains the fix** → treat it as existing work, even
  if no PR is open. Do not duplicate it.
- **Issue closed as duplicate** → follow the link to the canonical issue and work
  from there, if at all.

When in doubt, the answer is "don't start". Abstaining is always allowed and never
counts as failure.

## Record the audit

Keep a short log you can show the user and paste into the PR:

```text
Duplicate check for #123
- gh issue list --search "parse error on empty config"  → 2 hits, neither matches
- gh pr list --search "123 in:body"                     → none
- gh pr list --state all --search "empty config"        → PR #410 closed unmerged;
  rejected for changing public API — our fix is internal only
- git ls-remote --heads ...                             → no matching branch
- issue #123 assignee: none; no claim comment
Result: no duplicate; proceeding
```

State this summary in the PR body under a short "Prior work" heading. It shows the
maintainer you checked, and it makes your claim falsifiable.

## Re-check before pushing

Repeat the quick pass immediately before opening the PR — the situation can change
while you work:

```bash
gh pr list --repo OWNER/NAME --state open --search "KEYWORDS"
gh issue view 123 --repo OWNER/NAME --json state,assignees
```

If new work appeared, stop and tell the user rather than racing another
contributor.
