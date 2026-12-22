# Development Roadmap (Document 11, part 2)
Calendar dates are not fixed (assumption AS-07); weeks count from project start. Twelve weeks is a proposal.

## Work breakdown structure
1. Documentation baseline (this package) and lecturer review
2. Foundation: repository, Compose, config, logging, errors, migrations, CI
3. Identity and catalogue: users, JWT, RBAC, suppliers, products, warehouses
4. Inventory: batches, ledger, stock view, adjustments
5. Orders: create, approve, FEFO allocation, cancellation
6. Deliveries: vehicles, drivers, route adapter, planning, state machine
7. Proof and returns: handoff code, proof, returns, inspection
8. AI insights: facts, Gemini adapter, validator, fallback, reports
9. Reconciliation and reports
10. Hardening: security tests, concurrency, performance, documentation updates
11. Demonstration and final report

## Phases and milestones
| Weeks | Phase | Member 1 | Member 2 | Milestone |
|---|---|---|---|---|
| 1 | Baseline | Review DB and workflows | Review integrations and tests | M1 documents approved |
| 2 | Foundation | Schema, migrations, auth | Compose, CI, logging, adapters skeleton | M2 skeleton runs with health check |
| 3–4 | Catalogue and inventory | Catalogue, batches, ledger | Vehicles, drivers; Routes adapter with mocks | M3 stock can be received |
| 5–6 | Orders | Orders, approval, allocation | Delivery planning, state machine | M4 TC-001, TC-002 pass |
| 7 | Delivery end | Cancellation, release, adjustments | Proof, returns, inspection | M5 TC-008, TC-009 pass |
| 8–9 | AI and reports | Review and shared tests | Gemini adapter, validator, fallback; reconciliation | M6 TC-005 to TC-007, TC-010 pass |
| 10 | Hardening | Concurrency and security tests | Provider fault tests | M7 all Critical/High pass |
| 11 | Integration freeze | Fix defects | Fix defects | M8 release candidate |
| 12 | Demonstration | Present | Present | M9 final demo and report |

Optional live smoke tests with real Google keys are scheduled in week 9, never required for passing CI.
