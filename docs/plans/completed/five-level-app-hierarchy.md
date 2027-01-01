# Plan: Five-Level Application Component Hierarchy

## Overview
We introduce a five-level hierarchy of application components: L1 domain → L2 subdomain → L3 system (context) → L4 subsystem (container) → L5 application function (component). Currently the subdomain level is missing: systems sit directly under domains. The new level is introduced as the LikeC4 kind `subdomain`, is detected from the folder nesting `diagrams/functional_areas/{domain}/{subdomain}/` (or through a naming pattern in ApplicationComponent), and is built into the data model, builder and generator.

## Validation Commands
- `python -m pytest tests/ -x -q`
- `python -m ruff check archi2likec4/ --select E,F,W`
- `python -c "from archi2likec4 import pipeline; print('import ok')" `

---

### Task 1: Define Subdomain Data Model and Detection Strategy
Add the dataclass `Subdomain` to `models.py` and define the data source for subdomains in the Archi XML.
- [x] Read `archi2likec4/models.py` and add `@dataclass class Subdomain` with the fields: `c4_id: str`, `name: str`, `domain_id: str`, `system_ids: list[str]` (by analogy with `System`)
- [x] In `archi2likec4/models.py`, add `Subdomain` to `__all__` / exports next to `System`, `Domain`
- [x] Read `archi2likec4/parsers.py`, find how the `functional_areas/{domain}/` folders are scanned, and determine which structure is used for subdomains: nested folders `{domain}/{subdomain}/` or the naming pattern `Parent.Child` in ApplicationComponent at the domain level
- [x] In `archi2likec4/parsers.py`, add subdomain extraction: collect the intermediate folder level (`functional_areas/{domain}/{subdomain}/`) into a new `ParsedSubdomain(archi_id, name, domain_folder, component_ids)`; if there are no nested folders, document the fallback (subdomain = domain, the level is skipped)
- [x] Add `parsed_subdomains: list[ParsedSubdomain]` to the `ParseResult` NamedTuple
- [x] Add/update tests for the above changes (`tests/test_parsers.py`: test `test_subdomain_folder_extraction` with a dummy XML tree with two folder levels)
- [x] Mark completed

---

### Task 2: Update Builder — Assign Systems to Subdomains
In `archi2likec4/builders.py`, after the domain of a system is determined, determine the subdomain and build the path `domain.subdomain.system`.
- [x] Read `archi2likec4/builders.py`, the domain-assignment block (functions at ~lines 641–733), and understand the current `c4_path = f"{domain_id}.{system_id}"`
- [x] Add `subdomain_systems: dict[str, list[str]]` and `subdomains: list[Subdomain]` to the `BuildResult` NamedTuple
- [x] In the builder: after domain-assignment Passes 1–3, add Pass 4, subdomain assignment: for each system, find the subdomain from `parsed_subdomains` (check whether the system's `archi_id` is in the subdomain's `component_ids`)
- [x] Recalculate `system.c4_path` with the subdomain: `domain_id.subdomain_id.system_id` (if there is a subdomain) or keep `domain_id.system_id` (fallback without a subdomain)
- [x] Recalculate the paths of dependent elements (`Subsystem.c4_path`, `AppFunction.c4_path`, `Integration`, `DataAccess`). They are built from `system.c4_path`, so they should inherit the new path automatically; check this and update explicitly if needed
- [x] Add/update tests (`tests/test_builders.py`): `test_system_assigned_to_subdomain`, `test_system_without_subdomain_falls_back`, `test_integration_path_includes_subdomain`)
- [x] Mark completed

---

### Task 3: Update LikeC4 Specification — Add `subdomain` Kind
Add `subdomain` to `specification.c4` (color, style, icon) by analogy with `domain` and `system`.
- [x] Read `archi2likec4/generators.py`, find the block that generates `specification.c4` (the `specification { ... }` block)
- [x] Add `element subdomain` with a color (for example, amber/secondary between domain and system), the style `shape: rectangle`, and an icon by analogy with `domain`
- [x] Read the templates/strings for `domain` (how `domain` is rendered in `domains/{id}.c4`) and create a similar template for `subdomain` inside a domain
- [x] Make sure that `subdomain` is added to the README/specification comments next to the other kinds
- [x] Add/update tests (`tests/test_generators.py`): `test_specification_contains_subdomain_kind`)
- [x] Mark completed

---

### Task 4: Update Generator — Render Subdomains in Domain Files
Change the rendering of `domains/{id}.c4`: wrap systems in a subdomain block if a subdomain is assigned.
- [x] Read `archi2likec4/generators.py`, find the function that generates `domains/{id}.c4` (the block that iterates over the systems of a domain)
- [x] Add grouping of systems by subdomain: if a domain has subdomains, first render `{subdomain_id} = subdomain "{subdomain_name}" { ... }` with the systems of that subdomain inside; render systems without a subdomain directly in the domain (fallback)
- [x] Check that `systems/{id}.c4` (subsystems and functions) needs no changes: the paths are already recalculated in Task 2; fixed `generate_system_detail_c4`: the path is now `domain.subdomain.system` if a subdomain is assigned
- [x] Check `relationships.c4`: integration paths now include the subdomain, make sure that they are rendered correctly
- [x] Check the `solutions/` views: element paths in solution views must use the updated `c4_path`
- [x] Add/update tests (`tests/test_generators.py`): `test_domain_file_contains_subdomain_block`, `test_system_nested_in_subdomain`, `test_system_without_subdomain_at_domain_root`)
- [x] Mark completed

---

### Task 5: Update AUDIT and QA — Propagate Subdomain Awareness
Update the diagnostics (QA incidents) and the Web UI to show the new hierarchy level.
- [x] Read `archi2likec4/audit_data.py`, find QA-1 (unassigned systems) and QA-6 (orphan functions); check that the paths of systems with subdomains get into the reports correctly
- [x] Update `archi2likec4/i18n.py`: add the keys `subdomain`, `subdomain_plural`, `l2_subdomain_label` to the Russian and English catalogs
- [x] Read `archi2likec4/web.py`, find the blocks where the `domain → system` hierarchy is shown in `/hierarchy` and the dashboard; add the subdomain level to the tree
- [x] Update `tests/helpers.py` (`MockBuilt`): add the defaults `subdomains=[]` and `subdomain_systems={}` to `MockBuilt`
- [x] Update `tests/test_audit_data.py` if there are tests that depend on the structure of `BuildResult`
- [x] Add/update tests (`tests/test_web.py`): `test_hierarchy_page_shows_subdomain_level`)
- [x] Mark completed

---

### Task 6: Integration, Cleanup, and Documentation
Connect all components, remove TODOs, update the documentation and the example config.
- [x] Run the full test suite `python -m pytest tests/ -x -q`; fix all failures
- [x] Read `.archi2likec4.example.yaml` and add an example `subdomain_overrides` section (by analogy with `domain_overrides`) if manual binding of a system to a subdomain is needed
- [x] Read `README.md` and update the section on the element hierarchy (add an L2 subdomain row)
- [x] Read `CHANGELOG.md` and add an entry to `[Unreleased]` about the new subdomain level
- [x] Remove all TODO/FIXME added in Tasks 1–5
- [x] Run `python -m ruff check archi2likec4/ --select E,F,W` and fix the warnings
- [x] Mark completed
