# Team Responsibilities (Document 11, part 1)
Two developers: **Member 1** and **Member 2** (names to be added by the team). Division is by business domain; both write code, tests and documentation.

## 1. Ownership
| Area | Member 1 | Member 2 |
|---|---|---|
| Domains | Database architecture, authentication, suppliers, products, warehouses, inventory, batches, FEFO, orders, atomic allocation | Vehicles, deliveries, Google Routes, Gemini, AI output validation, proof of delivery, returns, reconciliation, provider testing |
| Endpoints | 25: API-001 to API-025 (modules auth, catalog, inventory, orders) | 15: API-026 to API-040 (deliveries, insights, reports) |
| Tests owned | TC-001, 002, 011–025 | TC-003–010, 026–033, 035, 039 |
| Documents authored first | 02 requirements (FR auth to orders), 06 database, 07 workflows 1–7 | 09/10 integrations and orchestration, 07 workflows 8–15, 12 test plan (provider and concurrency-adjacent parts) |

Balancing note: Member 1 carries more endpoints and the hardest concurrency work; Member 2 carries two external integrations, validation logic and the reconciliation maths. Both also take the shared items below.

## 2. Shared responsibilities
Requirements analysis; architecture review; API contracts (each member writes their module, the other reviews); integration testing; documentation review (each reviews the other’s documents); GitHub management (alternating release manager each week); final demonstration (each presents own domain and one shared flow).

## 3. RACI (R responsible, A accountable, C consulted, I informed)
| Activity | Member 1 | Member 2 |
|---|---|---|
| Requirements and use cases | R | R |
| Database schema and migrations | A/R | C |
| Authentication and RBAC | A/R | C |
| Inventory, FEFO, allocation | A/R | C |
| Delivery module and state machine | C | A/R |
| Google adapter | I | A/R |
| Gemini adapter, validator, fallback | C | A/R |
| Reconciliation | C | A/R |
| OpenAPI contract | R (own modules) | R (own modules) |
| Test plan and automated tests | R | R |
| Concurrency tests | A/R | C |
| Provider fault-injection tests | C | A/R |
| CI and Docker Compose | R | R |
| Final report and demo | R | R |

## 4. Git workflow
- Branches: `main` (always demonstrable), `develop` (integration), `feature/<module>-<topic>`, `fix/<topic>`, `docs/<topic>`.
- Pull requests: one reviewer who is the other member; description links the requirement IDs; tests and migrations included; CI green; squash merge into `develop`; no direct pushes to `main` or `develop`; no secrets (secret scanner in CI).
- Commits follow Conventional Commits: `feat(orders): allocate by FEFO`, `fix(auth): reject inactive users`, `docs(api): add endpoint API-025`, `test(concurrency): add barrier test`.
- Integration: a member who changes a shared contract (schema, error format, OpenAPI) announces it in the PR and updates `openapi.yaml` in the same PR. Integration branch is tested every Friday.
