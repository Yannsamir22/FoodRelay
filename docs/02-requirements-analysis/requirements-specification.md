# Software Requirements Specification (Document 02)
IEEE-inspired structure. All items are **proposed/designed**; none is implemented or tested.

## 1. Introduction
### 1.1 Purpose
Define what the system must do so that both developers build the same product and a lecturer can assess it.
### 1.2 Product scope
A REST API for food inventory, expiry-aware allocation, beneficiary orders, delivery and reconciliation, with route estimates (Google Routes) and grounded summaries (Google Gemini API). See [project scope](../01-project-overview/project-scope.md).
### 1.3 Definitions
| Term | Meaning |
|---|---|
| Batch | Quantity of one product from one supplier with one expiry date in one warehouse |
| FEFO | First Expired, First Out |
| On hand | Units physically in the warehouse, excluding returns awaiting inspection |
| Reserved | On-hand units promised to an allocated order |
| Available | Eligible on hand minus reserved |
| Outstanding | Dispatched units not yet delivered, returned or written off |
| Proof of handoff | Accepted submission by the assigned driver using the recipient’s one-time code |
| Fact | A backend-calculated value given an ID, for use in summaries |
| Client/Beneficiary | One role, `CLIENT`, representing the order recipient |
| RBAC, JWT, MVP | Role-based access control, JSON Web Token, minimum viable product |

## 2. Overall description
### 2.1 Product perspective
A self-contained modular monolith over PostgreSQL. Its interface is the REST API and Swagger UI; no web or mobile front end is in scope.
### 2.2 User classes
| Class | Characteristics | Frequency |
|---|---|---|
| Administrator | Technical or supervisory; manages accounts and configuration | Occasional |
| Warehouse Manager | Operates stock and approves orders | Daily |
| Dispatcher | Plans and dispatches deliveries | Daily |
| Driver | Field user on a phone-capable API client | Per delivery |
| Client/Beneficiary | Places and tracks own orders | Occasional |

### 2.3 Operating environment
Linux containers (Docker Compose), a supported Python 3 release, a supported PostgreSQL release, FastAPI, SQLAlchemy 2.x, Alembic, Pydantic. Exact versions are pinned at project start. Outbound HTTPS to `routes.googleapis.com` and `generativelanguage.googleapis.com`.
### 2.4 Constraints
Two developers; one academic term; low or zero budget; provider quotas and billing; synthetic data only; secrets only on the server.
### 2.5 Assumptions and dependencies
See the [assumptions register](../00-analysis/analysis-and-assumptions.md).

## 3. Functional requirements
| ID | Requirement | Module | Priority | Verification |
|---|---|---|---|---|
| FR-001 | The system shall authenticate an active user by email and password and issue an expiring JWT. | Authentication | Must | Test |
| FR-002 | The system shall allow only an administrator to create, deactivate and assign roles and warehouses to users. | Authentication | Must | Test |
| FR-003 | The system shall allow an authorized warehouse manager or administrator to register and maintain suppliers. | Suppliers and Products | Must | Test |
| FR-004 | The system shall allow products to be registered, maintained and listed with a unique SKU and fixed unit. | Suppliers and Products | Must | Test |
| FR-005 | The system shall allow an administrator to create warehouses with coordinates. | Suppliers and Products | Must | Test |
| FR-006 | The system shall allow an authorized warehouse manager to register an incoming batch with supplier, product, quantity and expiry date. | Inventory | Must | Test |
| FR-007 | The system shall report on-hand, reserved, available and expired quantities per product and warehouse. | Inventory | Must | Test |
| FR-008 | The system shall record every stock change as an immutable inventory movement. | Inventory | Must | Test |
| FR-009 | The system shall allow a client to create orders and view only their own orders. | Orders and Allocation | Must | Test |
| FR-010 | The system shall require approval by an authorized user before allocation. | Orders and Allocation | Must | Test |
| FR-011 | The system shall allocate eligible batches in first-expired, first-out order. | Orders and Allocation | Must | Test |
| FR-012 | The system shall reserve all lines of an order in one transaction or reserve nothing. | Orders and Allocation | Must | Test |
| FR-013 | The system shall release reservations when an allocated order is cancelled. | Orders and Allocation | Must | Test |
| FR-014 | The system shall obtain road distance and duration from Google Routes through a server-side adapter. | Deliveries | Must | Test |
| FR-015 | When no estimate is available, the system shall return no distance or duration and shall permit manual scheduling. | Deliveries | Must | Test |
| FR-016 | The system shall maintain vehicles and assign one driver and one vehicle to an allocated order. | Deliveries | Must | Test |
| FR-017 | The system shall enforce the delivery state machine and record each transition. | Deliveries | Must | Test |
| FR-018 | The system shall accept proof only from the assigned driver with a valid handoff code. | Deliveries | Must | Test |
| FR-019 | The system shall record failed, rejected and returned quantities and hold returns pending inspection. | Deliveries | Must | Test |
| FR-020 | The system shall generate inventory, shortage and delivery summaries from backend-calculated facts without modifying operational data. | AI Insights | Must | Test |
| FR-021 | The system shall reject generated text containing unsupported quantities or unknown fact references. | AI Insights | Must | Test |
| FR-022 | The system shall return a deterministic summary when Gemini cannot be used, and shall disclose missing data. | AI Insights | Must | Test |
| FR-023 | The system shall reconcile dispatched, delivered, rejected, returned, lost and outstanding quantities and verify the ledger. | Reports | Must | Test |

## 4. Non-functional requirements
| ID | Category | Requirement (measurable) | Priority | Verification |
|---|---|---|---|---|
| NFR-001 | Integrity | Concurrent allocations shall never make reserved exceed on-hand: zero violations in 50 repetitions of 10 simultaneous requests on PostgreSQL. | Must | Concurrency test |
| NFR-002 | Performance | 95% of non-provider requests shall complete within 500 ms with 20 concurrent users and 1,000 batches on the reference machine. | Should | Load test |
| NFR-003 | Performance | A route estimate shall return within 12 s and a summary within 45 s, including retry and fallback. | Should | Timed test with injected timeouts |
| NFR-004 | Security | Passwords shall be stored only as Argon2id hashes; access tokens shall expire after 30 minutes. | Must | Inspection and test |
| NFR-005 | Security | Every non-public endpoint shall enforce role and resource scope on the server. | Must | Authorization tests |
| NFR-006 | Security | API keys, passwords, tokens and handoff codes shall never appear in responses (except the client handoff-code endpoint) or logs. | Must | Log inspection test |
| NFR-007 | Privacy | No beneficiary name, contact, address, coordinate or user identifier shall be sent to Gemini. | Must | Captured-payload test |
| NFR-008 | Reliability | A provider failure shall not roll back or block any inventory, order or delivery transaction. | Must | Fault injection |
| NFR-009 | Auditability | Every request and log line shall carry a request ID returned in X-Request-ID. | Must | Test |
| NFR-010 | Maintainability | Routers shall contain no business rules; service-layer line coverage shall be at least 80%. | Should | Review and coverage report |
| NFR-011 | Portability | The system shall start with one docker compose command after environment variables are set. | Should | Demonstration |
| NFR-012 | Usability | Every endpoint shall appear in Swagger UI, and every error shall use the standard error body. | Should | Contract test |
| NFR-013 | Cost | Each Gemini request shall cap output tokens at 1000 and input facts at 60; users are limited to 10 summaries per hour. | Must | Test |

## 5. Business rules
| ID | Rule |
|---|---|
| BR-001 | Only active users may authenticate; five failed logins in 15 minutes for one account are refused with 429. |
| BR-002 | User, warehouse and assignment administration is reserved to administrators. |
| BR-003 | Suppliers are deactivated, never deleted, once referenced. |
| BR-004 | SKU is unique; a product unit cannot change after its first batch. |
| BR-005 | A batch records one product, one warehouse, one supplier, a positive whole quantity and an expiry date after the receipt date. |
| BR-006 | A batch is eligible only if expiry_date > current business date (Africa/Douala). The expiry date itself is not allocatable. |
| BR-007 | available = quantity_on_hand - quantity_reserved for eligible batches, otherwise 0. |
| BR-008 | Movements are append-only; corrections are new ADJUSTMENT or DISPOSAL movements with a reason. |
| BR-009 | A client sees and cancels only their own orders. |
| BR-010 | Only PENDING_APPROVAL orders may be approved or rejected. |
| BR-011 | FEFO order is expiry_date, then received_at, then batch id. |
| BR-012 | Allocation is all-or-nothing and served by the single warehouse named on the order. |
| BR-013 | Batch rows are locked in a fixed order before availability is read. |
| BR-014 | Cancellation releases every reservation and cancels a PLANNED delivery in the same transaction. Dispatched orders cannot be cancelled. |
| BR-015 | Routes are estimates from an order warehouse to its destination; they are not live ETAs or GPS tracking. |
| BR-016 | An unavailable estimate stores NULL distance and duration; no value is ever inferred. |
| BR-017 | An order has at most one active delivery; a driver or vehicle has at most one active delivery. |
| BR-018 | Delivery status changes only along the documented transitions and by the permitted role. |
| BR-019 | DELIVERED and PARTIALLY_DELIVERED are set only by accepted proof. |
| BR-020 | Proof requires the assigned driver, status ARRIVED, the handoff code (at most 5 attempts) and, per line, delivered + rejected <= dispatched. |
| BR-021 | Undelivered goods stay outside available stock until physically received and inspected. |
| BR-022 | A returned line is restocked only by explicit inspection approval of an unexpired batch; otherwise it is disposed. |
| BR-023 | AI output never changes inventory, order or delivery data. |
| BR-024 | All quantities are calculated by the backend and frozen in the report fact snapshot. |
| BR-025 | Model text may contain numbers only as {{fact_id}} placeholders that resolve to the snapshot. |
| BR-026 | Fallback output is marked source=FALLBACK with a reason; unavailable data is listed as missing. |
| BR-027 | For every delivery line: dispatched = delivered + returned + lost + outstanding. Rejected is a subset of dispatched - delivered. |

## 6. External interfaces
- **User interface:** Swagger UI at `/docs` (no custom UI).
- **Software:** [Google Routes](../05-external-integrations/google-routes-specification.md) and [Google Gemini API](../05-external-integrations/gemini-integration-specification.md) over HTTPS/JSON; PostgreSQL over its native protocol.
- **API:** [REST specification](../04-api-design/api-specification.md).

## 7. Data requirements
Persist the 18 tables in the [database design](../03-system-design/database-design.md). Movements, delivery events and proof events are append-only. All demonstration data is fictional.

## 8. Security requirements
Covered by NFR-004 to NFR-007 and NFR-009. In addition: input is validated against explicit schemas; SQL is issued through SQLAlchemy bound parameters; CORS is disabled unless a front end is added; secrets come from environment variables and `.env` is never committed.

## 9. Performance and reliability
Covered by NFR-001 to NFR-003 and NFR-008. Each business command is one database transaction. Provider calls are made outside database transactions.

## 10. Acceptance criteria
The MVP is accepted when every **Must** requirement has a passing test recorded with date and commit, and the ten mandatory scenarios TC-001 to TC-010 pass. No results exist yet.
