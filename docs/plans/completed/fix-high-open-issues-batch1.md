# Plan: Fix HIGH Open Issues — Batch 1 (Type Safety, CSRF, Config)

## Overview
We close four HIGH open issues: typing of audit_data.py (#5), CSRF tokens in the web UI (#8),
hardcoded 'prod' in the deployment topology (#14), and narrowing of mypy ignore_missing_imports (#28).
The working directory already has uncommitted changes for #5, #14 and #28. We need to finish #8 and commit everything.

## Validation Commands
- `python -m pytest tests/ -v --tb=short --cov=archi2likec4 --cov-fail-under=85`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`

---

### Task 1: Verify and commit type safety fixes (#5, #14, #28)

The uncommitted changes for #5, #14, #28 are already done. We verify and commit them.

- [x] Check `archi2likec4/audit_data.py`: no `object` in the signature of `compute_audit_incidents()`, no `getattr()` or `# type: ignore`, imports go through `TYPE_CHECKING`
- [x] Check `archi2likec4/config.py`: field `deployment_env: str = 'prod'` in `ConvertConfig`, handling in `load_config()`, added to `_KNOWN_KEYS`
- [x] Check `archi2likec4/generators/views.py`: parameter `deployment_env: str = 'prod'` in `generate_solution_views()`, used during generation
- [x] Check `archi2likec4/pipeline.py`: `config.deployment_env` is passed to `generate_deployment_c4()` and `generate_solution_views()`
- [x] Check `pyproject.toml`: `ignore_missing_imports = true` only in `[[tool.mypy.overrides]]` for `flask`, `yaml`, `defusedxml`, not globally
- [x] Remove the dead `import secrets` from `archi2likec4/web.py` (it will be added properly in Task 2)
- [x] `ruff check` and `mypy` pass without errors
- [x] Run `pytest`; if tests fail, fix them
- [x] Commit: `fix: type safety in audit_data, configurable deployment_env, narrow mypy overrides (#5, #14, #28)`
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 2: Implement CSRF token protection (#8)

We add double-submit cookie CSRF protection without external dependencies.
Pattern: on a GET request we generate `csrf_token` via `secrets.token_hex(32)`, put it in a cookie
and inject it into forms through a context_processor. On POST we compare the cookie with the hidden input.

- [x] In `archi2likec4/web.py`: add `import secrets` (line 1 of the imports)
- [x] In `archi2likec4/web.py`: add `app.secret_key = secrets.token_hex(32)` right after `app` is created
- [x] In `archi2likec4/web.py`: add `@app.context_processor`: a function `inject_csrf()` that on GET creates `secrets.token_hex(32)`, stores it in `session['_csrf']` and returns `{'csrf_token': session['_csrf']}`
- [x] In `archi2likec4/web.py`: rewrite `_csrf_check()`: on POST, compare `request.form.get('_csrf_token')` with `session.get('_csrf')`; if they do not match, `abort(403)`; keep the fallback Origin/Referer check as a secondary layer
- [x] In `archi2likec4/templates/base.html`: create a macro or Jinja2 helper `{{ csrf_field() }}` as `<input type="hidden" name="_csrf_token" value="{{ csrf_token }}">`
- [x] In `archi2likec4/templates/detail.html`: add `{{ csrf_field() }}` to all 4 forms
- [x] In `archi2likec4/templates/dashboard.html`: add `{{ csrf_field() }}` to all 4 forms
- [x] In `archi2likec4/templates/remediations.html`: add `{{ csrf_field() }}` to all 6 forms (lines ~21, 45, 70, 94, 118 + new ones)
- [x] Commit: `fix: add session-based CSRF token protection to web UI (#8)`
- [x] Add/update tests for the above changes (`tests/test_web.py`: test that a POST without a token returns 403, and with a token returns 302)
- [x] Mark completed
