# Plan: Split generate_solution_views into Per-Type Functions

## Overview
We split the monolithic function `generate_solution_views()` in `generators/views.py` (384 lines,
`# noqa: C901`) into three specialized functions and a shared resolver. Each function is responsible
for one view type: functional, integration, deployment. We remove `# noqa: C901`.

## Validation Commands
- `python -m pytest tests/ -v --tb=short --cov=archi2likec4 --cov-fail-under=85`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`

---

### Task 1: Extract shared element resolution logic

The duplicated archi_id → c4_path resolution logic is used in three branches. We move it to a helper.

- [x] In `archi2likec4/generators/views.py`: create the function `_resolve_elements(element_archi_ids, archi_to_c4, promoted_archi_to_c4, tech_archi_to_c4, entity_archi_ids, view_type) -> tuple[list[str], list[str]]`. The first list is the resolved c4_paths, the second is the unresolved archi_ids
- [x] The function must replace the duplicated resolution block (~lines 211-261) in the three `if view_type ==` branches
- [x] The signature must be fully typed (`dict[str, str]`, `dict[str, list[str]] | None`, `set[str] | None`)
- [x] Add/update tests for the above changes (unit test for `_resolve_elements` in `tests/test_generators.py`)
- [x] Mark completed

---

### Task 2: Extract _generate_deployment_view()

We move deployment view generation to a separate function.

- [x] In `archi2likec4/generators/views.py`: create `_generate_deployment_view(view, resolved_elements, deployment_map, tech_archi_to_c4, deployment_env) -> tuple[str, int, int]`, which returns (file_content, unresolved_count, total_elements)
- [x] Move the logic from `generate_solution_views` for `view_type == 'deployment'` (~lines 444-502) to this function
- [x] Use `_resolve_elements()` from Task 1 for resolution
- [x] Make sure that the ancestor dedup logic for infra paths and the `{deployment_env}.{ip}.**` logic are moved correctly
- [x] Add/update tests for the above changes (unit test for `_generate_deployment_view` in `tests/test_generators.py`)
- [x] Mark completed

---

### Task 3: Extract _generate_functional_view() and _generate_integration_view()

We move out functional and integration view generation.

- [x] In `archi2likec4/generators/views.py`: create `_generate_functional_view(view, resolved_elements, sys_domain, sys_subdomain) -> tuple[str, int, int]`
- [x] Move the functional view logic (~lines 282-337) using `_resolve_elements()` from Task 1
- [x] In `archi2likec4/generators/views.py`: create `_generate_integration_view(view, resolved_elements, entity_archi_ids, relationships, archi_to_c4, promoted_archi_to_c4, sys_domain, sys_subdomain) -> tuple[str, int, int]`
- [x] Move the integration view logic (~lines 339-442) including the orphan removal and entity cap logic
- [x] Add/update tests for the above changes (unit tests for both functions in `tests/test_generators.py`)
- [x] Mark completed

---

### Task 4: Refactor generate_solution_views() to dispatcher and cleanup

The main function becomes a dispatcher, we remove C901.

- [x] In `archi2likec4/generators/views.py`: rewrite `generate_solution_views()` as a thin dispatcher: iterate over `solution_views`, call the right `_generate_*_view()` function
- [x] Remove `# noqa: C901` from the function line
- [x] Remove the unreachable `else` block (if there was one)
- [x] The final size of `generate_solution_views()` must be ≤ 60 lines
- [x] `ruff check` without C901 warnings
- [x] Commit: `refactor: split generate_solution_views into per-type functions, remove C901 noqa (#2)`
- [x] Add/update tests for the above changes (integration test via `tests/test_pipeline_e2e.py`)
- [x] Mark completed
