# Design

How the converter works and why it works that way. For usage see the [README](../README.md).

## Pipeline

```
parse -> build -> validate -> generate
```

| Phase | Module | Result |
|---|---|---|
| Parse | `parsers.py` | `ParseResult`: elements, relationships and diagrams as dataclasses |
| Build | `builders/` | `BuildResult`: systems, domains, integrations, deployment tree |
| Validate | `pipeline._validate` | Number of warnings and errors |
| Generate | `generators/`, `maturity/` | Files |

Each phase takes the result of the previous one. There is no global state, so two conversions in one process do not affect each other. `pipeline.convert()` is the public API and never exits the process. `pipeline.main()` is the command line and translates exceptions into exit codes.

Input is parsed with `defusedxml`, because a model comes from a repository that other people write to.

## Decisions

### The name and the diagrams define the hierarchy, not folders

People file elements in Archi folders as they like, so folders say little about the architecture. A component is a system, and a dot in its name makes it a subsystem of the part before the dot. The domain comes from the diagrams under `functional_areas/`, because placing a system on a domain diagram is a deliberate act.

Folders matter in these cases: `functional_areas/<domain>/<subdomain>`, `trash`, `!External_services` (tag `#external`), the folder of systems to review (`trash_folder`, tag `#to_review`), and functions that are not composed into a component, which go to the component in their folder.

### Interfaces are not elements

An ApplicationInterface becomes a link and a metadata value of its system. A relation to the interface becomes a relation to the system. Hundreds of API elements would hide the systems, and the contracts are better kept in OpenAPI files.

### One relation per pair of systems

All flows between two systems are merged into one arrow, whatever subsystems they start from. When a component with many dotted children is really a platform of separate services, one arrow hides everything. `promote_children` turns such children into systems. The converter warns about parents with ten or more children.

### A relation to a promoted parent goes to every child

After promotion the parent is gone, but the model still has relations to it. Dropping them loses data. Sending them to one child would be a lie. So they go to all children. Functions of the parent are reported as orphans, because there is no honest place for them.

### Identifiers have no hyphens

`make_id()` produces `[a-z][a-z0-9_]*`. LikeC4 reads `a-b` as a subtraction. Cyrillic names are transliterated. A clash gets the suffix `_2`.

### Deployment uses the LikeC4 deployment model

Infrastructure nests by AggregationRelationship. Where the model has none, nesting drawn on a `deployment_architecture.*` diagram is used. A component is placed on a node by a Realization or Assignment relationship.

`instanceOf` is generated only inside servers, virtual machines and namespaces. A system attached to a network segment or to a software element is not placed, and the report shows it as `GAP-ZONE`. Attach the system to the server that runs the software.

### Views list levels one by one

Generated deployment views use `include path.*` for each level, because `.**` does not work in LikeC4 deployment views.

### The output directory is disposable

Every run deletes it, so a renamed system leaves no old file behind. To make this safe, the converter writes a marker file and refuses to delete a directory without it, the current directory, the home directory and anything directly under the root.

## Known limitations

- ApplicationService is not resolved. Integrations drawn to a service instead of a component or interface are lost ([#51](https://github.com/Lenivvenil/archi2likec4/issues/51)).
- Diagrams in a trash folder under `functional_areas/<domain>` still count for the domain ([#56](https://github.com/Lenivvenil/archi2likec4/issues/56)).
- Data objects and solution diagrams produce no output. Release 1.3.0 generated views from them. Their generators in `generators/entities.py` and `generators/views.py` are kept and tested, but the pipeline does not call them.
- Unknown keys in the configuration are logged and ignored, also in strict mode ([#87](https://github.com/Lenivvenil/archi2likec4/issues/87)).

## Tests

| Where | What it checks |
|---|---|
| `tests/test_*.py` | Modules in isolation, with coverage of at least 90% including branches |
| `tests/e2e/` | The installed command on `examples/webshop`: files, exit codes, the web UI over HTTP. LikeC4 validates the output, and the model it reads is compared with the source |
| CI job `reference-model` | `reference-model/` builds with LikeC4 |
