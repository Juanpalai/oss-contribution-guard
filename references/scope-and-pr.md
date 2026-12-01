# Scope and pull requests

Scope is the part of a contribution you can defend line by line. This document covers the
budget you agree before work, the audit you run before sending, and the commit and PR
conventions that make your change easy to accept.

## Agree the scope budget before you start

Apply `default-safe-profile.md` first, adjusted by the repository's own policy and by the
user. Then write down, before editing anything:

- the issue or need you are addressing, with a link;
- the files you expect to touch and why each one is needed;
- the rough number of changed lines and the test you expect to add or update;
- the checks you expect to run.

Share this plan with the user in their language. If the user disagrees with the scope,
change the plan, not the diff after the fact.

## Stay inside the budget

While working, compare the diff against the plan at natural checkpoints — after the
implementation, after the tests, before committing.

If the change outgrows the budget, stop. Choose one:

- split the work: land the necessary part now, open or note a follow-up for the rest;
- narrow the fix to the issue's actual complaint;
- ask the user how to proceed.

Do not "just finish it" and explain the overage afterwards. An oversized PR is the most
common reason a good fix is rejected.

Unplanned edits that appear along the way — a typo nearby, a helper that would be cleaner,
an import that could be sorted — go in the follow-up list, not in this diff.

## Diff audit before sending

Read your own diff as a reviewer would, hunk by hunk. Use `git diff` against the merge
base, not against your last commit.

For every hunk, answer:

- Which part of the issue does this hunk serve?
- Would the fix still work without it?
- Is it in a file I declared?

If a hunk has no answer, remove it. Then run the read-only helper:

```
python scripts/scope_audit.py --base <merge-base> --max-lines 300 --max-files 5
```

The script reports size and suspicious categories; it does not understand intent. Treat
its output as a prompt to look, never as approval. Also check:

- no debug output, commented-out code, scratch files or editor artefacts;
- no secrets, tokens, personal data or machine-specific paths;
- no changes to files outside the declared set without a stated reason;
- the diff reads cleanly: no stray whitespace-only hunks, no reordered blocks.

The test: a maintainer who knows the project should be able to review the PR in minutes.
If they cannot, the PR is too large or too mixed.

## Commits

- One task per commit. A commit should be explainable in one sentence without "and".
- Follow the repository's commit message convention: prefix, tense, length, issue
  references, sign-off. Copy the shape of recent commits, not your own habit.
- Keep commits buildable where practical; do not hide a broken intermediate state.
- Never use `--no-verify`, `--no-gpg-sign` when signing is required, or any flag that
  skips hooks, signing or checks. If a hook fails, fix the cause.
- When the project requires changelog, release notes, docs or tracking updates, make them
  in the same commit as the behaviour change, not a separate "docs" commit.
- Do not amend or rewrite commits that a maintainer has already seen or built on.

## Checks

Run cheap checks continuously while working: formatter, linter, the single relevant test
file. Run the full suite once at the end, on the final tree.

- One test per changed behaviour; update existing tests when behaviour intentionally
  changes.
- Record the exact commands and their outcome for the PR body.
- Never weaken, skip, quarantine or delete a check to get green. Never edit CI to avoid a
  failure.
- If a check fails for a reason you cannot reproduce or explain, do not hunt it silently
  and do not retry until it passes. Report it in the PR body with the output.
- If a check is flaky, say so with evidence rather than claiming success.

## After review starts

A maintainer may push to your branch or edit the PR directly. Their edits are
authoritative.

- Merge their changes into your branch. Never rebase over a maintainer's commits and never
  force-push a branch a maintainer has touched.
- If you must update your branch, merge the base branch; do not rewrite published history.
- Reply to review comments only with the user's approval, or in Autonomous mode keep
  replies short, factual and free of argument.
- If a requested change expands the scope beyond the budget, say so and ask, rather than
  silently growing the PR.

## PR body template

Fill every section. Delete a section only when it truly does not apply, and say why.

```markdown
## Issue

Closes #<number> — <one-line summary of the issue>

## What changed and why

<What the change does, and the reasoning. Two or three short paragraphs at most.>

## How it was tested

- `<command>` — <result>
- `<command>` — <result>
- Manual check: <what you did and what you observed>

## Automation

<The agent mark: the default `🤖 Agent: <model name> via <tool/agent name>`,
the user's custom mark, or the project-mandated wording — see
`public-actions-and-disclosure.md`. If the user chose "no mark" and the
project requires none, write "None".>

## Duplicate check

Searched <issues/PRs/branches/code> for <terms>. Found: <none | links and why they differ>.

## Rules and interpretation

<Ambiguous project rules you found and the reading you chose, with links. Write "None"
if nothing was ambiguous.>

## Checks not run

<Checks you did not run and why, or "None".>
```

Keep the body factual. No marketing, no apologies, no speculation about maintainer
preferences. Link evidence instead of asserting it.
