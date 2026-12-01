# Issue Selection Rubric

Pick work deliberately. The goal is a small, verifiable change a maintainer will
want to merge — not the easiest-looking ticket on the board.

## Allowed by default

- Well-scoped bug reports with a clear reproduction.
- Documentation fixes (typos, broken links, unclear steps).
- Test additions or fixes for existing behaviour.
- Issues labelled `good first issue` or `help wanted`.

## Excluded by default

Do not take these unless the user explicitly overrides, in writing, for a specific
issue:

- Security reports or anything touching vulnerability handling.
- Public API changes, design changes, or architectural proposals.
- Licensing, copyright, or legal text.
- Large or ambiguous issues, epics, or "let's discuss" threads.
- Issues already assigned, claimed, or linked to an open PR.
- Anything with a stale or ambiguous claim.
- Dependency bumps, lockfile churn, or CI configuration changes.

## Score every candidate

Score seven dimensions from 0 to 3. Be honest; a high total from optimistic scoring
is worse than a low total.

### Clarity — is the problem statement unambiguous?

- **0** — vague wish, no expected behaviour.
- **1** — a symptom with no reproduction or acceptance criteria.
- **2** — clear problem, some ambiguity about the desired fix.
- **3** — precise: expected vs actual, steps, and a definition of done.

### Scope — does it fit the default budget?

Budget: roughly **300 changed lines, 5 files**, and no changes to CI, dependencies,
lockfiles, or licensing.

- **0** — far beyond budget, or requires CI/deps/licence edits.
- **1** — likely larger than budget.
- **2** — borderline; may exceed with tests.
- **3** — comfortably inside budget including tests.

### Reproducibility — can you reproduce or verify it?

- **0** — cannot build, run, or observe the behaviour.
- **1** — reproduction depends on unavailable hardware, data, or services.
- **2** — reproducible with effort; environment setup needed.
- **3** — reproduced locally from the issue's own steps.

### Tests — can a test cover the change?

- **0** — no test strategy exists and none can be added.
- **1** — testing is impractical in this area.
- **2** — a test is possible but awkward (fixtures, flakiness).
- **3** — a focused unit or integration test is straightforward.

### Risk — blast radius

Consider touched files, public API surface, and security-sensitive paths.

- **0** — touches auth, crypto, payments, data deletion, or public API semantics.
- **1** — wide blast radius or shared core code.
- **2** — moderate: one module, some shared helpers.
- **3** — isolated, leaf-level change with obvious containment.

### Claim state — is anyone already on it?

- **0** — assigned, claimed, or has a linked PR.
- **1** — ambiguous or stale claim comment.
- **2** — no claim, but recent related activity.
- **3** — open, unassigned, no claim, no linked PR.

### Maintainer signal — does the project still want it?

- **0** — maintainers declined, closed as wontfix, or no activity for a long time.
- **1** — stale issue with no maintainer engagement.
- **2** — recent community activity, no maintainer comment.
- **3** — labelled, recently triaged, or a maintainer asked for help.

## Decide by threshold

Total is out of **21**.

- **16 or more** — proceed autonomously (subject to the configured mode).
- **10 to 15** — proceed only after the user approves this specific issue.
- **9 or less** — abstain; explain the score and the weakest dimensions.

Two hard vetoes apply **regardless of the total**:

- **Risk = 0** → do not proceed.
- **Claim state = 0** → do not proceed.

A perfect score elsewhere never cancels a veto. Say plainly which veto fired.

## Verify before you commit

Cheap checks that prevent most wasted work:

- The issue is **still open** right now.
- No assignee and no claim comment (see `duplicate-check.md`).
- No linked PR in the timeline or sidebar.
- The repository still accepts contributions (see `policy-discovery.md`).
- The issue matches an allowed type and the default budget.

## Do not optimise for ease

Never choose an issue because it looks quick. A one-line change nobody asked for,
in a file nobody owns, is not a good contribution. Prefer a slightly harder issue
with a clear acceptance criterion and an engaged maintainer.

Report the score to the user in a compact table when you propose an issue, so the
decision is auditable.
