# Plan: Full Project Refactoring and Maturity Uplift

## Overview
The project has accumulated technical debt: bloated modules (builders 1258, generators 1208, web 1081 lines), a duplicate i18n system in web.py, outdated documentation and a minimal linter ruleset. The goal is to split the fat modules into packages, unify i18n, tighten linting/typing, close the gaps in tests, bring the documentation up to date and remove junk files.

## Validation Commands
- `python -m pytest tests/ -x -q`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`

---

### Task 1: Foundation — Public API Extract, Linting Uplift, Coverage Gate
Prepare the foundation: move `_flatten_deployment_nodes` to the public API, extend the ruff ruleset, tighten mypy, add a coverage gate.
- [x] Read `archi2likec4/utils.py` and add the public function `flatten_deployment_nodes(nodes: list[DeploymentNode]) -> list[DeploymentNode]`: copy the implementation from `archi2likec4/builders.py` (lines ~1108–1114), add the import of `DeploymentNode` from `.models`
- [x] In `archi2likec4/builders.py`: add `flatten_deployment_nodes` to `from .utils import ...`; replace the body of `_flatten_deployment_nodes` with `_flatten_deployment_nodes = flatten_deployment_nodes` (backward compat alias); update the direct call sites inside builders.py to `flatten_deployment_nodes`
- [x] In `archi2likec4/pipeline.py` (~line 287): replace `from .builders import _flatten_deployment_nodes` with `from .utils import flatten_deployment_nodes`; update `_flatten_deployment_nodes(...)` → `flatten_deployment_nodes(...)`
- [x] In `archi2likec4/audit_data.py` (~line 320): replace `from .builders import _flatten_deployment_nodes` with `from .utils import flatten_deployment_nodes`; update the call site
- [x] In `stats.py` (~line 22): update `from archi2likec4.builders import _flatten_deployment_nodes` → `from archi2likec4.utils import flatten_deployment_nodes`; update the call site (~line 428)
- [x] In `pyproject.toml`, section `[tool.ruff.lint]`: change `select = ["E", "F", "W", "I"]` to `select = ["E", "F", "W", "I", "B", "UP", "SIM", "C90", "PT"]`
- [x] In `pyproject.toml`: add the section `[tool.ruff.lint.mccabe]` with `max-complexity = 15`
- [x] In `pyproject.toml`, section `[tool.mypy]`: set `disallow_untyped_defs = true`; add `[[tool.mypy.overrides]]` for `module = "archi2likec4.web"` with `disallow_untyped_defs = false` (web.py is refactored in Task 4)
- [x] In `pyproject.toml`, section `[tool.pytest.ini_options]`: add `addopts = "--cov=archi2likec4 --cov-fail-under=80"`; add the sections `[tool.coverage.run]` (`source = ["archi2likec4"]`) and `[tool.coverage.report]` (`show_missing = true`)
- [x] Run `ruff check archi2likec4/ tests/ --fix` for automatic fixes; fix the remaining violations by hand (priority: UP pyupgrade, SIM simplify, PT pytest conventions)
- [x] Add the missing type annotations to all functions in `archi2likec4/pipeline.py` and `archi2likec4/audit_data.py` until mypy passes
- [x] Add/update tests: in `tests/test_utils.py`, add tests for `flatten_deployment_nodes`: empty list, flat list, nested tree (use `archi2likec4.models.DeploymentNode`)
- [x] Mark completed

---

### Task 2: Split builders.py into Package
Split `archi2likec4/builders.py` (1258 lines, 23 functions) into logical submodules. The external API does not change: everything is re-exported through `__init__.py`.
- [x] Read `archi2likec4/builders.py` in full; define the function groups: systems, domains, integrations, deployment, data
- [x] Create the directory `archi2likec4/builders/` and the file `archi2likec4/builders/__init__.py` that re-exports the whole public API: `BuildResult`, `build_systems`, `assign_domains`, `build_integrations`, `build_deployment`, `build_data_entities`, `build_data_access`, `datastore_entity_links`, `assign_subdomains`, `apply_domain_prefix`; also re-export `_flatten_deployment_nodes` (backward compat alias → `flatten_deployment_nodes` from utils)
- [x] Create `archi2likec4/builders/systems.py` and move: `build_systems`, `_resolve_app_services`, `attach_functions`, `attach_interfaces`, `_classify_interface`, `_attach_subsystems`, `_assign_tags`, `_make_unique_id`, `_extract_url`; write all the necessary imports from models, utils
- [x] Create `archi2likec4/builders/domains.py` and move: `assign_domains`, `assign_subdomains`, `apply_domain_prefix`, `_match_extra_domain`; write the imports
- [x] Create `archi2likec4/builders/integrations.py` and move: `build_integrations`, `_dedup_integrations`; write the imports
- [x] Create `archi2likec4/builders/deployment.py` and move: `build_deployment`, `_build_deployment_path_index`, `_build_comp_c4_path`, `_build_comp_index`, `enrich_deployment_from_visual_nesting`, `build_tech_archi_to_c4_map`; write the imports
- [x] Create `archi2likec4/builders/data.py` and move: `build_data_entities`, `build_data_access`, `datastore_entity_links`, `_is_db_software`; write the imports
- [x] Move the `BuildResult` NamedTuple to `archi2likec4/builders/__init__.py` or to a separate `archi2likec4/builders/_result.py` (import it in __init__)
- [x] Delete the original `archi2likec4/builders.py`
- [x] Add/update tests: run `tests/test_builders.py` and make sure that all tests pass without changes (the re-export must ensure full compatibility); fix anything that broke
- [x] Mark completed

---

### Task 3: Split generators.py into Package
Split `archi2likec4/generators.py` (1208 lines, 21 functions) into logical submodules by analogy with Task 2.
- [x] Read `archi2likec4/generators.py` in full; define the function groups
- [x] Create the `archi2likec4/generators/` package with an `__init__.py` that re-exports the whole public API: `generate_specification`, `generate_domain_files`, `generate_subdomain_content`, `generate_system_detail`, `generate_relationships`, `generate_landscape_view`, `generate_functional_views`, `generate_integration_views`, `generate_solution_views`, `generate_deployment_views`, `generate_audit_markdown`, `generate_data_entities`
- [x] Create `archi2likec4/generators/spec.py` and move: `generate_specification`, `_kind_block`, `_rel_block`
- [x] Create `archi2likec4/generators/domains.py` and move: `generate_domain_files`, `generate_subdomain_content`, `_domain_header`, `_system_element`
- [x] Create `archi2likec4/generators/systems.py` and move: `generate_system_detail`, `_interface_section`, `_function_section`, `_render_system`
- [x] Create `archi2likec4/generators/relationships.py` and move: `generate_relationships`
- [x] Create `archi2likec4/generators/views.py` and move: `generate_landscape_view`, `generate_functional_views`, `generate_integration_views`, `generate_solution_views`, `generate_deployment_views`
- [x] Create `archi2likec4/generators/audit.py` and move: `generate_audit_markdown`, `_incident_block`, `_build_persistence_map`
- [x] Create `archi2likec4/generators/entities.py` and move: `generate_data_entities`, `_entity_block`
- [x] Delete the original `archi2likec4/generators.py`
- [x] Add/update tests: run `tests/test_generators.py` and make sure that all tests pass without changes; fix anything that broke
- [x] Mark completed

---

### Task 4: Web UI Detangle — Extract Templates, Unify i18n
Lighten `archi2likec4/web.py` (1081 lines): move the inline HTML templates to files, merge `_UI_STRINGS` in web.py with `i18n.py`.
- [x] Read `archi2likec4/web.py` in full; find all template string constants (`_DASHBOARD_TEMPLATE`, `_DETAIL_TEMPLATE`, `_REMEDIATIONS_TEMPLATE`, `_HIERARCHY_TEMPLATE`, `_BASE_CSS`, `_THEME_JS`) and the dict `_UI_STRINGS`
- [x] Create the directory `archi2likec4/templates/`
- [x] Create `archi2likec4/templates/base.html` with the shared layout: move the CSS from `_BASE_CSS` and the JS from `_THEME_JS`; use Jinja2 blocks (`{% block title %}`, `{% block content %}`)
- [x] Create `archi2likec4/templates/dashboard.html` from `_DASHBOARD_TEMPLATE`, inheriting base.html via `{% extends "base.html" %}`
- [x] Create `archi2likec4/templates/detail.html` from `_DETAIL_TEMPLATE`
- [x] Create `archi2likec4/templates/remediations.html` from `_REMEDIATIONS_TEMPLATE`
- [x] Create `archi2likec4/templates/hierarchy.html` from `_HIERARCHY_TEMPLATE`
- [x] Read `archi2likec4/i18n.py`; add `WEB_MESSAGES: dict[str, dict[str, str]]` to it: move the contents of `_UI_STRINGS` from web.py; add the public function `get_web_msg(key: str, lang: str) -> str`
- [x] Update `archi2likec4/web.py`: remove `_UI_STRINGS` and all template strings; load templates via Flask `render_template()`; i18n via `from .i18n import get_web_msg`; create the Flask app with `template_folder=Path(__file__).parent / "templates"`; target size ≤ 400 lines
- [x] Update `pyproject.toml`: in `[tool.setuptools.packages.find]`, add `package_data = {"archi2likec4" = ["templates/*.html"]}` (or the section `[tool.setuptools.package-data]`)
- [x] Add/update tests: run `tests/test_web.py` and adapt it if the way the Flask app is created has changed; make sure that all tests are green
- [x] Mark completed

---

### Task 5: Test Completeness — Gap Fill and Mock Cleanup
Close the gaps in test coverage: `models.py` (0 direct tests), `federation.py` (0 tests), `pipeline._validate` (not tested). Put `MockConfig`/`MockBuilt` in order.
- [x] Read `archi2likec4/models.py` in full; create `tests/test_models.py` with tests: construction of all dataclasses, defaults, edge cases for NS constants, `TRANSLIT_MAP`, `RESERVED_WORDS`, `METADATA_MAPPING`
- [x] Read `archi2likec4/federation.py` (39 lines); if `tests/test_federate.py` already exists, extend it, otherwise create it; add tests for `generate_federate_script()` and `generate_registry()`
- [x] Read `archi2likec4/pipeline.py`, find the function `_validate()`; extend `tests/test_pipeline_e2e.py` with tests for `_validate()`: checks for QA gate violations, strict mode abort, verbose logging paths
- [x] Read `tests/helpers.py`; update `MockConfig`: add all `ConvertConfig` fields with defaults: `language="ru"`, `subdomain_overrides={}`, `strict=False`, `verbose=False`, `dry_run=False`, all quality gate fields (read `archi2likec4/config.py` for the full list of fields)
- [x] Update `MockBuilt` in `tests/helpers.py`: make sure that all `BuildResult` fields are covered by defaults (read `archi2likec4/builders/__init__.py` after Task 2)
- [x] Find ad-hoc patching in the tests (for example `config.language = 'en'` in `test_i18n.py`) and replace it with `MockConfig(language='en')`
- [x] In `pyproject.toml`, raise the coverage gate: change `--cov-fail-under=80` → `--cov-fail-under=85`
- [x] Add/update tests: run the whole suite and make sure that coverage is ≥ 85%; if not, add tests for the uncovered paths
- [x] Mark completed

---

### Task 6: Cleanup, Documentation, Git Hygiene, and Roadmap
Final cleanup: remove junk, move the diagnostic scripts, bring the documentation up to date, create a roadmap, release version 1.1.0.
- [x] Delete `convert.py` (6 lines, duplicates the console_scripts entrypoint `archi2likec4 = "archi2likec4.pipeline:main"`)
- [x] Create the directory `tools/`; move `diag_dupes.py`, `diag_orphan_subsystems.py`, `diag_targets.py`, `diag_views.py`, `stats.py` there; in each one, change `sys.path.insert(...)` to a proper package import
- [x] Remove `NOTES.md` from git tracking: `git rm NOTES.md`; add `NOTES.md` to `.gitignore`
- [x] Git cleanup: delete the local branch `fix/p1-release-blockers` (already merged into main): `git branch -d fix/p1-release-blockers`; check the branch `v2-backlog` for useful changes, then delete it: `git branch -d v2-backlog`
- [x] Delete outdated build artifacts: `rm -rf build/ output_backup/ output_before_promote/` (if they exist)
- [x] Update `README.md`: correct the test counter, add a description of the new package structure `builders/` and `generators/` to the architecture section
- [x] Update `CONTRIBUTING.md`: add a description of `builders/`, `generators/`, `templates/`, `audit_data.py`, `i18n.py` to the code structure
- [x] Update `CHANGELOG.md`: add the section `## [Unreleased]` with a description of the refactoring (module split, lint uplift, template extraction, test gap fill)
- [x] Update `.archi2likec4.example.yaml`: replace bank-specific names (SystemA, SystemA_PLT, SystemB, SystemC, SystemD) with generic ones (crm, erp, payment_gateway, core_banking)
- [x] In `pyproject.toml` and `archi2likec4/__init__.py`: bump version `1.0.0` → `1.1.0`
- [x] Create `docs/ROADMAP.md` with the sections: PyPI publish workflow, Pydantic config validation, plugin architecture, JSON/YAML output, CI auto-generation, Web UI SSE/diff/dark-theme
- [x] Add/update tests: make sure that moving the diag scripts did not break imports; run `tests/test_cli.py`, which must be green
- [x] Mark completed
