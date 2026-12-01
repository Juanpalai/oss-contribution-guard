# Default safe profile

Use this profile when the target repository states no limits of its own, and as a floor
when its policy is silent on a point. It is deliberately conservative. Its purpose is to
keep your contribution reviewable in minutes and to keep you out of the parts of a project
where a stranger — human or agent — should not act without an invitation.

## Precedence

A repository's explicit, stricter limits always override this profile. Read the project's
contribution docs first; where they set a smaller budget, a narrower scope or an extra
gate, follow the project. Where the project is silent, this profile applies. Silence is
never permission to do more.

The profile has two kinds of rules:

- **Size rules** — how much you may change. The user may raise or lower these per case.
- **Safety rules** — what you may touch and how. Nobody lowers these; see below.

## Size budget

One change per PR. A "change" is a single fix, feature or documentation correction that
closes exactly one issue or addresses exactly one clearly stated need.

Stay within all of these at once:

- **About 300 changed lines** — added plus removed, in total.
- **About 5 files** — created, modified, deleted or moved.

Excluded from the line count: documentation prose, tests, generated files and pure moves
(a rename with no content change). Do not use an exclusion as a loophole. If the diff
needs a large generated file, say so in the PR body and explain why it cannot be avoided.

If the work will not fit, stop before writing code. Split it into a sequence of small PRs
and agree the split with the user, or pick a smaller issue.

## Forbidden by default

Do not include any of the following in a contribution unless the user explicitly approves
it for this case **and** the project's own process invites it:

- CI configuration or workflow files (`.github/workflows/`, `.gitlab-ci.yml`, and
  equivalents).
- Dependency additions, removals or version bumps.
- Lockfiles of any kind.
- Licence files or licence headers.
- Mass formatting, reordering or whitespace changes across files.
- Refactors that are not required by the fix.
- Public API changes: exported names, function signatures, CLI flags, config keys,
  wire formats, error types other code may match on.
- Unrelated cleanup: typo fixes in other files, import sorting, dead-code removal,
  comment rewording, "while I was here" edits.

These are the areas where a small mistake is expensive and a reviewer cannot verify the
change from the diff alone. They need a maintainer's judgement, not yours.

## Match the code you touch

Follow the existing style of the file you edit, even where you would write it differently:

- Match naming, error handling, logging, imports and comment density of the surrounding
  code.
- Match the project's formatter and linter configuration; run them if the project does.
- Do not introduce a new pattern, library or abstraction for a local fix.
- Do not reformat lines you are not otherwise changing.

Consistency beats your preferences. A diff that looks foreign is a diff that gets closed.

## Tests and verification

- Include or update a test for every changed behaviour, in the project's existing test
  style and location.
- If the project has no tests for that area, do not invent a test framework; explain in
  the PR what you verified manually and how.
- Run the checks the project documents. Report the exact commands and their results.
- Never weaken, skip or delete a test or check to make the suite pass.

## Adapting the profile

The user may adjust the budget for a specific case:

- Raise the line or file budget when the issue genuinely requires it, and record the
  agreed number in the PR body.
- Lower it freely. A tighter budget is always allowed.
- Change the forbidden list only by explicit, per-case approval from the user, and only
  where the project's process allows the change.

The user may not waive: honest disclosure, the abstention rules, the ban on bypassing
checks, or the rule that you never submit work the user cannot explain. Those are safety
rules, not sizes.

When the project defines its own budget, use the smaller of the two. When the project
defines a forbidden list, treat the union of both lists as forbidden.

## Quick checklist

Before you start:

- [ ] Read the project's contribution docs and any agent policy.
- [ ] Confirm this profile applies, or note the project's stricter rules.
- [ ] Declare the files you expect to touch and the rough size.
- [ ] Confirm the change is one issue, one purpose.

Before you send:

- [ ] Diff is within budget, or the overage is agreed and explained.
- [ ] No forbidden category is present.
- [ ] Style matches the touched files.
- [ ] Tests cover the changed behaviour and pass.
- [ ] The user can explain the change in their own words.
