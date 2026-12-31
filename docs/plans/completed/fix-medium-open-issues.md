# Plan: Fix MEDIUM Open Issues (#19, #27, #29)

## Overview
We close three MEDIUM open issues: hardcoded Russian regex patterns (#19), 6 modules
with C901 complexity disabled (#27), and hardcoded colors/shapes/tags in spec.py (#29).
All three are tech debt and code quality without breaking changes in the API.

## Validation Commands
- `python -m pytest tests/ -v --tb=short --cov=archi2likec4 --cov-fail-under=85`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`

---

### Task 1: Move hardcoded Russian regex patterns to config (#19)

`parsers.py` has regex patterns specific to the Russian language. We move them to the config.

- [x] Find all `re.compile(...)` patterns with Russian strings in `archi2likec4/parsers.py`
- [x] In `archi2likec4/config.py`: add fields to `ConvertConfig` for each Russian-language pattern (for example `integration_pattern: str`, `domain_pattern: str`) with default values equal to the current hardcoded ones
- [x] Add handling of the new fields to `load_config()` in `archi2likec4/config.py`
- [x] In `archi2likec4/parsers.py`: replace the hardcoded values with config access; if the parsers have no access to config, pass the patterns as parameters to the `parse_*()` functions
- [x] Update the signatures of `parse_systems()`, `parse_subdomains()` etc. if needed
- [x] In `tests/helpers.py`: if `MockConfig` does not have the new fields, add them with the same defaults
- [x] Commit: `refactor: move hardcoded Russian regex patterns to config (#19)`
- [x] Add/update tests for the above changes (`tests/test_config.py`: test of loading patterns from YAML; `tests/test_parsers.py`: test with a custom pattern)
- [x] Mark completed

---

### Task 2: Reduce C901 noqa suppressions (#27)

6 of 12 modules use `# noqa: C901`. We analyze each one and refactor where possible.

- [x] Find all `# noqa: C901` in `archi2likec4/` with grep
- [x] For each one: assess the complexity of the function and decide whether to refactor (extract helper) or justify keeping it
- [x] In `archi2likec4/parsers.py`: if there are C901 functions with clear branches, extract helpers (target: remove at least 2 of 6 suppressions)
- [x] In `archi2likec4/builders/`: the same
- [x] For the remaining C901 that cannot be removed without a breaking change, add a comment explaining why (TODO or justified complexity)
- [x] Update `pyproject.toml` if the limits need adjusting
- [x] Commit: `refactor: reduce C901 noqa suppressions, extract helpers in parsers/builders (#27)`
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 3: Move hardcoded spec colors/shapes/tags to config (#29)

In `spec.py`, colors, shapes and tags are hardcoded. We make them configurable.

- [x] Find all hardcoded values in `archi2likec4/generators/spec.py`: colors `color =`, shapes `shape =`, tags `#tag`
- [x] In `archi2likec4/config.py`: add the optional fields `spec_colors: dict[str, str]`, `spec_shapes: dict[str, str]`, `spec_tags: list[str]` with defaults from the current hardcoded values
- [x] Add handling to `load_config()` in `archi2likec4/config.py`
- [x] In `archi2likec4/generators/spec.py`: the function `generate_spec()` accepts `config: ConvertConfig` and uses `config.spec_colors`, `config.spec_shapes`, `config.spec_tags`
- [x] In `archi2likec4/pipeline.py`: make sure that `config` is passed to `generate_spec()`
- [x] Add `'spec_colors', 'spec_shapes', 'spec_tags'` to `_KNOWN_KEYS` in `config.py`
- [x] Commit: `feat: make spec.py colors, shapes, tags configurable (#29)`
- [x] Add/update tests for the above changes (`tests/test_generators.py`: test with custom colors/shapes; `tests/test_config.py`: test of loading the spec settings)
- [x] Mark completed
