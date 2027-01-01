# Contributing to archi2likec4

## Setup

```bash
git clone https://github.com/Lenivvenil/archi2likec4
cd archi2likec4
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

[docs/DESIGN.md](docs/DESIGN.md) explains the pipeline and the decisions behind it.

## Checks

```bash
python -m pytest tests/ -v                      # fails below 90% coverage
ruff check archi2likec4/ tests/
mypy archi2likec4/ --ignore-missing-imports
```

Two end-to-end tests need the LikeC4 command line and are skipped without it. To run them, with Node.js 22 or newer:

```bash
(cd reference-model && npm install)
LIKEC4_BIN="$PWD/reference-model/node_modules/.bin/likec4" python -m pytest tests/e2e -v --no-cov
```

CI runs the end-to-end tests against the built wheel in a clean environment, so a file missing from the package fails there.

## Writing tests

- A bug fix comes with a test that fails without it.
- Test a function in `tests/test_<module>.py`. `MockConfig` and `MockBuilt` from `tests/helpers.py` save typing.
- Test what a user sees in `tests/e2e/`. These tests run the command in a separate process and do not import the package. If you change `examples/webshop`, update the tables in its README.

## Code structure

| Path | Contents |
|---|---|
| `archi2likec4/pipeline.py` | Command line, `convert()`, the four phases |
| `archi2likec4/config.py` | Configuration from YAML |
| `archi2likec4/models.py` | Dataclasses and default constants |
| `archi2likec4/parsers.py` | coArchi XML to dataclasses |
| `archi2likec4/builders/` | Systems, domains, integrations, deployment |
| `archi2likec4/generators/` | LikeC4 files |
| `archi2likec4/maturity/` | Gap detectors, scoring, `MATURITY.md` |
| `archi2likec4/web.py`, `web_routes.py`, `templates/` | Web UI and its quality checks (`audit_data.py`) |
| `archi2likec4/i18n.py` | Messages in Russian and English. Add both |
| `archi2likec4/scripts/federate_template.py` | Federation script |

## Diagnostic scripts

They help to find out why something from the model is missing in the output, and are not part of the package. Run them from a directory that contains `architectural_repository/model` and, for all but `stats.py`, `.archi2likec4.yaml`:

| Script | Shows |
|---|---|
| `tools/stats.py` | Statistics of the parsed and built model |
| `tools/diag_targets.py` | Integrations without a resolvable target, relations of a system to itself |
| `tools/diag_dupes.py` | Duplicate integrations |
| `tools/diag_views.py` | Data objects nobody accesses, elements of solution diagrams that were not found |
| `tools/diag_orphan_subsystems.py` | Systems without a domain that look like subsystems |
| `tools/analyze_views.py FILE` | Node counts per view in the JSON from `likec4 export json -o FILE` |

## Pull requests

1. Branch from `main`.
2. Make the checks above pass.
3. Add a line to `[Unreleased]` in `CHANGELOG.md` if a user will notice the change.
4. Describe what changed for the user and link the issue.

Comments, documentation and commit messages are in English.
