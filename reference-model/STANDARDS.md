# Principles and Standards of the LikeC4 Architecture Model

This document is the primary source for preparing, reviewing and evolving an architecture model in LikeC4 format. It covers models that are written by hand, such as this reference model. The output of the archi2likec4 converter shares the naming and the styles but is organised differently: it has no `domainGroup` level, and relations between systems are in `systems/<id>/model.c4`, not in `integrations.c4`.

---

## 1. Philosophy: why the model is needed

### The model is living documentation, not a picture

An architecture model in LikeC4 is **code** that is versioned, reviewed and validated. It is not drawn in a visual editor and not exported to PNG to be pasted into Confluence. The model lives in a git repository next to the code and CI/CD.

**Why this matters:**
- A picture is out of date the moment it is created. Code is updated as part of the workflow.
- A Visio/Draw.io diagram has no semantics: it is a set of rectangles. A LikeC4 model knows that `payment_hub` is a `system`, not just a blue rectangle.
- The model lets you generate many views from a single data source. One edit in the model updates all diagrams.

### Single source of truth (architecture-as-code)

Each architecture element is described **exactly once** in the model. Views are projections of the model, not duplicated data. If a system is described in `model/domains/payments.c4`, its properties are not repeated in view files.

### Navigation instead of one big canvas

An architecture model is a **navigable tree**, not one giant diagram. The user starts from the landscape (30,000 ft) and drills down through `navigateTo` to the level of detail they need.

```
Landscape (L1-L3)
  └── navigateTo → Domain view (integrations)
        └── navigateTo → System view (functional architecture L3-L5)
              └── navigateTo → System deployment view (infrastructure)
```

**Rule:** no view may contain >25 elements. If it has more, decompose it into nested views.

---

## 2. Element hierarchy

The model uses a 5-level element hierarchy. Each level has its own `kind` in the specification.

### Level table

| Level | Kind | Purpose | Example | Source in ArchiMate |
|---------|------|-----------|--------|---------------------|
| L1 | `domainGroup` | Group of domains: a top-level functional area | Business, Support, Technology | Grouping / Folder |
| L2 | `domain` | Business domain: a cohesive area of responsibility | Channels, Payments, Risk | Grouping / Folder |
| L3 | `system` | Application system: a deployable product | Core Banking, Payment Hub | ApplicationComponent |
| L4 | `subsystem` | Subsystem / module: a large functional block inside a system | Accounts Module, GL Module | ApplicationComponent (nested) |
| L5 | `appFunction` | Application function: an atomic business operation | Open Account, Calculate Balance | ApplicationFunction |

### When to use each level

**L1 → L2 (domainGroup → domain):**
Always present. Every system belongs to exactly one domain. Domains are grouped into domain groups by business logic (business / support / technology).

**L3 (system):**
Always present. A system is something that has a name, an owning team and can be deployed independently. If something cannot be deployed separately, it is a subsystem, not a system.

**L4 (subsystem):**
Used when a system contains >1 distinguishable module. Examples:
- A monolith with modules (Core Banking → Accounts, GL, Customer)
- A set of microservices inside one product (Payment Hub → Orchestrator, Clearing, SWIFT Adapter)

**Rule:** if a system has nested ApplicationComponents in ArchiMate, they become subsystems.

**L5 (appFunction):**
Used when a subsystem (or a system without subsystems) has explicit business functions. Examples:
- Accounts Module → Open Account, Close Account, Freeze Account
- Clearing Engine → Calculate Net Position, Generate Settlement File

**Rule:** if a component has ApplicationFunctions in ArchiMate, they become appFunctions.

### What is NOT a hierarchy level

- **Databases, queues, storage** are neither subsystem nor appFunction. They are deployment artifacts. They are described in the deployment model as `instanceOf`, or as `dataStore` / `dataEntity` in the data layer.
- **Technical components** (rate limiter, auth middleware) are a subsystem if they have business meaning. Otherwise they are an implementation detail that the architecture model does not need.

### Full hierarchy example

```likec4
model {
  bank = enterprise 'Demo Bank' {
    business = domainGroup 'Business' {                      // L1
      payments = domain 'Payments' {                         // L2
        payment_hub = system 'Payment Hub' {                 // L3
          // ... subsystems and functions in the extend file
        }
      }
    }
  }
}

// systems/payment_hub/model.c4
model {
  extend bank.business.payments.payment_hub {
    orchestrator = subsystem 'Payment Orchestrator' {        // L4
      validate_payment = appFunction 'Validate Payment' {}   // L5
      route_payment = appFunction 'Route Payment' {}         // L5
      execute_payment = appFunction 'Execute Payment' {}     // L5
    }
    clearing = subsystem 'Clearing Engine' {                 // L4
      calc_net = appFunction 'Calculate Net Position' {}     // L5
      gen_settlement = appFunction 'Generate Settlement' {}  // L5
    }
    swift_adapter = subsystem 'SWIFT Adapter' {              // L4
      format_mt103 = appFunction 'Format MT103' {}           // L5
      send_fin = appFunction 'Send FIN Message' {}           // L5
    }
  }
}
```

---

## 3. Visual language

### Principle: every kind is visually distinguishable

On any view the user must be able to tell a system from a subsystem, and a subsystem from an appFunction, **without a legend**. This is achieved by combining three parameters: **color**, **shape**, **size**.

### Visual assignment table

| Kind | Color | Shape | Size | Rationale |
|------|-------|-------|------|-------------|
| `domainGroup` | `amber` | `rectangle` | `large` | Warm, grouping, large: the structural container is obvious at once |
| `domain` | `secondary` | `rectangle` | — | Neutral gray-blue: structure, not an accent |
| `system` | `primary` | `rectangle` | — | Primary blue: the main object of attention |
| `subsystem` | `indigo` | `rectangle` | — | Deeper = cooler; differs from primary in saturation |
| `appFunction` | `slate` | `rectangle` | `small` | The smallest and most muted: a leaf of the tree |
| `externalSystem` | `muted` | `rectangle` | — | Clearly external: pale, not ours |
| `dataEntity` | `data-green` | `document` | — | Data = green; document shape, not a rectangle |
| `dataStore` | `gray` | `cylinder` | — | Storage = cylinder, the classic database metaphor |
| `actor` | `green` | `person` | — | A human: person shape |

### Contrast rules

1. **Adjacent hierarchy levels do not share a color.** L3 (primary) ≠ L4 (indigo) ≠ L5 (slate).
2. **Shape distinguishes category.** Applications = rectangle. Data = document/cylinder. People = person.
3. **Size distinguishes depth.** domainGroup = large. appFunction = small. The rest = default.
4. **External = muted.** Everything that is not ours (external systems, actors, the central bank, Visa) uses muted colors.

### Custom colors

The converter defines its own palette for precise control:

```likec4
specification {
  color archi-app #7EB8DA       // Light blue: application systems
  color archi-app-light #BDE0F0 // Pale blue: subsystems
  color archi-data #F0D68A      // Yellow: data
  color archi-store #B0B0B0     // Gray: storage
  color archi-tech #93D275      // Green: infrastructure
}
```

**Rule:** if the built-in LikeC4 colors do not give enough contrast, define a custom color with a hex value.

### Relationships

| Type | Color | Line | Head | When |
|-----|-------|------|------|-------|
| `sync` | `green` | `solid` | `normal` | REST, gRPC, JDBC: request-response |
| `async` | `amber` | `dashed` | `open` | Kafka, RabbitMQ — fire-and-forget |
| `publishes` | `amber` | `dashed` | `open` | Publishing events to a broker |
| `subscribes` | `green` | `dotted` | `diamond` | Subscribing to events |
| `owns` | `primary` | `dotted` | `diamond` | Data ownership (golden source) |
| `reads` | `muted` | `dotted` | `open` | Reading data owned by others (CDC, API) |
| `writes` | `red` | `dotted` | `normal` | Writing to data owned by others |
| `persists` | `gray` | `dashed` | `normal` | dataStore → dataEntity |

---

## 4. View types and their purpose

Each view answers a specific question. If the question has not been formulated, the view is not needed.

### 4.1 Landscape (index)

**Question:** "What does our IT landscape consist of?"

**Audience:** CTO, new employee, external auditor.

**What it shows:**
- All domain groups, domains and systems (L1 → L2 → L3)
- External actors (customer, operator)
- External systems (central bank, Visa, SWIFT)
- Key relationships between groups

**What it does NOT show:** subsystems, appFunctions, data entities, deployment.

**navigateTo:** each domain links to its domain view.

```likec4
views {
  view index {
    title 'Demo Bank — System Landscape'
    include bank
    include bank.business
    include bank.business.*          // domains
    include bank.business.*.*        // systems inside domains
    include bank.support
    include bank.support.*
    include bank.support.*.*
    include bank.tech
    include bank.tech.*
    include bank.tech.*.*
    include customer, operator, cbr, visa, swift
    include customer -> bank.business.channels.*
    include operator -> bank.business.channels.*
    // navigateTo to domain views
    include bank.business.payments with { navigateTo domain_payments }
    autoLayout TopBottom
  }
}
```

### 4.2 Domain view: integration architecture

**Question:** "How do the systems of this domain interact with the rest of the world?"

**Audience:** domain architect, team lead, analyst.

**What it shows:**
- All systems of the domain
- ALL incoming relationships (who calls our systems)
- ALL outgoing relationships (whom our systems call)
- External counterpart systems

**What it does NOT show:** system internals (subsystems), internal relationships of other domains.

**navigateTo:** each system links to its system view.

**Scope:** always bound to a specific domain through `view X of {path}`.

```likec4
views {
  view domain_payments of bank.business.payments {
    title 'Payments — Integration Architecture'
    include *                                    // all systems of the domain
    include -> bank.business.payments.* ->       // all incoming/outgoing
    // navigateTo to system views
    include bank.business.payments.payment_hub with { navigateTo system_paymenthub }
    include bank.business.payments.card_processing with { navigateTo system_cardprocessing }
    autoLayout TopBottom
  }
}
```

**Why exactly "integration architecture":** this view shows the contracts between domains. The domain architect sees all dependency points: who depends on them and whom they depend on.

### 4.3 System view: functional architecture

**Question:** "What is inside this system? Which modules and functions does it consist of?"

**Audience:** team lead, developer, new engineer on the team.

**What it shows:**
- Subsystems (L4) inside the system
- Application functions (L5) inside subsystems
- Internal relationships between subsystems
- Incoming/outgoing relationships of the system (but NOT the internals of its neighbors)

**What it does NOT show:** deployment, data entities, internals of other systems.

**Scope:** `view X of {domain}.{system}`.

```likec4
views {
  view system_paymenthub of bank.business.payments.payment_hub {
    title 'Payment Hub — Functional Architecture'
    include *                                        // subsystems + appFunctions
    include -> bank.business.payments.payment_hub -> // external relationships
    autoLayout TopBottom
  }
}
```

**Completeness criterion:** if a system view shows only the system itself with no nested elements, the model is incomplete. Every system must be decomposed at least to L4.

### 4.4 System deployment view: where the system is deployed

**Question:** "What infrastructure does this particular system run on?"

**Audience:** DevOps, SRE, on-call engineer.

**What it shows:**
- Only the infrastructure nodes that host components of this system
- The path: site → segment → cluster → namespace/VM → instance

**What it does NOT show:** neighboring systems, the whole data center, other namespaces.

**Scope:** per-system. File: `systems/{id}/deployment.c4`.

```likec4
// systems/payment_hub/deployment.c4

deployment {
  extend prod.dc1.app.k8s.ns_payments {
    instanceOf bank.business.payments.payment_hub.orchestrator
    instanceOf bank.business.payments.payment_hub.clearing
    instanceOf bank.business.payments.payment_hub.swift_adapter
  }
  extend prod.dc1.data {
    instanceOf bank.business.payments.payment_hub.payment_db
    instanceOf bank.business.payments.payment_hub.payment_queue
  }
}

views {
  deployment view paymenthub_deployment {
    title 'Payment Hub — Production Deployment'
    include prod.dc1.app.k8s.ns_payments.*
    include prod.dc1.data.pg_cluster.*
    include prod.dc1.data.kafka.*
    autoLayout TopBottom
  }
}
```

**Why per-system and not the whole data center:** an on-call engineer at 3 a.m. must see only what relates to their system. An overview of the whole data center is a separate view for the infrastructure team.

### 4.5 Deployment overview: infrastructure overview

**Question:** "What does our infrastructure look like as a whole?"

**Audience:** infrastructure team, CISO, auditor.

**What it shows:**
- All environments (prod, staging)
- All sites (data centers)
- All segments, clusters, servers

**LikeC4 limitation:** the `.**` operator does not work in deployment views. Use a star-chain:

```likec4
views {
  deployment view deployment_overview {
    title 'Deployment Architecture'
    include prod
    include prod.*                    // sites
    include prod.dc1.*               // segments
    include prod.dc1.app.*           // clusters
    include prod.dc1.app.k8s.*       // namespaces
    include prod.dc1.data.*          // storage
    include prod.dc1.dmz.*           // DMZ nodes
    include prod.dc1.mgmt.*          // monitoring
    autoLayout TopBottom
  }
}
```

### 4.6 Custom views: arbitrary slices

**Question:** any question that the standard views do not cover.

**Examples:**
- "What is in PCI-DSS scope?"
- "Who owns which data?"
- "What breaks if Payment Hub goes down?" (blast radius)
- "Which systems process PII?"

**Construction techniques:**

| Technique | Syntax | When |
|---------|-----------|-------|
| Explicit list | `include system_a, system_b` | You know exactly what to show |
| Filter by kind | `include * where kind is system` | All elements of one type |
| Filter by tag | `include * where tag is #pci_dss` | Semantic slice |
| Wildcard descendants | `include bank.business.payments.**` | Everything inside the scope |
| Element relationships | `include -> payment_hub ->` | Blast radius |
| Style overlay | `style system_x { color red }` | Visual highlighting |

```likec4
// Example: PCI-DSS scope
views {
  view custom_pci {
    title 'PCI-DSS Scope'
    include * where tag is #pci_dss
    include visa
    include -> visa ->
    style * where tag is #pci_dss {
      color red
      border solid
    }
    autoLayout TopBottom
  }
}
```

**Naming rule:** custom views have the `custom_` prefix.

---

## 5. Deployment model

### Deployment node hierarchy

```
environment (prod, staging, dev)
└── site (= data center / location)
    └── segment (DMZ, Application, Data, Management)
        └── cluster / server (k8s, physical server, hypervisor)
            └── namespace / vm (k8s namespace, virtual machine)
                └── instanceOf (instance of a model element)
```

**Rule:** site = data center. This is one level, not two. If you have one location with one data center, it is one site.

### Deployment node kinds

| Kind | Notation | Style | When |
|------|----------|-------|-------|
| `environment` | Environment | primary | prod, staging, dev |
| `site` | Site / Data Center | secondary, dashed | DC-1 Moscow, DC-2 SPb |
| `segment` | Network Segment | amber, dotted | DMZ, App Zone, Data Zone |
| `cluster` | Cluster | indigo | k8s cluster, DB cluster |
| `server` | Physical Server | slate | Dell R750, bare metal |
| `vm` | Virtual Machine | indigo, multiple | vm-web-01, vm-app-02 |
| `namespace` | Namespace | sky, dashed | k8s namespace |
| `storage` | Storage | gray, storage shape | Oracle RAC, PostgreSQL |
| `infraSoftware` | Infrastructure Software | gray | Kafka, Prometheus, Vault |

### Separation principle: infrastructure apart from applications

**Infrastructure files** (`infrastructure/*.c4`) describe ONLY the topology: environments, sites, segments, clusters, servers. No `instanceOf`.

**Per-system files** (`systems/{id}/deployment.c4`) describe ONLY the placement: `extend` of an infrastructure node + `instanceOf` of model elements.

```
infrastructure/
├── environments.c4      # deployment { environment prod {} }
└── dc1_moscow.c4        # deployment { extend prod { dc1 = site ... } }

systems/payment_hub/
└── deployment.c4        # deployment { extend prod.dc1.app.k8s.ns_payments { instanceOf ... } }
```

**Why:** infrastructure changes rarely and is shared by everyone. System placement changes often and belongs to the system's team.

### System tags for deployment

Every system automatically gets the tag `#system_{system_c4_id}`. All nested elements (subsystems, appFunctions) inherit this tag. This makes it possible to filter deployment views by system.

---

## 6. Relationships

### Principles

1. **A relationship is described once, from the source.** `payment_hub -> core_banking`, not the other way round.
2. **Every relationship has a label (what it does) and a technology (how).** A relationship without technology is incomplete.
3. **Inter-system relationships live in `integrations.c4`.** Intra-system ones live in `systems/{id}/model.c4`.
4. **The relationship type determines the visual style.** sync = solid green, async = dashed yellow.

### Format

```likec4
// Inter-system
bank.business.payments.payment_hub -[sync]-> bank.business.products.core_banking 'Debit/credit operations' {
  technology 'gRPC, Protobuf'
}

// Asynchronous through a broker
bank.business.payments.payment_hub -[async]-> bank.support.risk.aml 'AML screening' {
  technology 'Kafka, Avro'
}

// Data
bank.business.products.core_banking -[owns]-> bank.do_customer 'Golden Source'
bank.tech.analytics.dwh -[reads]-> bank.do_transactions 'CDC replication' {
  technology 'Debezium'
}
```

### What is NOT a relationship in the model

- Network routes (L3/L4): this is deployment, not the model
- Internal calls inside one subsystem: too detailed
- Build dependencies (Maven, npm): not an architectural level

---

## 7. Metadata and tags

### Required metadata

| Field | Where | Why |
|------|-----|-------|
| `metadata.archi_id` | All elements | Traceability to the source ArchiMate |
| `description` | All elements | Short description of the purpose |
| `technology` | Systems, relationships | Technology stack |

### Length limits

- `description` on system/subsystem: **max 500 characters**
- `description` on appFunction: **max 300 characters**
- If the text is longer, it is truncated with `...`

### Standard tags

| Tag | Purpose |
|-----|-----------|
| `#system_{id}` | System auto-tag (for deployment filtering) |
| `#critical` | Tier-1, SLA 99.99% |
| `#pci_dss` | In PCI-DSS audit scope |
| `#pii` | Processes personal data |
| `#golden_source` | Sole owner of the data |
| `#deprecated` | Being decommissioned |
| `#planned` | Planned, not yet in production |
| `#external` | External system |
| `#to_review` | Requires architect review |

---

## 8. File structure

```
output/
├── specification.c4                         # Kinds, colors, relationships, tags
├── model/
│   └── domains/
│       └── {domain_id}.c4                   # Domain + systems (L1-L3)
├── systems/
│   └── {system_id}/
│       ├── model.c4                         # extend: subsystems + functions (L4-L5) + relationships
│       └── deployment.c4                    # extend infra: instanceOf + per-system deployment view
├── infrastructure/
│   ├── environments.c4                      # deployment { environment prod {} }
│   └── {site_id}.c4                         # Site topology (segments, clusters, servers)
├── views/
│   ├── landscape.c4                         # index view (L1-L3)
│   ├── domains/
│   │   └── {domain_id}/
│   │       ├── functional.c4                # Domain functional view
│   │       └── integration.c4               # Domain integration view
│   ├── deployment-architecture.c4           # Deployment overview (all sites)
│   └── custom/                              # Custom views (PCI-DSS, data ownership, etc.)
│       └── {name}.c4
├── MATURITY.md                              # GAP-based quality report
└── maturity.json                            # Machine-readable maturity data
```

### File naming rules

- All names are in `kebab-case`
- Domains: `model/domains/{domain_c4_id}.c4`
- Systems: `systems/{system_c4_id}/model.c4` and `deployment.c4`
- Views: `views/domains/{domain_c4_id}/functional.c4`

### Identifier naming rules (c4 id)

- Only `[a-z][a-z0-9_]*`: lowercase letters, digits, underscores
- **No hyphens**: LikeC4 parses them as a minus sign
- Generated from names through transliteration and normalization

---

## 9. Model quality checklist

### Structure
- [ ] Every element kind is visually distinguishable (color + shape + size)
- [ ] No two kinds with the same color appear on one view
- [ ] Every system is decomposed at least to L4 (subsystem)
- [ ] Systems with >3 subsystems contain appFunctions (L5)

### Views
- [ ] Landscape (index) shows L1 → L2 → L3
- [ ] Every domain has an integration view
- [ ] Every system has a functional view (shows down to L5)
- [ ] Every system has a per-system deployment view
- [ ] `navigateTo` connects: landscape → domain → system
- [ ] No view contains >25 elements

### Relationships
- [ ] All inter-system relationships have `technology`
- [ ] Every relationship has a label (what it does)
- [ ] No duplicate relationships (one relationship = one direction)
- [ ] The relationship type (sync/async) matches the real protocol

### Deployment
- [ ] Infrastructure files do not contain `instanceOf`
- [ ] Per-system deployment files contain `instanceOf` + targeted view
- [ ] Deployment overview uses star-chain includes
- [ ] All systems are placed in at least one environment

### Metadata
- [ ] All elements have `description`
- [ ] All systems have `technology`
- [ ] All systems have the `#system_{id}` tag
- [ ] `likec4 build` passes without errors and without unresolved references

---

## 10. Anti-patterns

### Do not do this

| Anti-pattern | Why it is bad | The right way |
|-------------|-------------|---------------|
| One giant view with all systems and relationships | Unreadable, >50 elements | Decompose into landscape + domain + system views |
| Database as a subsystem (`core_db = subsystem 'Core DB'`) | A database is infrastructure, not a business function | `core_db` → deployment model as a storage node |
| Color = owning team | Color must show the type, not the org structure | Use tags and metadata for ownership |
| Dynamic views for sequence diagrams | A weak substitute for PlantUML, which analysts already write | Use PlantUML for sequences |
| `integration_map`: all systems with all relationships | A spider web, nothing is visible | Domain-scoped integration views |
| One deployment view = the whole data center | Useless for the on-call engineer | Per-system deployment views |
| `technology` empty on relationships | Impossible to understand how systems communicate | Always specify the protocol |
| Duplicating the description in view and model | Drift is inevitable | Description only in the model, views are projections |
