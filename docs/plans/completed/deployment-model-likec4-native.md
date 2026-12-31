# Plan: Deployment Model Migration to LikeC4 Native

## Overview
Migrate deployment diagrams from the outdated approach (`element` + `deployedOn` relationship in `model {}`)
to the native LikeC4 Deployment Model (`deployment { environment { node { instanceOf } } }`).
Goal: infra nodes become `deploymentNode`, and applications are placed inside servers/VMs via `instanceOf`
instead of being nested in domains, which makes the deployment diagram readable and maintainable.

## Validation Commands
- `python -m pytest tests/ -v --tb=short`
- `ruff check archi2likec4/ tests/`
- `mypy archi2likec4/ --ignore-missing-imports`

---

### Task 1: Replace element infra kinds with deploymentNode in specification

Replace `element infraNode/infraSoftware/infraZone/infraLocation` with `deploymentNode` in the specification and
remove `relationship deployedOn`, which is replaced by the `instanceOf` mechanism.

- [x] In `archi2likec4/generators/spec.py`, replace all four `element infraNode/infraSoftware/infraZone/infraLocation` blocks with `deploymentNode infraNode/infraSoftware/infraZone/infraLocation`
- [x] Remove the `relationship deployedOn { color archi-tech; line dashed }` block from the same function
- [x] In `archi2likec4/builders/deployment.py`, change the assignment `kind = 'dataStore'` for the SystemSoftware DB pattern → `kind = 'infraSoftware'`; update `_LEAF_KINDS = frozenset({'infraSoftware'})`
- [x] In `archi2likec4/builders/data.py` (`build_datastore_entity_links`): remove the early exit on `kind == 'dataStore'`, since DB nodes are now `infraSoftware`; remove the unused import `flatten_deployment_nodes`
- [x] In `archi2likec4/audit_data.py`, replace `dn.kind in ('infraSoftware', 'dataStore')` → `dn.kind == 'infraSoftware'`
- [x] Update tests: in `tests/test_generators.py` (`TestGenerateSpec_InfraKinds`) all asserts `'element infra'` → `'deploymentNode infra'`; rename the test `test_spec_includes_deployed_on` to `test_spec_no_deployed_on` with the check `assert 'deployedOn' not in spec`
- [x] In `tests/test_builders.py`, replace `kind == 'dataStore'` with `kind == 'infraSoftware'` in all `DeploymentNode` constructors and asserts in the classes `TestDataStoreDetection`, `TestBuildDatastoreEntityLinks`, `TestDeploymentTopology`
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 2: Rewrite generators/deployment.py to use deployment {} block with instanceOf

Fully rework the topology generator: the output file must use the syntax
`deployment { environment prod { ... } }`, and each infra node that an application is deployed on
must contain `instanceOf <app_c4_path>`.

- [x] Rewrite `_render_deployment_node(node, lines, indent, current_path, instances)`:
  - pass `current_path` (a string like `hq.vmware.srv`) through the recursion
  - for a child node: `child_path = f'{current_path}.{child.c4_id}'`
  - after rendering the metadata block, add: `for app_path in instances.get(current_path, []): lines.append(f'  instanceOf {app_path}')`
- [x] Rewrite `generate_deployment_c4(nodes, deployment_map=None)`:
  - build the reverse index `instances: dict[str, list[str]]` from `deployment_map` (`infra_path → [app_paths]`)
  - wrap in `deployment {\n  environment prod {\n  ...\n  }\n}`
  - root nodes: `current_path = node.c4_id`
- [x] Remove the function `generate_deployment_mapping_c4()` (the file `deployment/mapping.c4` is no longer generated)
- [x] Add the function `generate_deployment_overview_view(env='prod') -> str`:
  ```
  views {
    deployment view deployment_architecture {
      title 'Deployment Architecture'
      include prod.**
    }
  }
  ```
- [x] Update `archi2likec4/generators/__init__.py`: remove `generate_deployment_mapping_c4` and `generate_deployment_view` from the imports and `__all__`; add `generate_deployment_overview_view`
- [x] Update tests: in `tests/test_generators.py`, class `TestGenerateDeploymentC4`: asserts `'model {'` → `'deployment {'` and `'environment prod {'`; add the tests `test_instance_of_inserted` and `test_instance_of_nested_path`; remove the class `TestGenerateDeploymentMapping`; class `TestGenerateDeploymentView` → `TestGenerateDeploymentOverviewView` with checks for `'deployment view deployment_architecture'` and `'prod.**'`
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 3: Update pipeline.py orchestration to pass deployment_map

Update the pipeline orchestrator: pass `deployment_map` to `generate_deployment_c4`, remove
the generation of the outdated `mapping.c4`, replace the call to `generate_deployment_view` with
`generate_deployment_overview_view`.

- [x] In `archi2likec4/pipeline.py`, remove the imports `generate_deployment_mapping_c4`, `generate_deployment_view`
- [x] Add the import `generate_deployment_overview_view` to `pipeline.py`
- [x] Change the call `generate_deployment_c4(built.deployment_nodes)` → `generate_deployment_c4(built.deployment_nodes, built.deployment_map)`
- [x] Remove the block that generates `deployment/mapping.c4` (the call to `generate_deployment_mapping_c4`)
- [x] Change the call `generate_deployment_view()` → `generate_deployment_overview_view()`
- [x] Keep the generation of `deployment/datastore-mapping.c4` (persists is the logical level, not deployment)
- [x] Update the log message to `'deployment/ (topology + view)'`
- [x] In `tests/test_pipeline_e2e.py`, update the assert `'element infraNode' in spec` → `'deploymentNode infraNode' in spec`
- [x] Add/update tests for the above changes
- [x] Mark completed

---

### Task 4: Update views.py deployment branch to generate deployment view syntax

Update the `sv.view_type == 'deployment'` branch in `generate_solution_views()`:
generate `deployment view` instead of `view`, use `prod.<path>.**` for infra nodes,
remove app paths from include (they live inside nodes via `instanceOf`), deduplicate ancestors.

- [x] In `archi2likec4/generators/views.py`, lines 453–513: change `view {view_id}` → `deployment view {view_id}`
- [x] Stop adding `app_paths` to the `include` block (only `infra_paths`)
- [x] Add the `prod.{ip}.**` format for each infra path
- [x] Change the ancestor dedup logic: keep a path only if there is no other path that is its ancestor (`has_ancestor = any(other != ip and ip.startswith(other + '.') for other in infra_set)`); if an ancestor exists, drop it
- [x] Add a guard: emit the deployment view block only if `infra_paths` is non-empty
- [x] Remove `exclude * where kind is dataEntity` from the deployment view (not applicable)
- [x] Update the detection string: `'  view ' in content or '  deployment view ' in content`
- [x] Update tests in `tests/test_generators.py`: `test_deployment_solution_view_includes_infra_from_map`: remove the asserts on app_paths, add the asserts `'prod.dc.server_1.**' in content`; rename `test_deployment_view_no_wildcard_expansion` to `test_deployment_view_uses_wildcard_expansion` with checks for `'prod.<path>.**' in content` and ancestor dedup
- [x] Add/update tests for the above changes
- [x] Mark completed
