# Plan: April 2026 Codebase Audit

## Overview
A fresh audit of the mature codebase (1027 tests, 96.79% coverage, 0 ruff/mypy errors) found new areas for growth: CI/CD does not block on security findings, test files are overloaded (up to 3237 lines), web.py contains a 377-line function with 15 inline routes, and part of the OSS documentation is missing.

## Validation Commands
- `python -m pytest tests/ -v --tb=short --cov=archi2likec4 --cov-fail-under=85`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`

---

### Task 1: CI/CD Hardening

Strengthen the CI pipeline: make security scans blocking, add Dependabot, set up coverage upload.

- [x] In `.github/workflows/ci.yml`: remove `continue-on-error: true` from the bandit and pip-audit steps. Security findings must block the pipeline
- [x] Create `.github/dependabot.yml` with configuration for pip (weekly schedule, auto-merge patch updates)
- [x] In `.github/workflows/ci.yml`: after the pytest step, add a coverage upload step (codecov/codecov-action or a `--cov-report=xml` artifact)
- [x] In `pyproject.toml`: add `--cov-report=xml:coverage.xml` to the pytest addopts to generate an XML report
- [x] Add/update tests for the above changes (N/A — CI/CD YAML configs, no unit tests applicable)
- [x] Mark completed

---

### Task 2: Fill Test Coverage Gaps

Add tests for uncovered utilities and edge cases to close the gaps up to 98%+.

- [x] In `tests/test_generators.py`: add tests for `truncate_desc()` from `generators/_common.py`: empty string, string longer than _MAX_DESC_LEN, string with newlines, string exactly at the limit
- [x] In `tests/test_generators.py`: add tests for `render_metadata()` from `generators/_common.py`: empty metadata dict, metadata with several fields, metadata with None values
- [x] In `tests/test_builders.py`: add tests for `build_comp_c4_path()` from `builders/_paths.py`: simple path, nested path, path with a promoted parent
- [x] In `tests/test_builders.py`: add tests for `build_deployment_path_index()` from `builders/_paths.py`: empty nodes list, nodes with a nested hierarchy
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 3: Split Large Test Files

Split the 3 largest test files into logical modules to improve navigation and parallel runs.

- [x] Split `tests/test_builders.py` (3237 lines) into: `test_builders_systems.py`, `test_builders_domains.py`, `test_builders_deployment.py`, `test_builders_data.py`, `test_builders_integrations.py`, `test_builders_paths.py`, one per builder module
- [x] Split `tests/test_parsers.py` (1967 lines) into: `test_parsers_components.py`, `test_parsers_relationships.py`, `test_parsers_views.py`, `test_parsers_deployment.py`, by logical blocks of parse functions
- [x] Split `tests/test_generators.py` (1725 lines) into: `test_generators_spec.py`, `test_generators_views.py`, `test_generators_domains.py`, `test_generators_deployment.py`, `test_generators_entities.py`, by generator modules
- [x] Make sure that shared fixtures/helpers are moved to `tests/conftest.py` or stay in `tests/helpers.py`
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 4: Extract Web Routes from create_app()

Split the monolithic `create_app()` (377 lines, 15 route handlers) in `web.py` into logical modules.

- [x] Create `archi2likec4/web_routes.py` (or a Flask Blueprint): move the route handlers out of `create_app()`: dashboard, incident detail, remediations, hierarchy, assign-domain, promote-system, health
- [x] In `archi2likec4/web.py`: keep `create_app()` as a thin orchestrator: app creation, blueprint registration, CSRF middleware, error handlers
- [x] Move the CSRF logic (`_check_csrf`, `_safe_redirect`) to a separate module or keep it in web.py as middleware
- [x] Update `tests/test_web.py`: imports and fixtures must work with the new structure
- [x] In `pyproject.toml`: add a mypy override for `archi2likec4.web_routes` with `disallow_untyped_defs = false` (Flask routes)
- [x] Add/update tests for the above changes (existing tests pass without modification — 56/56)
- [x] Mark completed

---

### Task 5: Hardcoded Values and OSS Documentation

Parameterize the remaining hardcoded values and add OSS documentation.

- [x] In `archi2likec4/builders/systems.py`: replace the hardcoded `'!РАЗБОР'` with `config.trash_folder`, default `'!РАЗБОР'`; add the field `trash_folder: str = '!РАЗБОР'` to `ConvertConfig` (`config.py`)
- [x] In `pyproject.toml`: add upper bounds for dependencies: `defusedxml>=0.7,<1.0`, `flask>=2.3,<4.0`, `pyyaml>=6.0,<7.0`
- [x] Create `SECURITY.md` with a responsible disclosure policy (GitHub Security Advisories)
- [x] In `pyproject.toml`: add the classifiers `Environment :: Console` and `Topic :: Software Development :: Code Generators`
- [x] Add/update tests for the above changes (test for the trash_folder config field + builder behaviour)
- [x] Mark completed
