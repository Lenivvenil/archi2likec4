# Plan: Publish to Homebrew and PyPI

## Overview

Set up full publishing of archi2likec4 to PyPI and Homebrew. PyPI publish already works (OIDC trusted publishing, `.github/workflows/publish.yml`), but needs hardening: version check, TestPyPI dry run, build verification. Homebrew is missing entirely. We need to create a tap repository `homebrew-archi2likec4` with a Formula and automatic updates on release.

## Validation Commands
- `uv run pytest tests/ -v --tb=short`
- `ruff check archi2likec4/ tests/`
- `uv run mypy archi2likec4/ --ignore-missing-imports`

---

### Task 1: Harden PyPI Publish Workflow

The current `publish.yml` publishes to PyPI when a GitHub Release is created, but does not check the built package and does not test on TestPyPI. Add checks before publishing.

- [x] Read `.github/workflows/publish.yml`. The current workflow: checkout → setup-python → build → publish (OIDC)
- [x] `.github/workflows/publish.yml`: add a `Verify package` step after `python -m build`: run `pip install twine && twine check dist/*` to validate the sdist/wheel metadata
- [x] `.github/workflows/publish.yml`: add an `Install and smoke-test` step after build: `pip install dist/*.whl && archi2likec4 --version`. Make sure that the CLI starts from the built wheel
- [x] `.github/workflows/publish.yml`: add a `Version consistency check` step: `python -c "import tomllib; v=tomllib.load(open('pyproject.toml','rb'))['project']['version']; assert f'v{v}' == '${{ github.event.release.tag_name }}', f'Tag mismatch: v{v} != ${{ github.event.release.tag_name }}'"`. The tag must match the version in `pyproject.toml`
- [x] Create `.github/workflows/test-publish.yml`: a new workflow, trigger `workflow_dispatch`, that builds the package and publishes to TestPyPI (`repository-url: https://test.pypi.org/legacy/`); add `environment: testpypi` and set up an OIDC trusted publisher for TestPyPI in the GitHub repo settings (document in `RELEASING.md`)
- [x] Add/update tests: `tests/test_cli.py`: add `test_version_matches_pyproject` (read the version from `pyproject.toml` via `tomllib`/`tomli`, compare it with `archi2likec4.__version__`)
- [x] Mark completed

---

### Task 2: Create Homebrew Tap Repository Structure

Create a separate GitHub repository `homebrew-archi2likec4` with a Formula. A Homebrew tap allows installing via `brew install Lenivvenil/archi2likec4/archi2likec4`.

- [x] On GitHub, create the public repository `Lenivvenil/homebrew-archi2likec4` (empty, with a README)
- [x] Clone the repository locally: `git clone https://github.com/Lenivvenil/homebrew-archi2likec4.git`
- [x] Create `Formula/archi2likec4.rb`, a Homebrew Formula in Ruby:
  - `desc "Convert coArchi XML (ArchiMate) to LikeC4 .c4 files"`
  - `homepage "https://github.com/Lenivvenil/archi2likec4"`
  - `url "https://files.pythonhosted.org/packages/source/a/archi2likec4/archi2likec4-{VERSION}.tar.gz"`: URL of the PyPI sdist
  - `sha256 "{HASH}"`: SHA256 hash of the sdist archive (compute with `shasum -a 256`)
  - `license "MIT"`
  - `depends_on "python@3.12"`
  - Use the `include Language::Python::Virtualenv` + `virtualenv_install_with_resources` pattern
  - `def install`: `virtualenv_install_with_resources`
  - `test do`: `system bin/"archi2likec4", "--version"`
- [x] Create `README.md` in the tap repository: instructions `brew tap Lenivvenil/archi2likec4 && brew install archi2likec4`
- [x] Publish the current version (1.3.0): download the sdist from PyPI, compute SHA256, put it in the Formula, commit and push
- [x] Add/update tests: in the tap repository, run `brew audit --strict Formula/archi2likec4.rb` and `brew test archi2likec4` to validate the formula
- [x] Mark completed

---

### Task 3: Automated Formula Bump on Release

Automate the Homebrew Formula update on every PyPI release. When a GitHub Release is created in the main repository, a GitHub Action updates the version and SHA256 in the tap repository.

- [x] Read `.github/workflows/publish.yml` and find the place to add a step after a successful PyPI publish
- [x] `.github/workflows/publish.yml`: add an `update-homebrew` job (needs: `publish`) with the steps:
  - Checkout tap repo: `actions/checkout@v4` with `repository: Lenivvenil/homebrew-archi2likec4`, `token: ${{ secrets.HOMEBREW_TAP_TOKEN }}`
  - Compute the SHA256 of the sdist: `curl -sL "https://files.pythonhosted.org/packages/source/a/archi2likec4/archi2likec4-${VERSION}.tar.gz" | shasum -a 256`
  - Update `Formula/archi2likec4.rb`: replace `url` and `sha256` via `sed` (or a Python script)
  - Commit and push: `git commit -am "archi2likec4 ${VERSION}" && git push`
- [x] Document the need to create a GitHub PAT `HOMEBREW_TAP_TOKEN` with the `repo` scope for `homebrew-archi2likec4`: add instructions to `RELEASING.md`
- [x] Alternatively: create `.github/workflows/bump-formula.yml` in the tap repository with the trigger `repository_dispatch`. The main repository sends an event via the `peter-evans/repository-dispatch` action after publishing
- [x] Add/update tests: after a push to the tap repo, GitHub Actions in the tap repository run `brew audit --strict Formula/archi2likec4.rb` (create `.github/workflows/audit.yml` in the tap repository)
- [x] Mark completed

---

### Task 4: Installation Documentation and Release Checklist

Update the project documentation: installation instructions via pip and brew, `RELEASING.md` with a step-by-step checklist for releasing a new version.

- [x] Read `README.md` and find the current installation section
- [x] `README.md`: update the "Installation" section with three ways: `pip install archi2likec4` (PyPI), `brew install Lenivvenil/archi2likec4/archi2likec4` (Homebrew), `pip install archi2likec4[web]` (with the Flask UI); add badges: PyPI version, Homebrew tap, Python versions, License
- [x] Create `RELEASING.md` in the project root, a step-by-step checklist:
  1. Update `[Unreleased]` → `[X.Y.Z] — YYYY-MM-DD` in `CHANGELOG.md`
  2. Bump version in `pyproject.toml` and the fallback in `__init__.py`
  3. Commit: `git commit -am "release: vX.Y.Z"`
  4. Tag: `git tag vX.Y.Z`
  5. Push: `git push origin main --tags`
  6. Create a GitHub Release (tag → Release notes from CHANGELOG)
  7. CI automatically: build → twine check → smoke test → PyPI publish → Homebrew tap update
  8. Check: `pip install archi2likec4==X.Y.Z` and `brew upgrade archi2likec4`
- [x] `CHANGELOG.md`: add an entry to `[Unreleased]` about the Homebrew tap, TestPyPI workflow, publish hardening
- [x] Add/update tests: `tests/test_cli.py`: make sure that `test_version_flag` and `test_help_shows_web` pass (existing tests); add `test_version_matches_pyproject` if it was not added in Task 1
- [x] Mark completed
