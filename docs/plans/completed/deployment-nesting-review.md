# Plan: Deployment Nesting Correctness Review

## Overview
A deep review of whether object nesting on deployment diagrams is built correctly. The project went through 11 quality incidents: from 219 orphan nodes (visual nesting enrichment), misclassification of infraSoftware vs dataStore, and wildcard expansion in deployment views, to QA-9/QA-10 validation. The task is to check systematically that all these agreements are implemented correctly: parsing of visual nesting from canvas XML, topology enrichment, kind assignment, construction of qualified c4 paths in the mapping, generation of topology.c4 and deployment solution views. Fix the defects found and strengthen test coverage.

## Validation Commands
- `python -m pytest tests/ -x -q`
- `python -m ruff check archi2likec4/ --select E,F,W`
- `python -c "from archi2likec4 import pipeline; print('import ok')"`

---

### Task 1: Audit Visual Nesting Extraction and Enrichment
Check the correctness of two key mechanisms: (1) extraction of parent→child pairs from the `<children>` elements of canvas XML in `_extract_visual_nesting()` and (2) topology enrichment in `enrich_deployment_from_visual_nesting()`. This is exactly where the project's main problem was: 219 of 424 elements were orphan before enrichment, 14 after. We need to make sure that the remaining orphans really have no parent and were not missed by the parser.

- [x] Read `archi2likec4/parsers.py`, function `_extract_visual_nesting()` (lines 166–186) and check: (a) whether nested `<children>` with a missing `archimateElement` href are handled (i.e. group/note elements on the canvas); (b) if `child_id is None`, the current `parent_id` is passed deeper: make sure that intermediate group containers do not lose nested tech elements; (c) write the test `test_visual_nesting_through_group_container`: a group without archi_id wraps two Nodes, both must get parent_id from the grandparent
- [x] Read `archi2likec4/builders/deployment.py`, function `enrich_deployment_from_visual_nesting()` (lines 102–159) and check: (a) the filter `child_aid not in root_ids` drops nodes already nested via AggregationRelationship. But what if AggregationRelationship nested the node INCORRECTLY and visual nesting shows the right parent? Currently visual nesting cannot correct an AggregationRelationship error; (b) when several diagrams conflict (`first wins`), is the order of `parsed.solution_views` correct? It depends on `sorted(diagrams_dir.rglob(...))`, i.e. on the file name. Write the test `test_first_diagram_wins_on_conflict` with two diagrams that suggest different parents for one element
- [x] Add a diagnostic log to the pipeline: after enrichment, print the list of remaining root nodes with `kind != infraLocation` (i.e. orphan `infraNode`/`infraSoftware` without a Location parent). These are candidates for missed visual nesting. In `archi2likec4/pipeline.py`, after line 262, add `logger.info` with the names of the orphan nodes
- [x] Add/update tests (`tests/test_builders.py`):
  - `test_visual_nesting_through_group_container` (parser: a group without archi_id does not lose nested elements)
  - `test_first_diagram_wins_on_conflict` (enrichment: two conflicting visual nestings, the first one wins)
  - `test_already_nested_by_aggregation_skipped` (enrichment: a node already nested via AggregationRelationship is not re-parented)
  - `test_enrichment_counts_match` (enrichment: the returned count = the actual number of moved nodes)
- [x] Mark completed

---

### Task 2: Audit Kind Assignment and DataStore Detection
Check that kinds (`infraLocation`, `infraZone`, `infraNode`, `infraSoftware`, `dataStore`) are assigned correctly in `build_deployment_topology()`. Historically, dataStore detection was added as a fix. Check that the `_DATASTORE_PATTERNS` pattern covers the real databases in the model and gives no false positives. Check that a TechElement with an unknown `tech_type` (not from `_INFRA_NODE_TYPES`, `_INFRA_ZONE_TYPES`, `_INFRA_SW_TYPES`, not `Location`) does not crash but gets a fallback kind.

- [x] Read `archi2likec4/builders/deployment.py` lines 56–69 (kind assignment) and check: (a) what happens if `tech_type` is not `Location` and is not in any frozenset? Currently the fallback is `infraSoftware`. Is this correct? Or is `infraNode` better? Record the decision in a comment; (b) what if `tech_type in _INFRA_NODE_TYPES` AND the name contains a DB pattern (for example, a Node named "PostgreSQL cluster")? Currently a Node is ALWAYS → `infraNode`. This is correct by agreement: a Node/Device is always a container, not a storage
- [x] Read `archi2likec4/parsers.py`, function `parse_technology_elements()`, and make sure that all `xsi:type` values that actually occur are covered. Check that elements of type `TechnologyFunction`, `TechnologyProcess`, `TechnologyInteraction` (if present in the real model) are not lost silently: currently they create a TechElement, reach the builder and get the fallback `infraSoftware`. Add `logger.debug` for unknown types
- [x] Extend `_DATASTORE_PATTERNS` if needed: run the converter with `--verbose`, check the real names of all `infraSoftware` in the output. If there are databases among them that the pattern missed (for example, `RabbitMQ`, `Kafka`, `MinIO`, `S3`), add them. If not, record that the pattern is complete
- [x] Add/update tests (`tests/test_builders.py`):
  - `test_unknown_tech_type_fallback_kind`: an element with `tech_type='TechnologyFunction'` gets `infraSoftware` (or whatever we decide)
  - `test_node_named_like_db_stays_infranode`: a Node named "PostgreSQL Cluster" → `infraNode`, not `dataStore`
  - `test_datastore_detection_case_variations`: "POSTGRESQL", "postgreSQL", "PostgreSQL", all → `dataStore`
  - `test_datastore_false_negative_check`: a list of real names from the model that MUST be `infraSoftware` (Nginx, Eureka, Consul, etc.)
- [x] Mark completed

---

### Task 3: Audit Deployment Mapping Paths and Cross-References
Check that the qualified c4 paths in `deployment/mapping.c4` are correct. The mapping links the app side (`domain.subdomain.system.subsystem`) with the infra side (`location.cluster.node`). After the 5-level hierarchy (subdomain) was introduced, the paths changed. Make sure that subdomain is handled correctly on both sides of the mapping. Also check that all paths in the mapping really resolve to elements from `topology.c4` and `domains/*.c4`.

- [x] Read `archi2likec4/builders/deployment.py`, function `build_deployment_map()` (lines 195–260) and check: (a) app side: `f'{domain}.{subdomain}.{sys.c4_id}'`. What if subdomain is an empty string `''`? Currently `if subdomain` prevents `domain..system`, check this with a test; (b) the subsystem path is built as `f'{full}.{sub.c4_id}'`. What if the subsystem also has a subdomain? Make sure that subdomain is applied only at the system level; (c) infra side: `_build_deployment_path_index()` builds qualified paths through recursion with a prefix. Check that the prefix for root nodes contains no extra dot
- [x] Read `_build_deployment_path_index()` (lines 172–185) and check the condition `f'{prefix}{node.c4_id}' if not prefix else f'{prefix}.{node.c4_id}'`. There is an error here: when prefix is empty, `f'{prefix}{node.c4_id}'` is used, which is correct (`''` + id = id), but when prefix is NOT empty, `f'{prefix}.{node.c4_id}'` is used, which is also correct. However: check that the first call passes `prefix=''` (the default), not `prefix=None`
- [x] Add validation to the pipeline (`_validate` or post-generation): go through all pairs in `deployment_map` and check that the infra path (right side) really exists in the `tech_archi_to_c4` values. If the path does not resolve: `logger.warning('Dangling deployment mapping: %s -> %s')`. This will catch desynchronization between topology and mapping
- [x] Add/update tests (`tests/test_builders.py`):
  - `test_deployment_map_with_subdomain_path`: system with subdomain → mapping path `domain.subdomain.system`
  - `test_deployment_map_without_subdomain_no_double_dot`: system without subdomain → `domain.system`, not `domain..system`
  - `test_deployment_path_index_root_no_prefix`: root node → c4_id without a dot prefix
  - `test_deployment_path_index_nested_qualified`: nested node → `parent.child` qualified path
  - `test_deployment_map_subsystem_inherits_subdomain`: the subsystem mapping includes the subdomain of the parent system
- [x] Mark completed

---

### Task 4: Audit Deployment Solution Views and QA-10 Coverage
Check the generation of deployment solution views. Historically there were problems with wildcard expansion (`.* ` removed), with include paths, and with the requirement that deployment views show infra elements from `deployment_map`, not only the direct element_archi_ids. Check and strengthen QA-10 (deployment hierarchy issues): currently it catches 3 patterns: floating software, empty location, root node without location. Add the missing patterns.

- [x] Read `archi2likec4/generators/solution_views.py` (or wherever solution views are generated) and find the handling of `view_type == 'deployment'`. Check: (a) include elements: is `tech_archi_to_c4` used to resolve infra paths? (b) if a deployment view contains only app elements, are their infra targets taken from `deployment_map`? Write a test if this is not covered; (c) is any `.*` wildcard expansion left: search with `Grep` for `*` in the generators
- [x] Read `archi2likec4/audit_data.py` lines 317–368 (QA-10) and check that the checks are complete. Add: (a) Check 4: infraSoftware/dataStore with children (a leaf node that has children is a model violation); (b) Check 5: nesting depth > 6 levels (probably a parsing/enrichment error); (c) Check 6: duplicate archi_id in different branches of the tree (one element appears both as a child of location_A and as a child of location_B)
- [x] Make sure that QA-10 check 3 ("root Node/Zone not under Location") works correctly given that `location_child_ids` collects only DIRECT children of a Location: an infraNode can be nested through an intermediate infraNode that is itself nested in a Location. Currently such an infraNode will get into the root list as "not under a Location", although it is nested through the chain. Check and fix if needed
- [x] Add/update tests:
  - `tests/test_audit_data.py`: `test_qa10_leaf_with_children`: infraSoftware with children triggers an incident
  - `tests/test_audit_data.py`: `test_qa10_excessive_depth`: a tree of depth 7 triggers an incident
  - `tests/test_audit_data.py`: `test_qa10_nested_infranode_under_location_ok`: the chain infraNode → infraNode → Location does NOT trigger "root without location"
  - `tests/test_generators.py`: `test_deployment_solution_view_includes_infra_from_map`: the deployment solution view includes infra elements from deployment_map
- [x] Mark completed

---

### Task 5: End-to-End Validation and Regression Protection
Tie all the defects found and fixed into an end-to-end check. Add post-generation structural validation of topology.c4: walk the real tree and catch invariant violations. Make sure that all 561+ tests pass.

- [x] Add to `archi2likec4/pipeline.py`, after the generation of `deployment/topology.c4` (line 506), a call to `_validate_deployment_tree(deployment_nodes)` that checks invariants on the final tree: (a) all leaf nodes (infraSoftware/dataStore) have no children; (b) no two nodes in the tree have the same archi_id; (c) all c4_id are unique within each nesting level (sibling uniqueness); (d) qualified paths do not contain `..` (double dot from an empty subdomain/prefix)
- [x] Place the function `_validate_deployment_tree()` in `archi2likec4/builders/deployment.py`. It takes `list[DeploymentNode]` and returns `list[str]` (a list of violation descriptions). In the pipeline, log each violation as `logger.warning`
- [x] Run `python -m pytest tests/ -x -q` and make sure that all tests pass after all changes from Tasks 1–4
- [x] Run the converter on real data (`python3 -m archi2likec4`) and check that: (a) no new WARNINGs appeared; (b) topology.c4 did not change structurally (the diff is minimal or empty); (c) AUDIT.md contains no new QA-10 incidents (if it does, analyze whether these are real problems or false positives)
- [x] Run `python -m ruff check archi2likec4/ --select E,F,W` and fix all warnings
- [x] Mark completed
