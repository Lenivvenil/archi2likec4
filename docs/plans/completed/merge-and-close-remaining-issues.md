# Plan: Merge Review Branch and Close Remaining Issues

## Overview
The branch `review-closed-issues` contains fixes for 9 of 12 open issues (#2, #3, #4, #14, #19, #27, #28, #29, #34).
We need to merge the branch into main, close the resolved issues and fix the remaining problems: PLR0913 (12 functions with too many parameters) and stale type: ignore.

## Validation Commands
- `python -m pytest tests/ -v --tb=short --cov --cov-fail-under=85`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`

### Task 1: Merge review-closed-issues and close resolved issues
Merge the branch review-closed-issues into main and close all issues that were resolved in this branch.
- [x] Merge branch `review-closed-issues` into `main`
- [x] Close issue #2 (generate_solution_views split) with reference to commit
- [x] Close issue #3 (BuildResult diagnostics extraction) with reference to commit
- [x] Close issue #4 (BuildResult pass-through fields) with reference to commit
- [x] Close issue #14 (hardcoded 'prod') with reference to commit
- [x] Close issue #28 (mypy ignore_missing_imports scoped) with reference to commit
- [x] Close issue #29 (spec.py hardcoded colors/shapes/tags) with reference to commit
- [x] Close issue #34 (audit.py untyped-call) with reference to commit
- [x] Close issue #19 (Russian regex — partially fixed, patterns in config.py) with note explaining current state
- [x] Close issue #27 (C901 — as designed, 6 modules with documented justification) with note
- [x] Run validation commands to confirm main is green
- [x] Mark completed

### Task 2: Introduce ViewContext dataclass to reduce PLR0913 in views.py
Create a context object for passing shared parameters to the view generation functions, reducing the number of parameters from 6-13 to 2-4.
- [x] In `archi2likec4/generators/views.py`: create `ViewContext` dataclass grouping common parameters (config, systems, integrations, archi_to_c4, sys_domain, domain_systems, iface_c4_path, etc.)
- [x] Refactor `generate_solution_views()` to accept `ViewContext` instead of 10 individual params
- [x] Refactor `_dispatch_view()` to accept `ViewContext` instead of 13 params
- [x] Refactor `_generate_integration_view()` to accept `ViewContext` instead of 13 params
- [x] Refactor `_generate_system_view()` to accept `ViewContext` instead of 11 params
- [x] Refactor `_generate_domain_view()`, `_generate_functional_view()`, `_generate_deployment_view()` similarly
- [x] Update callers in `archi2likec4/pipeline.py` (`_generate()` function) to construct and pass `ViewContext`
- [x] Add/update tests for the above changes
- [x] Run validation commands — confirm zero PLR0913 violations in views.py
- [x] Mark completed

### Task 3: Introduce BuildContext to reduce PLR0913 in builders and pipeline
Create a context object for the builder functions and _generate() to fix the remaining PLR0913 violations.
- [x] In `archi2likec4/builders/systems.py`: create `SystemBuildConfig` dataclass to reduce params in `build_systems()` and `_attach_subsystems()`
- [x] In `archi2likec4/builders/deployment.py`: create `DeploymentMappingContext` to reduce params in `build_deployment_map()` (currently 6)
- [x] In `archi2likec4/pipeline.py`: create `SolutionViewInfo` to reduce params in `_generate()`
- [x] In `archi2likec4/generators/views.py`: `_resolve_elements()` already uses ViewContext (3 params, fixed in Task 2)
- [x] Add/update tests for the above changes
- [x] Run `ruff check archi2likec4/ --select PLR0913` — confirm zero violations
- [x] Mark completed

### Task 4: Fix stale type: ignore and bare except
Fix the stale type: ignore comments and bare except in config.py and audit_data.py (issue #33).
- [x] In `archi2likec4/config.py`: audit all `type: ignore` comments — remove stale ones, narrow remaining to specific error codes
- [x] In `archi2likec4/audit_data.py`: audit all `type: ignore` comments — remove stale ones
- [x] In `archi2likec4/audit_data.py`: replace bare `except:` with specific exception types (none found — no bare except in current code)
- [x] Run `mypy archi2likec4/ --ignore-missing-imports` — confirm no regressions
- [x] Add/update tests if behavior changes (no behavior changes, existing tests pass)
- [x] Close issue #33 with reference to commit
- [x] Mark completed

### Task 5: Update pygments and close CVE issue
Update pygments to fix CVE-2026-4539 (issue #36).
- [x] Check current pygments version in dev dependencies
- [x] Update pygments to latest patched version in pyproject.toml or requirements
- [x] Run validation commands to confirm no regressions
- [x] Close issue #36 with reference to commit
- [x] Mark completed
