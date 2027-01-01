# archi2likec4

[![CI](https://github.com/Lenivvenil/archi2likec4/actions/workflows/ci.yml/badge.svg)](https://github.com/Lenivvenil/archi2likec4/actions/workflows/ci.yml)
[![Homebrew tap](https://img.shields.io/badge/homebrew-tap-orange)](https://github.com/Lenivvenil/homebrew-archi2likec4)
[![License: MIT](https://img.shields.io/github/license/Lenivvenil/archi2likec4)](LICENSE)

Converts an [Archi](https://www.archimatetool.com/) model stored with [coArchi](https://github.com/archimatetool/archi-modelrepository-plugin) into [LikeC4](https://likec4.dev/), architecture as code.

An Archi model holds systems, integrations and infrastructure, but you need the desktop application to see it. You cannot send a colleague a link or check the model in CI. LikeC4 keeps the same knowledge in text files and renders it as an interactive site. This tool gets you from the first to the second and tells you what is missing in the model on the way.

## Quick start

You need Python 3.10 or newer, and Node.js 22 or newer to view the result.

```bash
git clone https://github.com/Lenivvenil/archi2likec4
cd archi2likec4
python3 -m venv .venv && source .venv/bin/activate
pip install ".[web]"

cd examples/webshop
archi2likec4 model output
cd output && npx likec4 start
```

`likec4 start` opens a browser with the diagrams of a small fictional shop. [examples/webshop](examples/webshop/README.md) explains what each part of the model became.

For your own model, pass the `model` directory of the coArchi repository:

```bash
archi2likec4 path/to/coarchi-repository/model output
```

## Installation

```bash
# Current version from the main branch
pip install "git+https://github.com/Lenivvenil/archi2likec4"

# The same with the web UI and YAML configuration
pip install "archi2likec4[web] @ git+https://github.com/Lenivvenil/archi2likec4"

# Latest release, 1.3.0
brew tap Lenivvenil/archi2likec4
brew install archi2likec4
```

This README describes the main branch. Release 1.3.0 has no maturity report and lays out the output differently, see `[Unreleased]` in the [changelog](CHANGELOG.md). The package is not on PyPI yet.

The converter itself depends only on `defusedxml`. The configuration file needs PyYAML and the web UI needs Flask. The `web` extra installs both.

## What is converted

| In Archi | In LikeC4 |
|---|---|
| Folder `functional_areas/<domain>` in Views | Domain. A system belongs to the domain whose diagrams show most of it |
| Folder `functional_areas/<domain>/<subdomain>` | Subdomain, optional |
| ApplicationComponent | System. A dot in the name makes a subsystem: `CRM.Core` is a part of `CRM` |
| ApplicationFunction | Function of the component that it is composed into, otherwise of the component whose folder it is in |
| ApplicationInterface | No element of its own. Relations to it become relations to its system |
| Flow, Serving, Triggering relationships | Relations between systems, one per pair |
| Location, Node, Device, SystemSoftware and other technology elements | Deployment tree |
| Realization or Assignment between infrastructure and a component | `instanceOf` in the deployment tree |
| Properties such as `CI`, `Criticality`, `Dev team` | `metadata`, see `property_map` and `standard_keys` in the example config |
| Folder named `!External_services` | Tag `#external` on the systems in it |
| Folder named `trash` | Skipped |

Not converted: the business, motivation and strategy layers. Data objects and solution diagrams (`functional_architecture.*`, `integration_architecture.*`, `deployment_architecture.*`) are read for diagnostics and for nesting in the deployment tree, but no views or elements are generated from them.

The output directory:

```
output/
  specification.c4             element kinds, colors, tags
  domains/<domain>.c4          domains, subdomains, systems
  systems/<system>/
    model.c4                   subsystems, functions, outgoing relations
    deployment.c4              where the system runs
  infrastructure/<site>.c4     sites, servers, software
  views/                       landscape, functional and integration view per domain
  MATURITY.md, maturity.json   what is missing in the model
  CLAUDE.md                    conventions of the generated files for coding agents
```

Every run deletes and rebuilds this directory. The converter refuses to touch a directory that it did not create.

## Command line

```
archi2likec4 [MODEL_ROOT] [OUTPUT_DIR] [--config FILE] [--strict] [--dry-run] [--sync-target DIR] [--verbose]
```

| Argument | Meaning |
|---|---|
| `MODEL_ROOT` | coArchi `model` directory. Default: `architectural_repository/model` |
| `OUTPUT_DIR` | Default: `output` |
| `--config FILE` | Default: `.archi2likec4.yaml` in the current directory, if it exists |
| `--strict` | Quality-gate warnings and blocker gaps from the maturity report become errors |
| `--dry-run` | Parse and check, write nothing |
| `--sync-target DIR` | Copy the result into an existing directory. Files such as `README.md` and `.gitignore` there are kept |
| `--verbose` | Debug log: what was skipped and why |

Exit codes: `0` success, `1` quality gate failed, `2` wrong input or configuration.

`python -m archi2likec4` does the same as `archi2likec4`.

## Configuration

Everything is optional. Copy [`.archi2likec4.example.yaml`](.archi2likec4.example.yaml), which describes every key, to `.archi2likec4.yaml` and keep what you need. The keys used most:

```yaml
language: en                    # reports and web UI: ru (default) or en

domain_overrides:               # put a system into a domain by hand
  Active Directory: platform

extra_domain_patterns:          # domain by name for systems on no diagram
  - c4_id: platform
    name: Platform
    patterns: [Grafana, Kubernetes]

promote_children:               # turn CRM.Core, CRM.Billing into systems of their own
  CRM: sales

domain_renames:                 # old id: [new id, new title]
  retail_ops: [retail, "Retail"]

quality_gates:
  max_unassigned_systems_warn: 20
```

## Maturity report

`MATURITY.md` scores every system from 0 to 100 by what its model lacks. `maturity.json` has the same data for CI.

| Gap | Severity | Penalty | Meaning |
|---|---|---|---|
| `GAP-DEPLOY` | blocker | 30 | The system is not deployed anywhere. Checked only when the model has a technology layer |
| `GAP-ZONE` | blocker | 25 | Deployed only to a network segment, site or software, not to a server |
| `GAP-DUP` | blocker | 20 | Two systems have names that differ only in case |
| `GAP-REF` | blocker | 20 | A relation ends at a system that is missing from the output. Rare: a relation to something that the model itself lacks is skipped with a log message |
| `GAP-INTEG` | degraded | 15 | No integrations |
| `GAP-DOMAIN` | degraded | 10 | No domain |
| `GAP-SHALLOW` | degraded | 10 | No subsystems and no functions |
| `GAP-ENV` | degraded | 10 | A server with `dev`, `test`, `staging`, `uat` or `qa` in its name in a `prod` model |
| `GAP-DESC` | cosmetic | 5 | No description |
| `GAP-ORPHAN` | cosmetic | 3 | A server that runs nothing |

`GAP-REF`, `GAP-ENV` and `GAP-ORPHAN` do not belong to one system. They lower only the overall score, by 30 at most.

Tiers: complete from 90, partial from 70, skeletal from 40, stub below.

## Web UI

```bash
archi2likec4 web path/to/model     # http://127.0.0.1:8090
```

A local dashboard with quality checks (`QA-1` to `QA-10`), the system hierarchy and fixes in one click: assign a domain, promote subsystems, mark a system as reviewed, suppress a finding. Fixes are saved to `.archi2likec4.yaml`, so the next conversion uses them. `/remediations` lists and reverts them. Options: `--port`, `--config`, `--output-dir`.

The server listens on localhost only and has no authentication.

## Python API

```python
from archi2likec4 import ConvertConfig, convert

result = convert('model', 'output', config=ConvertConfig(language='en'))
print(result.systems_count, result.integrations_count, result.files_written)
```

Without `config`, `convert` reads `.archi2likec4.yaml` from the current directory. With `dry_run=True` it writes nothing. It never exits the process and raises `FileNotFoundError` (no model directory), `ConfigError`, `ParseError` (no file of some kind could be parsed) or `ValidationError` (quality gate).

## Federation

If teams keep their own `system.c4` in their repositories, one script collects them. It needs PyYAML (`pip install "archi2likec4[federation] @ git+https://github.com/Lenivvenil/archi2likec4"`). Create `scripts/federation-registry.yaml`:

```yaml
projects:
  - name: payments                              # becomes systems/payments.c4
    repo: https://git.example.com/payments.git
    branch: main                                # optional
    sha: ""                                     # optional, pins a commit
    c4_path: docs/system.c4                     # optional, this is the default
```

```bash
python -m archi2likec4.scripts.federate_template                   # all projects
python -m archi2likec4.scripts.federate_template --repo payments   # projects with "payments" in the name
```

Files of projects removed from the registry are deleted, files you wrote by hand are kept.

## Documentation

- [Example model](examples/webshop/README.md)
- [How the converter works and why](docs/DESIGN.md)
- [Modelling standard for LikeC4](reference-model/STANDARDS.md) with a [reference model](reference-model/)
- [Contributing](CONTRIBUTING.md), [releasing](RELEASING.md), [security policy](SECURITY.md), [roadmap](docs/ROADMAP.md)

## License

[MIT](LICENSE)
