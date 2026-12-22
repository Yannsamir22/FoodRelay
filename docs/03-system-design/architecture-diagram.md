# Architecture Diagrams

## High-level architecture
Clients call one FastAPI process. Provider calls go only through adapters, and only PostgreSQL holds state.

```mermaid
flowchart LR
  C[API clients: Swagger UI, test scripts] -->|HTTPS JSON + JWT| API
  subgraph API[FastAPI modular monolith]
    R[Routers] --> S[Services]
    S --> REPO[Repositories - SQLAlchemy]
    S --> AD[Adapters]
    DEP[Dependencies: auth, RBAC, DB session] -.-> R
  end
  REPO --> DB[(PostgreSQL)]
  AD -->|computeRoutes| G[Google Routes API]
  AD -->|generateContent| GM[Google Gemini API]
```

## Backend modules
Arrows show allowed dependencies; no module may call a router, and adapters know nothing about the database.

```mermaid
flowchart TD
  AUTH[auth] --> CORE[core: config, errors, logging, security]
  CATALOG[catalog: suppliers, products, warehouses] --> CORE
  INV[inventory] --> CATALOG
  ORD[orders: orders, allocation] --> INV
  DEL[deliveries: vehicles, routes, proof, returns] --> ORD
  DEL --> RAD[adapters/google_routes]
  INS[insights: facts, validation, fallback] --> INV
  INS --> DEL
  INS --> GAD[adapters/gemini]
  REP[reports: reconciliation] --> INV
  REP --> DEL
```

## Deployment

```mermaid
flowchart LR
  DEV[Developer machine] --> DC{Docker Compose}
  DC --> A[api container: uvicorn + FastAPI]
  DC --> P[(postgres container + volume)]
  A --> P
  A -->|HTTPS egress| EXT[Google APIs]
  ENV[.env: secrets, not committed] -.-> A
```

## Security boundaries

```mermaid
flowchart LR
  subgraph Untrusted
    U[Clients]
  end
  subgraph Trusted[Server boundary]
    A[API process]
    DB[(Database)]
    K[Secrets in environment]
  end
  subgraph Third[Third-party boundary]
    G[Google Routes]
    M[Gemini]
  end
  U -- JWT + validation --> A
  A --> DB
  K -.-> A
  A -- minimal data, key in header --> G
  A -- facts only, key in header --> M
```

Only the server holds provider keys. Gemini receives no personal data; Google Routes receives two coordinate pairs.
