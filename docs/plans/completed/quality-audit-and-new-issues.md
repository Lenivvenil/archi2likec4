# Plan: Final Quality Audit and New Issue Discovery

## Overview
A final run of all quality tools after the open issues are closed. The goal is to find new
problems that the previous audit missed and record them as GitHub issues for
the next iteration. Result: an up-to-date backlog with priorities.

## Validation Commands
- `python -m pytest tests/ -v --tb=short --cov=archi2likec4 --cov-fail-under=85`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`
- `pip-audit`
- `bandit -r archi2likec4/ -ll`

---

### Task 1: Run static analysis and collect findings

A full run of all static analyzers. We collect the results.

- [x] Run `mypy archi2likec4/ --ignore-missing-imports --strict` and record all new type errors
- [x] Run `ruff check archi2likec4/ tests/ --select=ALL --ignore=D,ANN,ERA,FBT,S101`, an extended rule set for finding hidden problems
- [x] Run `bandit -r archi2likec4/ -ll -f json > /tmp/bandit_report.json` for security issues
- [x] Run `pip-audit` for known CVEs in dependencies
- [x] Run `vulture archi2likec4/` (if installed) for dead code
- [x] Write all findings to `docs/plans/quality-audit-findings.md` (a temporary file for analysis)
- [x] Add/update tests for the above changes (audit-only task, no code changes)
- [x] Mark completed

---

### Task 2: Assess test quality and coverage gaps

We look at what is not covered by tests and where the tests are unreliable.

- [x] Run `pytest --cov=archi2likec4 --cov-report=html`, open the report, find modules with coverage < 80%
- [x] Check `tests/test_web.py`: are all 10 POST routes and edge cases covered (missing form data, invalid redirect)
- [x] Check `tests/test_config.py`: are all the new fields added during the refactoring covered
- [x] Check `tests/test_pipeline_e2e.py`: is there a test with the `deployment_env` config
- [x] Find `# type: ignore` and `# noqa` in the tests: each such case is a potential problem
- [x] Write the gaps to `docs/plans/quality-audit-findings.md`
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 3: Manual code review — architecture and API surface

Manual review of the key modules to find architectural problems.

- [x] `archi2likec4/pipeline.py`: check that all public functions have complete type annotations; there is no global state; all parameters of `convert()` are documented
- [x] `archi2likec4/parsers.py`: check the handling of all XML edge cases (empty tags, missing attributes, unicode in name)
- [x] `archi2likec4/web.py`: check all HTTP responses: correct status codes; no leaks of file system paths in errors
- [x] `archi2likec4/builders/`: check that all builder functions are deterministic (the same input → the same output)
- [x] `archi2likec4/models.py`: check that all dataclass fields have types; there are no mutable defaults
- [x] Write the findings to `docs/plans/quality-audit-findings.md`
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 4: File new GitHub issues from findings

We record the new problems as GitHub issues with the right labels and priorities.

- [x] Read `docs/plans/quality-audit-findings.md`
- [x] For each finding: determine the priority (CRITICAL/HIGH/MEDIUM/LOW) and category (security, architecture, code-quality, tech-debt, test-quality)
- [x] Create a GitHub issue via `gh issue create` for each finding with the fields: title `[PRIORITY] short title`, body with the sections `## Problem`, `## Solution`, `## Files`, `## Effort`, matching labels
- [x] Make sure that there are no duplicates of already open issues
- [x] Close or update outdated issues if the picture has changed
- [x] Delete the temporary file `docs/plans/quality-audit-findings.md`
- [x] Mark completed

---

### Task 5: Update MEMORY.md and project documentation

We synchronize the project state with the documentation.

- [x] Update `/Users/<user>/.claude/projects/-Users-<user>-Projects-archi2likec4/memory/MEMORY.md`: the "GitHub Issues — Open" section with the current list
- [x] Update the "Current State" section in MEMORY.md: the new number of tests and coverage
- [x] If `CLAUDE.md` is outdated (new files, changed signatures), update the Key Files table
- [x] Run the final `pytest --cov-fail-under=85` and make sure that the coverage gate passes
- [x] Commit all pending documentation changes: `docs: update project state and issue backlog`
- [x] Add/update tests for the above changes (docs-only task, no code changes)
- [x] Mark completed
