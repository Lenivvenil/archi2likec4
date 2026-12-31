# Plan: Close issue 35 and coverage uplift

## Overview
Close the last open issue #35 (PLR0913, effectively already resolved) and raise test coverage of the modules `parsers.py` (82%) and `pipeline.py` (84%) to ≥90%. Also improve coverage of `builders/systems.py` (87%) and `builders/data.py` (88%). The goal is to bring overall coverage to 93%+.

## Validation Commands
- `python -m pytest tests/ -v --tb=short`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`
- `python -m pytest tests/ --cov=archi2likec4 --cov-report=term --cov-fail-under=92`

### Task 1: Close issue 35 and verify PLR0913 is resolved
Close issue #35 on GitHub. Check that `ruff check --select PLR0913` finds no violations. The only `noqa: PLR0913`, in `views.py:577` on the factory function `build_view_context`, is a deliberate decision (the factory creates a dataclass from raw data).
- [x] Run `ruff check archi2likec4/ --select PLR0913` and confirm zero violations
- [x] Close GitHub issue #35 with comment explaining resolution
- [x] Mark completed

### Task 2: Improve parsers.py test coverage to 90%+
`parsers.py` is at 82% (557 statements, 102 uncovered). The uncovered lines include XML parsing edge cases: empty/missing attributes, nested elements, specific ArchiMate types.
- [x] Read uncovered lines in `archi2likec4/parsers.py` (lines 34-35, 92-114, 151-154, 237-291, 305-326, 366-394, 441-496, 525-555, 592-636, 659-672, 700-732, 767-808)
- [x] Add tests in `tests/test_parsers.py` covering XML edge cases: missing attributes, empty elements, unknown element types
- [x] Add tests for deployment parsing edge cases (lines 767-808)
- [x] Add tests for integration parsing edge cases (lines 592-636)
- [x] Verify `parsers.py` coverage ≥ 90% with `python -m pytest tests/test_parsers*.py --cov=archi2likec4.parsers --cov-report=term`
- [x] Add/update tests for the above changes
- [x] Mark completed

### Task 3: Improve pipeline.py test coverage to 90%+
`pipeline.py` is at 84% (490 statements, 78 uncovered). The uncovered lines are the CLI entry point (`main()`), error handling paths, and file I/O in `_generate()`.
- [x] Read uncovered lines in `archi2likec4/pipeline.py` (lines 137, 201, 238-281, 291-296, 325-326, 387-416, 449-490, 510-578, 624-630, 646-658, 688-749, 919-962)
- [x] Add tests for `_generate()` error paths and edge cases in `tests/test_pipeline.py`
- [x] Add tests for `main()` CLI entry point using mock args and monkeypatch
- [x] Add tests for config validation and error handling paths
- [x] Verify `pipeline.py` coverage ≥ 90% with `python -m pytest tests/test_pipeline*.py --cov=archi2likec4.pipeline --cov-report=term`
- [x] Add/update tests for the above changes
- [x] Mark completed

### Task 4: Improve builders coverage to 90%+
`builders/systems.py` is at 87% (32 uncovered), `builders/data.py` is at 88% (10 uncovered). The uncovered lines are edge cases in system hierarchy building and data entity detection.
- [x] Read uncovered lines in `archi2likec4/builders/systems.py` (lines 40, 70-72, 95-96, 140-141, 317-318, 328, 377, 387-400, 441-470)
- [x] Read uncovered lines in `archi2likec4/builders/data.py` (lines 61-69, 76, 90, 135, 140)
- [x] Add tests for systems.py edge cases: subsystem extraction with missing parents, function attachment with unknown systems
- [x] Add tests for data.py edge cases: dataStore detection fallbacks, missing entity links
- [x] Verify both modules ≥ 90% coverage
- [x] Add/update tests for the above changes
- [x] Mark completed

### Task 5: Verify overall coverage and cleanup
Final check: overall coverage ≥ 92%, all validation commands pass, no stale noqa/type:ignore.
- [x] Run full test suite with coverage: `python -m pytest tests/ --cov=archi2likec4 --cov-report=term --cov-fail-under=92`
- [x] Run `ruff check archi2likec4/ tests/` — confirm zero violations
- [x] Run `mypy archi2likec4/ --ignore-missing-imports` — confirm zero errors
- [x] Verify no stale `noqa` comments (each should still suppress a real violation)
- [x] Add/update tests for the above changes
- [x] Mark completed
