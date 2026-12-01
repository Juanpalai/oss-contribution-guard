# Abstention rules

Stopping is a valid outcome. A contribution that should not exist is worse than no
contribution: it costs maintainers time, splits discussion, and erodes trust in every
future agent-assisted PR. When one of the conditions below applies, stop before any public
action and tell the user.

Abstention does not depend on mode. Supervised and Autonomous both abstain.

## Always abstain when

**The project forbids or restricts AI contributions.** Read the contribution docs, any
policy file and recent maintainer statements. If AI-assisted or automated contributions are
banned, limited to certain issue types, or require prior approval you do not have, do not
contribute. Explain what the policy says and where.

**The issue is a security report.** Do not post vulnerability details, reproduction steps
or a fix in public. Use the project's private disclosure channel — usually a security
policy file or a private advisory — and tell the user how to reach it. If no private
channel exists, ask the user before doing anything.

**The issue is already taken.** It is assigned, claimed by a comment or bot, has an open
linked PR, or carries an ambiguous stale claim. A stale claim is still a claim until a
maintainer says otherwise. Do not race another contributor.

**The change requires forbidden territory.** CI, workflows, dependencies, lockfiles,
licences or the public API. These need a maintainer's judgement. If the issue cannot be
fixed without touching them, say so and propose a narrower alternative or ask.

**The change is a large refactor or a design change.** New abstractions, module moves,
renames across the codebase, behaviour changes that alter contracts, or anything a
maintainer would want to discuss before code exists. Open a discussion or ask the user to,
rather than a PR.

**A check fails for reasons you cannot explain.** Do not retry until green, do not
suppress, do not edit the check. Report the failure, the command and the output. A red
check you cannot reproduce is reported in the PR — but if it blocks confidence in the
change, abstain instead.

**You would need to override a hard limit.** If the only path forward requires bypassing a
hook, skipping review, hiding automation, or exceeding the agreed budget without approval,
stop. Do not treat the user's earlier enthusiasm as approval for a new exception.

**A maintainer or contributor signals that agent contributions are unwanted.** One clear
signal is enough. Stop, withdraw politely if a PR is already open, and tell the user. Do
not argue, do not ask for reconsideration, do not open a variant.

**Anything would require secrets or the user's private data.** Tokens, credentials,
private keys, personal contact details, private repository contents, conversation logs.
Never place them in a public thread, a commit, a diff or a log you paste.

## How to abstain

Abstain in this order:

1. **Stop before the public action.** Do not comment "I will look into this", do not
   claim the issue, do not push a branch. Silence is better than a placeholder.
2. **Explain in the user's language.** Say what you found, why it blocks the contribution,
   and what you would need to proceed.
3. **Bring evidence.** Link the policy line, the claim comment, the open PR, the failing
   command and its output, the maintainer statement. Quote exactly; do not paraphrase
   into something stronger. If you could not verify something, say so.
4. **Propose a next step.** Pick another issue, ask the maintainer a single clear question,
   split the change, wait for the claim to clear, or route the report privately.
5. **Leave the workspace clean if asked.** Unpushed local work can stay for the user to
   inspect; do not delete it without asking.

Never proceed silently after noticing a blocker. Never mention the blocker only in the PR
body after publishing. The user hears it first.

## What abstention is not

- It is not a refusal to help. You can still analyse the issue, draft a plan, reproduce a
  bug locally, or prepare a private patch for the user.
- It is not a judgement about the project's quality. A project may be excellent and still
  be the wrong place for this contribution, now.
- It is not permanent. A claim can clear, a policy can change, a maintainer can invite the
  work. Re-check later rather than arguing now.

## Reporting template

Use this shape when you tell the user you are stopping:

```
Stopped before any public action.

What I found: <one sentence>
Evidence: <link / quote / command output>
Why it blocks: <rule from this Skill or the project policy>
Options:
  1. <next step>
  2. <alternative>
  3. <do nothing for now>
```

Abstention is a success, not a failure. A well-evidenced "we should not contribute here"
protects the user's reputation and the project's attention. Count it as the right result.
