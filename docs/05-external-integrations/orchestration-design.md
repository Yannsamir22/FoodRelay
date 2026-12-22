# API Orchestration and Sequence Design (Document 10)
Fictional data throughout. Participants: **Client**, **Manager** (warehouse manager), **Dispatcher**, **Driver**, **API** (FastAPI, with its auth dependency), **DB** (PostgreSQL), **Google** (Routes), **Gemini**. Every request carries `X-Request-ID` (RID); the API reuses it in logs and error bodies.

## 1. Google Routes sequence
Endpoint API-028 (`POST /deliveries/routes/estimate`). The database is not locked during the provider call.

```mermaid
sequenceDiagram
  actor Dispatcher
  participant API
  participant DB
  participant Google as Google Routes
  Dispatcher->>API: POST /deliveries/routes/estimate {order_id} + Bearer JWT, RID
  API->>API: Verify JWT, role DISPATCHER or ADMIN, warehouse scope
  API->>DB: Read order ALLOCATED, warehouse and destination coordinates
  DB-->>API: coordinates
  API->>Google: POST computeRoutes (key header, field mask distanceMeters,duration)
  alt route found
    Google-->>API: 200 routes[0] distanceMeters, duration "960s"
    API->>API: Map to metres and seconds
    API->>DB: INSERT delivery_routes ESTIMATED
    API-->>Dispatcher: 200 ESTIMATED 5400 m, 960 s
  else invalid credentials (403 or auth error)
    Google-->>API: error
    API->>DB: INSERT delivery_routes UNAVAILABLE PROVIDER_AUTH
    API-->>Dispatcher: 200 UNAVAILABLE, null values, reason
  else timeout
    API->>Google: retry once after 0.5 s
    Google--xAPI: no answer
    API->>DB: INSERT delivery_routes UNAVAILABLE TIMEOUT
    API-->>Dispatcher: 200 UNAVAILABLE, manual scheduling
  end
```

## 2. Gemini sequence
Endpoint `POST /insights/ai/summary`.

```mermaid
sequenceDiagram
  actor Manager
  participant API
  participant DB
  participant Gemini
  Manager->>API: POST /insights/ai/summary {warehouse_id, report_type, period} + JWT, RID
  API->>API: Verify JWT, role, warehouse scope, hourly limit
  API->>DB: Calculate facts (read-only SQL)
  DB-->>API: stock, orders, delivery quantities
  API->>API: Build facts F1..Fn and names P1..Pk (no personal data)
  API->>Gemini: generateContent (key header, JSON schema, maxOutputTokens)
  alt valid structured answer
    Gemini-->>API: JSON with {{F#}} placeholders
    API->>API: Validate schema, ban digits outside placeholders, check IDs
    API->>API: Substitute values from fact snapshot
    API->>DB: INSERT ai_reports source=AI
    API-->>Manager: 200 report
  else invalid credentials, quota, timeout, block or validation failure
    Gemini--xAPI: error or unusable output
    API->>API: Render deterministic summary from the same facts
    API->>DB: INSERT ai_reports source=FALLBACK, reason
    API-->>Manager: 200 report, source FALLBACK, missing_data disclosed
  end
```

## 3. End-to-end scenario
Beneficiary order → approval → allocation → route → assignment → summary → proof → reconciliation.

```mermaid
sequenceDiagram
  actor Client
  actor Manager
  actor Dispatcher
  actor Driver
  participant API as Internal REST API
  participant Auth as JWT auth
  participant DB as PostgreSQL
  participant Google as Google Routes
  participant Gemini
  Client->>API: POST /auth/login
  API->>Auth: verify password, issue JWT
  Auth-->>Client: token
  Client->>API: POST /orders (RID r1)
  API->>DB: INSERT order PENDING_APPROVAL, items
  API-->>Client: 201 order
  Manager->>API: POST /orders/{id}/approve (r2)
  API->>DB: status APPROVED
  Manager->>API: POST /orders/{id}/allocate (r3)
  API->>DB: BEGIN, lock order and batches, FEFO, reserve, COMMIT
  API-->>Manager: 200 ALLOCATED or 409 INSUFFICIENT_STOCK
  Dispatcher->>API: POST /deliveries/routes/estimate (r4)
  API->>Google: computeRoutes
  Google-->>API: distance, duration or failure
  API->>DB: store estimate or UNAVAILABLE
  API-->>Dispatcher: 200 estimate or manual scheduling
  Dispatcher->>API: GET /drivers and GET /vehicles
  Dispatcher->>API: POST /deliveries (driver, vehicle, schedule) (r5)
  API->>DB: delivery PLANNED, delivery_items
  Dispatcher->>API: PATCH /deliveries/{id}/status DISPATCHED (r6)
  API->>DB: DISPATCH movements, order DISPATCHED
  Manager->>API: POST /insights/ai/summary (r7)
  API->>DB: read facts
  API->>Gemini: facts only
  Gemini-->>API: structured text or failure
  API->>DB: INSERT ai_reports (AI or FALLBACK)
  API-->>Manager: summary
  Driver->>API: PATCH status IN_TRANSIT, then ARRIVED (r8)
  Client->>API: GET /deliveries/{id}/handoff-code
  API-->>Client: one-time code
  Driver->>API: POST /deliveries/{id}/proof (code, quantities) (r9)
  API->>DB: verify assignment and code, set items, status DELIVERED
  API-->>Driver: 201 delivery
  Manager->>API: GET /reports/reconciliation (r10)
  API->>DB: aggregate ledger and delivery items
  API-->>Manager: delivered, rejected, returned, outstanding, ledger_matches
```

## 4. Consistency with the rest of the design
Endpoints match the [API catalogue](../04-api-design/api-specification.md); statuses match the [state diagrams](../03-system-design/business-workflows.md); the participants match the [architecture](../03-system-design/architecture-design.md). Provider failures never produce an error response for the business operation; the user-visible outcome is a manual-scheduling path or a fallback summary.
