# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-02

### Added

Initial public release.

- `SKILL.md` entry point with trigger conditions, hard limits and a seven-step
  workflow routed through nine `references/` documents.
- Behavioural rules: default safe profile (~300 lines, ~5 files, one change per
  PR), scored issue rubric with hard vetoes, duplicate and claim checks before
  code, human gates on public actions, honest disclosure with project-mandated
  marks winning over user preferences, prompt-injection resistance, abstention
  rules.
- Read-only helper scripts (Python 3.8+, standard library only):
  `discover_policies.py`, `find_duplicates.py`, `scope_audit.py` — with 39 unit
  tests.
- `evals/` behavioural regression suite: 13 scenarios with PASS/FAIL criteria and
  recorded results.
- `PRINCIPLES.md` design-intent document.
- Community files: `CONTRIBUTING.md`, `SECURITY.md`, issue templates.
- CI workflow validating frontmatter, script tests and skills CLI discovery.
