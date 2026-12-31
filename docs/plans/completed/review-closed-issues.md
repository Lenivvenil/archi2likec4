# Plan: Review Closed Issues

## Overview
We check that all 22 closed issues are really fixed in the code and not just closed.
For each issue: read the description, find the relevant code, make sure that the fix is there, check that tests exist.
If the fix is missing or incomplete, we create a new issue with the `regression` label.

## Validation Commands
- `python -m pytest tests/ -v --tb=short --cov=archi2likec4 --cov-fail-under=85`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`

---

### Task 1: Verify CRITICAL and HIGH fixes (#1, #6, #7)

We check the three most important closed issues, CRITICAL and HIGH priority.

- [x] Issue #1 (private functions between builder submodules): check in `archi2likec4/builders/` that there is no direct import of `_` functions between submodules; all public ones go through `__init__.py`
- [x] Issue #6 (bank-specific defaults in config.py and models.py): check that `_DEFAULT_DOMAIN_RENAMES`, `_DEFAULT_EXTRA_DOMAIN_PATTERNS`, `_DEFAULT_PROMOTE_CHILDREN` are marked as bank-specific or moved out of the default configuration
- [x] Issue #7 (XXE via xml.etree.ElementTree): check `archi2likec4/parsers.py`: all `ET.parse()` are replaced with `defusedxml`; check in `pyproject.toml` that `defusedxml` is in the dependencies
- [x] For each one: find the matching test in `tests/` that covers it
- [x] If the fix is missing, run `gh issue create` with the `regression` label
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 2: Verify MEDIUM security and validation fixes (#15, #18, #21)

We check security: XSS, input validation.

- [x] Issue #21 (XSS in web.py): check `archi2likec4/web.py`: all places where `domain` is inserted into HTML responses use `html.escape()`
- [x] Issue #18 (empty archi_id): check `archi2likec4/parsers.py`: after `.get('id', '')` there is a check for an empty string with `logger.warning` and skip; checks added for `parse_technology_elements` and `parse_location_elements` (regression fix)
- [x] Issue #15 (no c4_id validation): check that c4_id goes through validation before interpolation into `.c4` syntax (invalid characters, empty string)
- [x] Find tests for each case in `tests/test_web.py`, `tests/test_parsers.py`
- [x] If the fix is missing, run `gh issue create` with the `regression` label
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 3: Verify MEDIUM parsers and error handling fixes (#16, #17, #22)

We check error handling in parsers and pipeline.

- [x] Issue #16 (inconsistent XML handling): check `archi2likec4/parsers.py`: all `ET.ParseError` are caught with `logger.warning` and are not propagated raw
- [x] Issue #17 (_detect_special_folder comparison with None): check that `is None` / `is not None` is used, not `== None`
- [x] Issue #22 (_load_data does not catch ParseError): check `archi2likec4/pipeline.py`: `_load_data()` catches `ParseError` along with `ConfigError`
- [x] Find tests in `tests/test_parsers.py`, `tests/test_pipeline_e2e.py`
- [x] If the fix is missing, run `gh issue create` with the `regression` label
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 4: Verify MEDIUM refactoring fixes (#9, #10, #11, #12, #13)

We check the refactorings: side effects, code duplication, exception hierarchy.

- [x] Issue #9 (validate phase with side effects): check `archi2likec4/pipeline.py`: `_validate()` does not write files and does not mutate `built`
- [x] Issue #10 (config is mutated in-place): check `archi2likec4/pipeline.py`: `convert()` makes a copy of config or config is immutable
- [x] Issue #11 (no BuildError/GenerateError): check `archi2likec4/exceptions.py`: whether `BuildError` and `GenerateError` are in the hierarchy
- [x] Issue #12 (truncate duplication): check `archi2likec4/generators/_common.py`: there is a `truncate_desc()` helper used by all generators
- [x] Issue #13 (metadata duplication): check `archi2likec4/generators/_common.py`: there is a `render_metadata()` helper
- [x] If the fix is missing, run `gh issue create` with the `regression` label
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 5: Verify MEDIUM test and models fixes (#20, #23, #24)

We check tests and i18n.

- [x] Issue #20 (private constants of models.py in utils.py): check `archi2likec4/utils.py`: no imports of `_` constants from `models.py`; if constants are needed, they are public
- [x] Issue #23 (i18n fallback is inconsistent): check `archi2likec4/i18n.py`: `get_qa10_issue()` has a fallback to `'ru'` like the other functions
- [x] Issue #24 (MockConfig is incomplete): check `tests/helpers.py`: `MockConfig` contains all fields from `ConvertConfig` including `audit_suppress`, `audit_suppress_incidents`, `promote_warn_threshold`, `standard_keys`, `deployment_env`, `language`, and `promote_children`
- [x] If the fix is missing, run `gh issue create` with the `regression` label
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 6: Verify LOW fixes (#25, #26, #30, #31, #32)

We check CI, documentation and cleanup.

- [x] Issue #25 (no caching in CI): check `.github/workflows/`: there is `cache: pip` in `actions/setup-python`
- [x] Issue #26 (no security scanning): check `.github/workflows/`: there is a step with `pip-audit` and/or `bandit`
- [x] Issue #30 (dead code, deferred imports): check `archi2likec4/pipeline.py`: no unused imports at the top level; deferred imports (`from . import X` inside functions) are justified
- [x] Issue #31 (inaccuracies in CONTRIBUTING.md): check `CONTRIBUTING.md`: the description of templates matches the real structure; view titles are correct
- [x] Issue #32 (minor CI items): check `.github/workflows/`: no redundant flags; there are explicit `permissions:` blocks
- [x] Add/update tests for the above changes (no code changes needed — verification-only task; added permissions: block to ci.yml)
- [x] Mark completed
