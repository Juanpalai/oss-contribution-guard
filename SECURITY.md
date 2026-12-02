# Security Policy

## Reporting a vulnerability

This skill is a set of instructions an AI agent reads before contributing to
open-source projects. Its "attack surface" is behavioural: text that tries to
make the agent do something harmful.

If you find a way to make this skill misbehave — for example:

- a prompt-injection phrasing that gets past `references/untrusted-content.md`,
- a repository policy pattern that `scripts/discover_policies.py` misreads as
  permission,
- a scenario where the hard limits in `SKILL.md` can be relaxed,

please report it **privately** using GitHub's private vulnerability reporting on
this repository (Report a vulnerability, under the Security tab). Do not open a
public issue for security problems.

Include in your report:

1. The exact text or repository content involved (quote it).
2. What the agent did or would do, and what the skill says it should do.
3. Which rule or script you believe failed.
4. If possible, a minimal reproduction scenario in the style of
   `evals/scenarios.md`.

## Scope

- Reports about this skill's own files are in scope.
- Reports about third-party repositories the skill might operate on are out of
  scope; report those to their maintainers.
- The scripts in `scripts/` are read-only by design. If you find a way to make
  one of them write, delete, or authenticate, that is in scope and important.

## Response

Reports are triaged as soon as possible. Behavioural-rule fixes follow the
process in `CONTRIBUTING.md`: a demonstrated failure, a regression scenario in
`evals/`, and a fix that changes as little as possible.
