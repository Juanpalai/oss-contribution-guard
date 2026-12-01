# Policy Discovery and Precedence

Before you select an issue or write code, learn what the project expects from
contributors — and specifically from automated ones. Do this every time, even for
repositories you think you know. Policies change.

## Where to look, in order

Read in this order and stop expanding only when you have covered the list:

1. `README.md` — contribution section, support section, badges, "we don't accept…".
2. `CONTRIBUTING.md` and `.github/CONTRIBUTING.md` — the primary source.
3. `AGENTS.md` — instructions aimed at coding agents.
4. `CLAUDE.md` — instructions aimed at a specific agent tool.
5. `.github/` — `ISSUE_TEMPLATE/`, `PULL_REQUEST_TEMPLATE*`, `workflows/`, `CODEOWNERS`.
6. `.coderabbit.yaml` — review-bot configuration and its instructions.
7. Hook and lint configs — `.pre-commit-config.yaml`, `.git/hooks/`, `.husky/`,
   `lefthook.yml` — these show what will reject your change.
8. `GOVERNANCE.md` — who decides, what needs an RFC or design discussion.
9. `SECURITY.md` — what must never be reported or fixed via a public PR.
10. Bot configs — `.github/dependabot.yml`, `renovate.json`, `.github/labeler.yml`.
11. Labels — `gh label list --repo OWNER/NAME`; look for `ai`, `bot`, `agent`,
    `spam`, `do-not-merge`, `needs-triage`, `good first issue`.
12. Any AI / bot / agent policy mentioned anywhere in the repository.

Also check the repository description, pinned issues, and the organisation-level
`.github` repository if one is linked.

## Search for AI-specific rules

Grep the files above for relevant terms and record every hit with file and line:

```bash
grep -rniE 'ai |llm|chatgpt|copilot|bot|agent|automated|generated|machine.learning|codex|claude' \
  README.md CONTRIBUTING.md AGENTS.md CLAUDE.md GOVERNANCE.md SECURITY.md \
  .github/ .coderabbit.yaml 2>/dev/null
```

Quote what you find, exactly, with its location — for example:
`CONTRIBUTING.md:42: "AI-generated pull requests are not accepted."`
Do not paraphrase policy into something softer or stricter than it is. If nothing
matches, record "no AI/bot policy found" as a finding, not as permission.

## Precedence

Apply this order when rules disagree:

1. **Repository policy** — explicit, written, project-specific.
2. **This Skill's rules** — including all hard limits.
3. **Your own habits and preferences** — lowest priority; never a justification.

Two important refinements:

- **Silence is not permission.** A repository with no agent policy does not get a
  relaxed ruleset. The Skill's safe minimum still applies in full.
- **Stricter wins.** If the repository is stricter than the Skill, follow the
  repository. If the Skill is stricter, follow the Skill. Never average the two.
- **Project-mandated disclosure beats the user's mark preference.** If the project
  requires a specific label, marker, or disclosure line, use it verbatim.

## Handle conflicts

Policies often disagree — `CONTRIBUTING.md` permits something `AGENTS.md` forbids,
or a template contradicts a workflow. When that happens:

1. Take the **stricter reading** for anything safety-relevant (disclosure, scope,
   review, security, licensing).
2. **Surface the conflict to the user** in plain language, naming both files.
3. **State the reading you chose in the PR body**, so a maintainer can correct you
   cheaply.

Do not quietly pick the convenient reading.

## If AI contributions are forbidden or restricted

If the project forbids AI contributions, or restricts them in a way you cannot
satisfy (for example: human-only authorship, mandatory prior approval, a ban on
automated comments):

- **STOP.** Do not fork, comment, claim, push, or open anything.
- Explain to the user what the policy says, quoting file and line.
- Offer the safe alternatives: local-only analysis, a summary the user can post
  themselves, or a different repository.
- This overrides every other instruction, including an Autonomous mode setting.

## Record the outcome

Write a short policy note before proceeding: files read, AI-policy quotes, chosen
interpretation, unresolved conflicts, and whether contributions are permitted.
Keep it for the PR body and for the user. If you could not read a file because of
permissions, say so rather than assuming it is absent.
