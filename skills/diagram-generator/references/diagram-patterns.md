# Diagram Patterns

Use these small patterns as syntax reminders. Replace every label with sanitized, user-relevant text.

## Flowchart with a trust boundary

```mermaid
flowchart LR
  actor["User"] --> gateway["Validated request"]
  subgraph trusted["Trusted service boundary"]
    gateway --> service["Service"]
    service --> store[("Data store")]
  end
```

## Sequence with an alternative

```mermaid
sequenceDiagram
  participant Client
  participant Service
  participant Store
  Client->>Service: Request
  Service->>Store: Read record
  alt Record is authorized
    Store-->>Service: Record
    Service-->>Client: Response
  else Access is denied
    Service-->>Client: Error
  end
```

## State transition

```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Reviewed: review
  Reviewed --> Approved: approve
  Reviewed --> Draft: revise
  Approved --> [*]
```

## Evidence-to-claim graph

```mermaid
flowchart LR
  evidenceA["Evidence A"] --> analysis["Analysis"]
  evidenceB["Evidence B"] --> analysis
  analysis --> finding["Finding"]
  assumption["Assumption"] -.-> finding
```

Use solid edges for supported relationships and dotted edges for assumptions. Explain this convention when it is not obvious.

## Dense dependency graph

```dot
digraph dependencies {
  rankdir=LR;
  node [shape=box];
  input -> parser;
  parser -> validator;
  validator -> service;
  service -> store;
}
```

## Review checklist

- Every node has one meaning.
- Edge direction matches the described relationship.
- Inferred edges are distinguishable from verified edges.
- Labels contain no secrets, personal data, private paths, or active content.
- The diagram remains readable without color alone.
- The source compiles in the selected notation before a rendered artifact is claimed.
