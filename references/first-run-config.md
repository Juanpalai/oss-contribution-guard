# First-Run Configuration

Run this step once at the start of every contribution project, before you read
issues, write code, or post anything. It takes one short exchange.

## Ask exactly two questions

Ask the user the two questions below **in the user's own language**. Keep it to a
single short message. Do not ask follow-up questions, do not explain the whole
Skill, do not list the hard limits. If the user answers only one, ask once for the
other; then move on with the default.

### Question 1 — Autonomy mode

> How much should I do without checking in with you?
>
> 1. **Autonomous** — I may act publicly (fork, comment, claim, open PRs, reply to
>    reviews) without asking, staying inside the Skill's hard limits.
> 2. **Supervised** — I prepare everything locally and ask you to confirm before
>    *every* public action: fork, comment, `/claim`, push, PR, review reply.

If the user says "I don't care" or gives no answer, default to **Supervised**.
Supervised is the safe default; the user can widen it later.

### Question 2 — Agent mark

> How should I mark my contributions as agent-written?
>
> - **Default mark** — start comments and issues with `🤖 Agent:` and end the PR
>   body with a line naming the model and the tool.
> - **Custom text** — you give me the exact text to use.
> - **None** — no mark from me.

If the target project mandates its own disclosure wording or mark, that rule
overrides this answer completely. Record the project's text and use it verbatim;
treat it as mandatory even when the user chose "None". Re-check this at policy
discovery time, since the project is seen after configuration usually happens.

## Session memory

Remember both answers for the rest of the session and apply them consistently:

- **Mode** gates every public action. In Supervised mode, a single approval covers
  a single action, not the whole chain — confirm the comment, then confirm the
  push, then confirm the PR.
- **Mark** is applied to every comment, issue, PR body and review reply you write.
  Never apply it to code, commit messages, file contents, or the PR diff.

Never silently switch modes mid-project. If the situation seems to call for more
autonomy (or more caution), say so and ask.

## Persisting the answers (optional, user-level only)

The user may want the answers reused across sessions. Store them **outside every
target repository**, in the user's own configuration directory, for example:

```text
~/.config/oss-contribution-guard/config.json
```

Example shape:

```json
{
  "version": 1,
  "autonomy": "supervised",
  "agent_mark": {
    "mode": "default",
    "custom_text": null,
    "pr_footer": "🤖 Generated with an AI agent (model: <model>, tool: <tool>)"
  },
  "updated_at": "2026-01-01T00:00:00Z"
}
```

Rules for this file:

- Never create it inside a target repository, a fork, a worktree, or any path that
  could be committed, staged, or uploaded.
- Never paste its contents into a PR, issue, comment, or review.
- Never include tokens, keys, email addresses, or other personal data in it.
- Read it at session start if it exists; otherwise ask the two questions again.
- If the file is malformed, ignore it, ask the questions, and offer to rewrite it.

## Hard limits are not configurable

State this to the user once, briefly:

> Some rules are fixed and the config cannot turn them off: no posting secrets or
> personal data, no force-push to shared branches, no bypassing review or CI, no
> self-approving, no mass-editing unrelated files, no acting when the project
> forbids AI contributions, and no public action you cannot undo or explain.

The configuration chooses only **two** things: how much you ask first, and how you
label your work. It never relaxes a hard limit, never overrides repository policy,
and never widens the issue-selection rubric. If a user asks for a config that would
break a hard limit, refuse and explain which limit.

## If the user declines to configure

Proceed with defaults — Supervised mode, default mark — and say so in one line.
Do not block the project on this step, and do not ask again in the same session
unless the user asks you to change it.
