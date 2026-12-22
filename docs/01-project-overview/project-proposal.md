# Project Proposal and Project Charter (Document 01)

## 1. Title page
| | |
|---|---|
| Project | Food Distribution, Delivery Routing and Demand Insights API |
| Identifier | Project 16 — Group 4 |
| Institution | IUC — School of Engineering and Applied Sciences (SEAS) |
| Course | API Design and Integration Project |
| Level / year | BTECH CSE 3 / 2026–2027 |
| Team | Two student developers (Member 1, Member 2) |
| Document status | Proposal; all functionality planned |

## 2. Executive summary
The project designs a REST API that tracks food batches and expiry dates, allocates stock to beneficiary orders with first-expired-first-out logic, plans deliveries, proves handoff and reconciles quantities. It integrates Google Routes for road distance and duration, and the Google Gemini API for plain-language operational summaries written only from verified numbers.

## 3. Background
Food-distribution organisations hold perishable stock in several lots. Mistakes cause waste (stock expires unused), unfairness (two orders promised the same goods) and weak accountability (no record of who received what).

## 4. Problem statement
Spreadsheet-based stock control cannot prevent two staff members from promising the same units, does not warn when lots near expiry, and does not link a delivered package to its source lot.

## 5. Justification
The project exercises the course outcomes: API design, relational modelling, transaction safety, security, and integration with two external APIs including graceful failure.

## 6. Objectives
**General:** build a REST API for food inventory and beneficiary distribution, enhanced by route computation and an AI assistant that explains stock and delivery summaries using only verified internal data.

**Specific:**
1. Record suppliers, products, batches and expiry dates.
2. Allocate orders from actual available stock with transaction-safe updates.
3. Compute delivery distance and duration with Google Routes.
4. Generate Gemini-assisted summaries grounded in real records.
5. Track dispatch, proof of delivery and failures without claiming real-time GPS accuracy.

## 7. Scope, exclusions and stakeholders
See [project-scope.md](project-scope.md).

## 8. Expected outcomes
A documented, reviewed design; then a working MVP with automated tests, a Docker Compose set-up, Swagger UI and a demonstration scenario.

## 9. Technical environment
FastAPI, PostgreSQL, SQLAlchemy 2.x, Alembic, Pydantic, JWT, Pytest, Docker Compose, OpenAPI 3.x. External: Google Routes API, Google Gemini API.

## 10. Why a modular monolith
| Reason | Explanation |
|---|---|
| Transaction safety | Allocation must update batches, allocations, movements and orders atomically; one database makes this a single local transaction. Microservices would need distributed transactions |
| Team size | Two developers cannot operate several services, pipelines and message brokers |
| Delivery time | One deployable unit means one repository, one Compose file, simple debugging |
| Evolvability | Strict module boundaries (routers → services → repositories, adapters behind interfaces) allow a later split if needed |

## 11. Constraints, assumptions, dependencies
One academic term; two developers; synthetic data only; provider quotas and billing; Gemini model availability may change. Assumptions: [register](../00-analysis/analysis-and-assumptions.md).

## 12. Deliverables
The 12 documents in this package; later: source code, migrations, tests, OpenAPI file, Compose set-up, demo, test report.

## 13. Success criteria
All Must requirements pass their tests; TC-001 to TC-010 pass; each external provider is demonstrated both working (mock or live) and failing safely; both members can explain and demonstrate their domains and the shared parts.
