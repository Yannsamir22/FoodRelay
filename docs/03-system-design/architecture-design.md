# System Architecture Design (Document 05)
Diagrams are in [architecture-diagram.md](architecture-diagram.md). This is a design, not a description of running software.

## 1. Overview and selection
A **modular monolith** (see the justification in the [proposal](../01-project-overview/project-proposal.md)): one deployable FastAPI application, one PostgreSQL database, strict internal modules. No microservices, queues or caches are introduced.

## 2. Layering and project layout
```
app/
  core/          config.py, security.py, errors.py, logging.py, clock.py
  <module>/      models.py  schemas.py  router.py  service.py  repository.py  dependencies.py
  adapters/      google_routes.py  gemini.py  (interfaces + real + mock implementations)
  main.py
alembic/  tests/  docker-compose.yml  Dockerfile
```
Rules: routers parse input, call one service method and shape output; **services own business rules and transactions**; repositories hold SQL; adapters wrap providers behind a small interface so tests inject a fake; dependencies provide the DB session, current user, role checks and adapter instances (FastAPI dependency injection).

## 3. Components
| Module | Responsibility | Endpoint IDs |
|---|---|---|
| Authentication | Login, JWT, users, role and scope checks | API-001, API-002, API-003, API-004, API-005 |
| Suppliers and Products | Suppliers, products, warehouses | API-006, API-007, API-008, API-009, API-010, API-011, API-012, API-013 |
| Inventory | Batches, ledger, adjustments, stock views | API-014, API-015, API-016, API-017, API-018 |
| Orders and Allocation | Orders, approval, FEFO allocation, cancellation | API-019, API-020, API-021, API-022, API-023, API-024, API-025 |
| Deliveries | Vehicles, drivers, route estimates, deliveries, proof, returns | API-026, API-027, API-028, API-029, API-030, API-031, API-032, API-033, API-034, API-035, API-036, API-037 |
| AI Insights | Fact calculation, Gemini call, validation, fallback, report storage | API-038, API-039 |
| Reports | Reconciliation | API-040 |
| External adapters | Google Routes client, Gemini client | used by deliveries and insights |

## 4. Communication
- **Client ↔ API:** HTTPS (HTTP on localhost), JSON, bearer JWT.
- **API ↔ database:** SQLAlchemy 2.x session per request; one transaction per business command; Alembic migrations run at start-up in development.
- **API ↔ providers:** `httpx` calls from adapters with explicit timeouts, never inside a database transaction holding row locks. Details in the integration specifications.

## 5. Error handling
Domain exceptions (for example `InsufficientStock`) are raised in services and mapped to the standard error body by global handlers. Unexpected errors return 500 with a request ID and no stack trace. Provider errors are caught in adapters and converted to typed results (`UNAVAILABLE`, `FALLBACK`), never raised to the client. Every request gets `X-Request-ID`; logs are JSON lines with secrets redacted by a logging filter.

## 6. Deployment
Docker Compose with two services (`api`, `db`) and one named volume. Configuration by environment variables: `DATABASE_URL`, `JWT_SECRET`, `HANDOFF_SECRET`, `GOOGLE_MAPS_API_KEY`, `GEMINI_API_KEY`, `GEMINI_MODEL`, timeouts and limits. The demonstration runs locally; public hosting is out of scope.

## 7. Technology justification
| Technology | Reason |
|---|---|
| FastAPI + Pydantic | Typed validation and automatic OpenAPI/Swagger from the same models |
| PostgreSQL | Row-level locking, `CHECK` constraints, partial unique indexes, `jsonb` |
| SQLAlchemy 2.x + Alembic | Explicit transactions and `with_for_update`; versioned schema |
| JWT | Stateless authentication suitable for API clients |
| Pytest + httpx + respx | Fast API tests with mockable providers |
| Docker Compose | One-command reproducible environment |
