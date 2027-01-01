# Custom Views: how to build arbitrary architecture slices

LikeC4 lets you create arbitrary views that show any slice of the model: by tags, by scope, by an explicit list of elements. This is a powerful tool for answering specific questions: "what is in PCI-DSS scope?", "who owns the data?", "which systems will a failure of X affect?".

## When a custom view is needed

- Regulatory audit (PCI-DSS, PII, SOX scope)
- Blast radius analysis (what breaks when system X fails?)
- Data ownership / data flow
- Team topology (which systems belong to which team?)
- Migration scope (what will the migration affect?)

## Construction techniques

### 1. Explicit include: explicit list of elements

The simplest and most predictable way. You list the elements and relationships you need:

```
view my_custom_view {
  title 'My Custom Slice'
  include bank.business.payments.payment_hub
  include bank.business.products.core_banking
  include bank.business.payments.payment_hub -> bank.business.products.core_banking
  autoLayout TopBottom
}
```

### 2. Kind filter: filter by element type

```
view all_external {
  title 'All External Systems'
  include * where kind is externalSystem
  autoLayout TopBottom
}
```

### 3. Tag filter: filter by tag

```
view critical_systems {
  title 'Tier-1 Critical Systems'
  include * where tag is #critical
  autoLayout TopBottom
}
```

### 4. Scope + wildcard: all descendants of an element

```
view payments_deep {
  title 'Payments — Full Depth'
  include bank.business.payments.**
  autoLayout TopBottom
}
```

### 5. Relationship includes: show relationships

```
// All incoming and outgoing relationships of an element
include -> bank.business.payments.payment_hub ->

// Outgoing only
include bank.business.payments.payment_hub -> *

// A specific relationship
include bank.business.payments.payment_hub -> bank.business.products.core_banking
```

### 6. Style overrides: visual highlighting

```
style bank.business.payments.card_processing {
  color red
  border solid
}
```

## Examples in the model

See `views/compliance.c4`:
- **custom_pci** — PCI-DSS scope (cardholder data environment)
- **custom_data_ownership** — data ownership map

## Recipe: creating a new custom view

1. Define the question that the view answers
2. Make a list of the elements that need to be shown
3. Add the relationships between them (`include A -> B` or `include -> A ->`)
4. If needed, highlight key elements with `style`
5. Choose a layout: `autoLayout TopBottom` or `autoLayout LeftRight`
6. Give the view a meaningful name with the `custom_` prefix
