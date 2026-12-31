# Plan: Open-Source Product Readiness

## Overview

A cycle of improvements to turn archi2likec4 into a full open-source library: a single version via `importlib.metadata`, a public `convert()` API without `sys.exit()`, activation of `ParseError`/`ValidationError` (defined but never raised), moving hardcoded data into `ConvertConfig`, removal of dead code and raising test coverage above 85%.

## Validation Commands
- `ruff check archi2likec4/ tests/`
- `uv run pytest tests/ -v --tb=short`
- `uv run mypy archi2likec4/ --ignore-missing-imports`

---

### Task 1: Version Single Source of Truth + CLI --version

Problem: `pyproject.toml` and `archi2likec4/__init__.py` contain different versions (`version = "..."` and `__version__ = '...'`). The CLI has no `--version` flag. The `web` subcommand is not visible in `--help`.

- [x] `pyproject.toml`: update `version` to the target one (the next semver relative to the current `__version__`)
- [x] `archi2likec4/__init__.py`: replace the hardcoded `__version__ = '...'` with a dynamic read via `importlib.metadata.version('archi2likec4')` with a fallback to the target version
- [x] `archi2likec4/pipeline.py`: add `from . import __version__` at the start of `main()`, add `parser.add_argument('--version', action='version', version=f'%(prog)s {__version__}')`, add an `epilog` describing the `web` subcommand and use `formatter_class=argparse.RawDescriptionHelpFormatter`
- [x] `archi2likec4/__init__.py`: add all public names (including `convert`, `ConvertResult` if not there yet) to `__all__`
- [x] Add/update tests: `tests/test_cli.py`: `test_version_flag` (SystemExit code 0), `test_help_shows_web` (check for 'web' in stdout)
- [x] Mark completed

---

### Task 2: Public Library API — convert() + ConvertResult

Problem: `main()` / `run_pipeline()` calls `sys.exit()` on errors, so it cannot be used as a library. There is no typed return value.

- [x] `archi2likec4/pipeline.py`: add `@dataclass ConvertResult` with the fields `systems_count: int`, `integrations_count: int`, `files_written: int`, `warnings: int`, `output_dir: Path`
- [x] `archi2likec4/pipeline.py`: add the public function `convert(model_root, output_dir='output', *, config=None, config_path=None, dry_run=False) -> ConvertResult`. The function does NOT call `sys.exit()`. On errors it raises `FileNotFoundError`, `ConfigError`, `ParseError`, `ValidationError`. It calls `_parse`, `_build`, `_validate`, and with `dry_run=False` also `_generate` and `_sync_output`
- [x] `archi2likec4/pipeline.py`: make sure that `_generate()` returns `int` (the number of files written), not `None`
- [x] `archi2likec4/pipeline.py`: refactor `main()` into a thin wrapper around `convert()`: `main()` only parses arguments, calls `convert()`, catches exceptions and calls `sys.exit()` with the right code (ValidationError/unexpected → 1, FileNotFoundError/ParseError/ConfigError → 2)
- [x] `archi2likec4/__init__.py`: export `convert` and `ConvertResult`; keep `run_pipeline` as a backward-compat alias for `main`
- [x] Add/update tests: `tests/test_api.py`, a new file: `TestConvertReturnsResult` (success, dry-run, no config), `TestConvertRaisesOnBadInput` (missing root, ValidationError, strict warnings, ConfigError, ParseError)
- [x] Mark completed

---

### Task 3: Activate ParseError and ValidationError

Problem: `ParseError` and `ValidationError` are defined in `archi2likec4/exceptions.py` but are not raised anywhere. In `parsers.py`, 10+ places with `except ET.ParseError: parse_errors += 1` silently accumulate errors with no effect.

- [x] `archi2likec4/parsers.py`: add `from .exceptions import ParseError`. In each `parse_*` function, after the main loop, add: `if not results and parse_errors > 0: raise ParseError(f'All {parse_errors} <type> XML file(s) in {dir} failed to parse')`. Functions: `parse_application_components`, `parse_application_interfaces`, `parse_data_objects`, `parse_application_functions`, `parse_technology_elements`, `parse_relationships`
- [x] `archi2likec4/pipeline.py`: in `convert()`, after `_validate()`, add checks: if `gate_errors > 0`, then `raise ValidationError('Quality gates failed: ...')`. If `config.strict and gate_warnings > 0`, then `raise ValidationError('strict mode: ...')`
- [x] Add/update tests: `tests/test_parsers.py`, class `TestParserErrorPaths`: one `*_malformed_raises` test (all files are invalid → `ParseError`) and one `*_partial_malformed_ok` test (some are invalid → returns the valid ones) for each `parse_*`. Also `test_is_in_trash_malformed_folder_xml` and `test_detect_special_folder_malformed_folder_xml`
- [x] Mark completed

---

### Task 4: Externalize Hardcoded Bank-Specific Data

Problem: Hardcoded data (`_PROP_MAP`, `_STANDARD_KEYS`, `_SYNC_PROTECTED_TOP`, `_SYNC_PROTECTED_PATHS`, `DOMAIN_RENAMES`, `EXTRA_DOMAIN_PATTERNS`, `PROMOTE_CHILDREN`) makes it hard to use the converter in other organizations.

**4a. Remove dead code:**
- [x] `archi2likec4/models.py`: remove the constants `DOMAIN_RENAMES`, `EXTRA_DOMAIN_PATTERNS`, `PROMOTE_CHILDREN`. They are not used (config.py has its own `_DEFAULT_*`)
- [x] `archi2likec4/parsers.py`: remove `DOMAIN_RENAMES` from the import; replace `domain_renames if domain_renames is not None else DOMAIN_RENAMES` → `domain_renames or {}`

**4b. Make metadata mapping configurable:**
- [x] `archi2likec4/models.py`: rename `_PROP_MAP` → `DEFAULT_PROP_MAP`, `_STANDARD_KEYS` → `DEFAULT_STANDARD_KEYS` (public constants)
- [x] `archi2likec4/config.py`: import `DEFAULT_PROP_MAP`, `DEFAULT_STANDARD_KEYS` from `models`; add the fields `property_map: dict[str, str]` and `standard_keys: list[str]` to `ConvertConfig` with defaults via `field(default_factory=lambda: dict(DEFAULT_PROP_MAP))` / `field(default_factory=lambda: list(DEFAULT_STANDARD_KEYS))`; add parsing from YAML
- [x] `archi2likec4/utils.py`: update the imports to `DEFAULT_PROP_MAP`/`DEFAULT_STANDARD_KEYS`; add the optional parameters `prop_map=None, standard_keys=None` to `build_metadata()` and use them instead of the global constants
- [x] `archi2likec4/builders/systems.py` and other callers of `build_metadata()`: pass `config.property_map` and `config.standard_keys`

**4c. Move out the sync protected paths:**
- [x] `archi2likec4/config.py`: add the fields `sync_protected_top: frozenset[str]` and `sync_protected_paths: frozenset[str]` to `ConvertConfig` with `field(default_factory=frozenset)`; add parsing from YAML
- [x] `archi2likec4/pipeline.py`: remove the constants `_SYNC_PROTECTED_TOP` and `_SYNC_PROTECTED_PATHS`; in `_sync_output()` replace references to these constants with `config.sync_protected_top` and `config.sync_protected_paths`

- [x] Add/update tests: `tests/test_config.py`: parsing of `property_map`, `standard_keys`, `sync_protected_top`, `sync_protected_paths` from YAML. `tests/test_utils.py`: test of `build_metadata` with custom `prop_map`/`standard_keys`
- [x] Mark completed

---

### Task 5: Test Coverage Boost ≥ 85%

Problem: `parsers.py` has low coverage (75-80%) because of uncovered `except ET.ParseError` handlers. After Tasks 1-4, new uncovered branches may have appeared.

- [x] Run `uv run pytest tests/ --cov=archi2likec4 --cov-report=term-missing` and find the uncovered lines in `parsers.py` and `pipeline.py`
- [x] `tests/test_parsers.py`: if `TestParserErrorPaths` was not added in Task 3, add it here. Priority: `_find_parent_component` with malformed XML, `_find_functional_areas_dir` with a malformed folder.xml, `parse_domain_mapping` when `functional_areas` is not found
- [x] `tests/test_cli.py`: cover the remaining branches of `main()`: `test_config_error_exit_2` (load_config raises FileNotFoundError → exit 2), `test_model_root_not_found_exit_2`, `test_parse_error_exit_2`, `test_unexpected_error_exit_1`
- [x] `tests/test_api.py`: make sure that all branches of `convert()` are covered: the sync_target path, the dry_run path
- [x] Check the final coverage: `uv run pytest tests/ -q --tb=short`. The last line must contain `Total coverage: ≥85%`
- [x] Mark completed

---

### Task 6: Cleanup + CHANGELOG + Documentation

Final assembly: documentation, changelog, README.

- [x] `CHANGELOG.md`: add a section `[X.Y.Z] — <date>` with the subsections Added / Changed / Removed reflecting Tasks 1-5
- [x] `README.md`: add or update the "Library Usage" section with the example `from archi2likec4 import convert, ConvertConfig, ConvertResult` and the calling code; list the exceptions raised
- [x] `CLAUDE.md`: update the `pipeline.py` row in the Key Files table: add `convert()`, `ConvertResult` to the description
- [x] Final run of all validation commands: `ruff check archi2likec4/ tests/`, `uv run pytest tests/ -v --tb=short`, `uv run mypy archi2likec4/ --ignore-missing-imports`
- [x] Final smoke check: `uv run python -c "from archi2likec4 import convert, ConvertResult, __version__; print(__version__)"` prints the target version
- [x] Mark completed
