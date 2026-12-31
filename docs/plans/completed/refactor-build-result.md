# Plan: Refactor BuildResult — Extract Diagnostics and Remove Pass-Through Fields

## Overview
We fix two architectural HIGH issues: #3 (a 22-field NamedTuple with mixed data types)
and #4 (pass-through fields from ParseResult in BuildResult). After the refactoring, BuildResult contains
only what the build phase produced, and diagnostics are moved to the `BuildDiagnostics` dataclass.

## Validation Commands
- `python -m pytest tests/ -v --tb=short --cov=archi2likec4 --cov-fail-under=85`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`

---

### Task 1: Add BuildDiagnostics dataclass (#3)

We extract the diagnostic counters into a separate dataclass and add it as one field of BuildResult.
BuildResult shrinks from 22 to 20 fields.

- [x] In `archi2likec4/builders/_result.py`: add `@dataclass(frozen=True) class BuildDiagnostics` with the fields `orphan_fns: int`, `intg_skipped: int`, `intg_total_eligible: int`
- [x] In `archi2likec4/builders/_result.py`: replace the three fields `orphan_fns`, `intg_skipped`, `intg_total_eligible` in `BuildResult` with one field `diagnostics: BuildDiagnostics`
- [x] In `archi2likec4/pipeline.py`: in the BuildResult constructor (~L325-348), replace the three separate values with `BuildDiagnostics(orphan_fns=..., intg_skipped=..., intg_total_eligible=...)`
- [x] In `archi2likec4/audit_data.py`: replace `built.orphan_fns` → `built.diagnostics.orphan_fns`, `built.intg_skipped` → `built.diagnostics.intg_skipped`, `built.intg_total_eligible` → `built.diagnostics.intg_total_eligible`
- [x] In `tests/helpers.py`: update `MockBuilt`: remove the three fields, add `diagnostics=BuildDiagnostics(orphan_fns=0, intg_skipped=0, intg_total_eligible=0)`
- [x] Commit: `refactor: extract BuildDiagnostics from BuildResult (#3)`
- [x] Add/update tests for the above changes (`tests/test_audit_data.py`: make sure that the tests use `built.diagnostics.*`)
- [x] Mark completed

---

### Task 2: Remove pass-through fields from BuildResult (#4)

We remove `solution_views`, `relationships`, `domains_info` from BuildResult. They belong to ParseResult.
ParseResult is passed directly to the generate-phase functions.

- [x] In `archi2likec4/builders/_result.py`: remove the fields `solution_views`, `relationships`, `domains_info` from the `BuildResult` NamedTuple (from 20 to 17 fields)
- [x] In `archi2likec4/pipeline.py`, function `_build()`: remove the lines `parsed.solution_views -> BuildResult.solution_views` and the similar ones for `relationships`, `domains_info` from the BuildResult constructor
- [x] In `archi2likec4/pipeline.py`, function `_generate()`: add the parameter `domains_info: list[DomainInfo]`; replace the reference `built.domains_info` → `domains_info`. `solution_views` and `relationships` are not passed to `_generate()`. They are used only in `convert()` and `web.py`, where they are now taken from `parsed.*`
- [x] In `archi2likec4/pipeline.py`, function `convert()`: when calling `_generate(...)`, pass `parsed.domains_info`; `generate_solution_views()` now uses `parsed.solution_views` and `parsed.relationships`
- [x] In `tests/helpers.py`: remove `solution_views`, `relationships`, `domains_info` from `MockBuilt`
- [x] Commit: `refactor: remove pass-through fields from BuildResult (#4)`
- [x] Add/update tests for the above changes (the e2e test in `tests/test_pipeline_e2e.py` must pass)
- [x] Mark completed
