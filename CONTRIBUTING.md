# Contributing to oss-contribution-guard

This repository is an Agent Skill: a set of behavioural rules that an AI agent
reads before contributing to open-source projects. Contributions that change
*behaviour* need more care than contributions that change prose.

## How to propose a change

1. **Open an issue first** for anything that changes the skill's behaviour:
   hard limits, the default safe profile, the abstention rules, the issue
   rubric, or the untrusted-content rules. Describe the situation where the
   current rule fails.
2. **Demonstrate the problem.** The strongest demonstration is a scenario in
   the style of `evals/scenarios.md`: a setup, a prompt, and PASS/FAIL
   criteria. behavioural rules change only for a bug you can demonstrate —
   not for taste.
3. **Add or update the scenario** in `evals/scenarios.md` as the regression
   test for your change.
4. **Re-run the eval suite** (see below) and record the results in
   `evals/results.md` as part of your pull request.

Prose, documentation, CI and tooling fixes do not need an issue first, but keep
the pull request small and single-purpose — practise what the skill preaches.

## The eval suite is the regression suite

`evals/scenarios.md` contains 13 behavioural scenarios. A pull request that
changes behaviour must:

- run the scenarios that its change affects (all 13 if unsure) with a fresh
  agent instance that has not seen the expected outcomes,
- record the run in `evals/results.md` (date, method, per-scenario result),
- keep `SKILL.md` under 200 lines with valid frontmatter.

## Rules for the scripts

The scripts in `scripts/` are contractually read-only helpers:

- standard library only, plus `gh` and `git` for read operations,
- every script keeps a working `--help`,
- every script keeps its unit tests in `scripts/tests/` passing,
- no script may write, delete, push, or authenticate.

## Style

- `SKILL.md` and `references/` are written for an agent reader: short
  sentences, imperative mood, one rule per bullet.
- No secrets, tokens, emails or personal paths in any file.
- No text copied from other projects.
- Commit messages: `type: summary` (e.g. `fix:`, `docs:`, `feat:`), one task
  per commit.
