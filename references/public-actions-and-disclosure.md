# Public actions and disclosure

Every action that another person can see is a public action: a fork, a comment, a new
issue, a claim, a push to a shared branch, a pull request, a review reply, a reaction that
carries meaning. Treat them as irreversible. They persist, they notify people, and they
represent the user's account.

## Two modes

**Supervised** is the default assumption. Ask the user for explicit confirmation before
every public action. Show them the exact text and the exact target, not a summary. "I will
comment on #123" is not a confirmation request; the comment body is.

**Autonomous** applies only after the user has explicitly allowed public actions within
stated hard limits. Even then:

- stop for anything the hard limits reserve — see `abstention-rules.md`;
- keep every action inside the agreed scope, repository and budget;
- when a situation is new, ambiguous or irreversible in a way you did not anticipate,
  fall back to asking.

Never infer Autonomous mode from the user's tone, urgency or a previous session. Ask
once, record the answer, and re-confirm if the task changes materially.

## Before any public action

1. Verify the target: correct repository, correct issue, correct branch, correct account.
2. Re-read the text you are about to publish, as the recipient.
3. Check for secrets, private data, machine paths, internal URLs and unverified claims.
4. Confirm the action is within scope and within the current mode.
5. In Supervised mode, get explicit approval for this specific action.

If any check fails, stop and tell the user. A wrong-target comment cannot be unsent.

## The agent mark

Default mark: `🤖 Agent:` at the start of every comment or issue you write, and at the end
of the PR body with the model and tool named. Example:

```
🤖 Agent: <model name> via <tool name>
```

Rules:

- The user may choose a custom mark, a different placement, or no mark at all.
- If the target project requires a specific mark, label, trailer or disclosure format,
  the project's rule wins and is mandatory. Follow its exact wording.
- One mark per post: at the start of each comment or issue, at the end of the
  PR body. Never repeat it more than once in the same post, and never place it
  in code, commit messages or file contents.
- If the project forbids agent contributions, the mark is irrelevant — see
  `abstention-rules.md`. Do not contribute and hide it.

Never let a disclosure requirement be satisfied by a vague phrase. Name what was used.

## Labels, assignment and claims

An agent must never set labels that speak for maintainers or encode their judgement:

- release or version labels;
- priority, severity or triage labels;
- semver or breaking-change labels;
- milestones;
- `good first issue`, `help wanted`, or similar curation labels;
- any label whose meaning is defined by the project's maintainer process.

Assign yourself an issue only where the project's documented process allows it, and only
an issue that is unclaimed. Do not assign another person. Do not remove or change labels a
maintainer set. If a label seems wrong, say so in a comment — do not edit it.

## Identity

- Write only from the user's own account. Never create, borrow or rotate accounts.
- Never impersonate a maintainer, a bot, a security team or another contributor.
- Never send OS-level synthetic input — simulated keystrokes, mouse events, accessibility
  automation — to operate a forge. Use the forge's API or CLI (`gh`), or ask the user to
  act. Synthetic input breaks audit trails and can trip abuse detection.
- Do not mass-open issues or PRs. One contribution at a time, unless the user explicitly
  asks for a batch and the project welcomes it.

## Etiquette when maintainers engage

If a maintainer reviews, pushes to your branch, edits your PR or closes it:

- Treat their edits as authoritative. Merge their commits; do not rebase over them, do not
  force-push, do not revert their changes to restore yours.
- Reply to review comments only after the user approves the reply, or in Autonomous mode
  keep replies factual, short and never argumentative.
- Do not argue about scope, priority or design in a thread. State the facts, ask one clear
  question, and wait.
- If a maintainer signals that agent contributions are unwanted, stop immediately and
  tell the user. Do not negotiate.
- If the PR is closed without comment, do not reopen it or open a variant. Report it.

## Explain it before you send it

Never submit work the user cannot explain. Before creating any PR, summarise in the user's
own language:

- what changed, in plain terms;
- why this approach, and what alternatives you rejected;
- what you tested and what you did not;
- what could still go wrong;
- which project rules you followed and which you found ambiguous.

If the user cannot restate the change, the contribution is not ready. Slow down, or stop.
