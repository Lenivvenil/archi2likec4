# Example: Webshop

A small fictional online shop, stored the way [coArchi](https://github.com/archimatetool/archi-modelrepository-plugin) stores an Archi model: one XML file per element, relationship and diagram. The end-to-end tests in `tests/e2e/` convert it and compare the result with the tables below.

```bash
cd examples/webshop
archi2likec4 model output
cd output && npx likec4 start
```

`.archi2likec4.yaml` switches the reports to English and needs PyYAML (`pip install pyyaml`).

## What each part of the model becomes

| In Archi | In LikeC4 |
|---|---|
| Folders `functional_areas/Sales` and `functional_areas/Operations` with diagrams | Domains `sales` and `operations` |
| Folder `functional_areas/Sales/Online` | Subdomain `sales.online` |
| Component `Webshop` | System `sales.online.webshop` |
| Components `Webshop.Cart` and `Webshop.Checkout` | Subsystems of `webshop`: a dot in the name means a subsystem |
| Functions `Search products` and `Place order` in the folder of `Webshop` | Functions of `webshop` |
| Flow from `Webshop.Checkout` to the interface `Warehouse.API` | Relation `webshop -> warehouse`: the interface belongs to its system |
| Component `Payment Provider` in the folder `!External_services` | System with the tag `#external` |
| Component `Payment Provider` on no `functional_areas` diagram | Assigned to `sales` by `domain_overrides`, otherwise it would be `unassigned` |
| Location `DC North` with two nodes, PostgreSQL inside one of them | Deployment tree `prod.dc_north`, one file per site |
| Realization from a node to a component | `instanceOf` in `systems/<system>/deployment.c4` |
| Component `Legacy Shop` in a folder named `trash` | Skipped |

## What the maturity report finds

The model has deliberate gaps. `Webshop` scores 100. `CRM` scores lowest: it is not deployed anywhere, has no description and no parts.
