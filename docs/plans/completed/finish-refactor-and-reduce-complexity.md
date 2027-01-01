# Plan: Finish Solution Views Refactor and Reduce Builder Complexity

## Overview
We finish the refactoring of `generate_solution_views()` (#2) and remove the last `# noqa: C901` in generators,
then reduce the cyclomatic complexity of three C901 functions in builders/ (`assign_domains`, `assign_subdomains`,
`build_systems`). The goal is to remove all remaining `# noqa: C901` in the codebase.

## Validation Commands
- `python -m pytest tests/ -v --tb=short --cov=archi2likec4 --cov-fail-under=85`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`

---

### Task 1: Finish generate_solution_views dispatcher refactor

Complete the plan `refactor-solution-views.md`: `generate_solution_views()` (views.py:532) still has
`# noqa: C901`. The helpers `_generate_functional_view`, `_generate_integration_view`, `_generate_deployment_view`
are already extracted, but the main function (~150 lines) contains inline logic that needs to be delegated.

- [x] In `archi2likec4/generators/views.py`: extract the precompute block (lines ~559-581: deploy_targets, sys_ids, rel_lookup, by_solution) into `_prepare_view_context()` → returns a dataclass/NamedTuple with the prepared data
- [x] Simplify the loop `for solution_slug, views in ...` so that dispatch by `sv.view_type` is the only branch
- [x] Remove `# noqa: C901` from `generate_solution_views`
- [x] Check: `ruff check archi2likec4/generators/views.py` gives zero C901
- [x] Fix the failing test `TestGenerateFunctionalView::test_empty_paths_returns_empty` in `tests/test_generators.py`
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 2: Extract phases from assign_domains

`assign_domains()` in `archi2likec4/builders/domains.py:18` (~130 lines) contains 4 sequential passes:
overrides, hit-based, promote_children, extra_patterns. Each pass becomes a separate function.

- [x] In `archi2likec4/builders/domains.py`: extract `_apply_domain_overrides(systems, domain_overrides, id_to_domains)` (pass 1)
- [x] Extract `_assign_by_view_membership(systems, id_to_domains)` (pass 2, hit counting)
- [x] Extract `_promote_children_domains(domain_systems, promote_children)` (pass 3)
- [x] Extract `_apply_extra_patterns(domain_systems, unassigned, extra_domain_patterns)` (pass 4)
- [x] Remove `# noqa: C901` from `assign_domains`
- [x] Add/update tests for each extracted function in `tests/test_builders.py`
- [x] Mark completed

---

### Task 3: Extract phases from assign_subdomains

`assign_subdomains()` in `archi2likec4/builders/domains.py:113` (~180 lines) performs multi-phase subdomain
resolution with a majority-vote fallback. Split it into phases.

- [x] In `archi2likec4/builders/domains.py`: extract `_build_subdomain_lookup(parsed_subdomains, domain_systems)` (builds the lookup tables)
- [x] Extract `_assign_subdomain_by_folder(systems, subdomain_lookup)` (direct assignment by folder membership)
- [x] Extract `_assign_subdomain_by_majority_vote(unassigned, integrations, subdomain_lookup)` (majority-vote fallback)
- [x] Remove `# noqa: C901` from `assign_subdomains`
- [x] Add/update tests for each extracted function in `tests/test_builders.py`
- [x] Mark completed

---

### Task 4: Extract phases from build_systems

`build_systems()` in `archi2likec4/builders/systems.py:87` (~160 lines) performs a 4-phase construction of systems:
collect, promote, dot-names, attach. Split it into phases.

- [x] In `archi2likec4/builders/systems.py`: extract `_collect_systems(components, filter_fn)` (phase 1, collection and filtering)
- [x] Extract `_promote_subsystems(systems, promote_children)` (phase 2, promotion)
- [x] Extract `_resolve_dot_names(systems)` (phase 3, parsing of the `Parent.Child` notation)
- [x] Remove `# noqa: C901` from `build_systems`
- [x] Add/update tests for each extracted function in `tests/test_builders.py`
- [x] Mark completed

---

### Task 5: Verify zero C901 suppressions and cleanup

Final check: not a single `# noqa: C901` in the whole project.

- [x] Run `grep -r 'noqa: C901' archi2likec4/`: it must return 0 results
- [x] `ruff check archi2likec4/`: 0 warnings
- [x] Make sure that coverage is ≥ 85%
- [x] Update `docs/plans/refactor-solution-views.md`: mark all tasks as done, move it to `docs/plans/completed/`
- [x] Commit: `refactor: eliminate all C901 suppressions in builders and generators (#2)`
- [x] Add/update tests for the above changes (verification-only task, no new tests needed)
- [x] Mark completed
