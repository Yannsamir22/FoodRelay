# Test Plan (Document 12)
**No test has been run.** This plan defines what will be tested; results will be recorded with date, commit and environment.

## 1. Objectives
Show that stock can never be over-allocated, that access is restricted, that provider failures are safe and that every Must requirement is met.
## 2. Scope
In: all API endpoints, database constraints, adapters, authorization. Out: provider accuracy, front-end testing, large-scale load.
## 3. Environment and tools
Docker Compose with a disposable PostgreSQL database migrated by Alembic; fictional seed data; a fixed injectable business clock. Tools: Pytest, FastAPI TestClient/HTTPX, `respx` for HTTP mocking, pytest-cov, threads with separate database sessions for concurrency, Locust for the latency check, openapi-spec-validator. SQLite is **not** used for database or concurrency tests.
## 4. Levels
| Level | Approach |
|---|---|
| Unit | FEFO planner, state machine, output validator, fallback renderer |
| API | Every endpoint: success, validation, authentication, authorization |
| Database | Constraints, triggers, migrations up and down, ledger invariants |
| External integration | Mocked HTTP fixtures in CI; a few opt-in live smoke tests marked `live`, reported separately |
| Authorization | Role × endpoint table plus cross-owner and cross-warehouse attempts |
| Security | Token tampering and expiry, injection strings, secret scanning, log redaction, AI prompt-injection text in product names |
| Concurrency | Real PostgreSQL, separate connections, barrier start, repeated runs |
| Acceptance | TC-001 to TC-010 demonstrated end to end |

Entry: migrations apply and seed loads. Exit: all Critical and High cases pass; open defects are listed.

## 5. Test cases
TC-001 to TC-010 are the mandatory acceptance scenarios.

### TC-001 Concurrent allocation cannot over-reserve
- **Requirement:** FR-012, NFR-001 · **Priority:** Critical · **Type:** Concurrency
- **Preconditions:** Batch of 10 units; two APPROVED orders of 8 each (PostgreSQL)
- **Input:** Two allocate requests
- **Steps:** Release both from a barrier in separate sessions; repeat 50 times
- **Expected:** Exactly one 200 and one 409 INSUFFICIENT_STOCK; reserved = 8

### TC-002 Expired food is not allocated
- **Requirement:** FR-011 · **Priority:** Critical · **Type:** API
- **Preconditions:** Batch expiring today (10) and batch expiring later (3); order of 5
- **Input:** Allocate
- **Steps:** Call allocate
- **Expected:** 409; neither expired stock nor partial reservation used

### TC-003 Valid sample destination returns estimate
- **Requirement:** FR-014 · **Priority:** High · **Type:** Integration
- **Preconditions:** ALLOCATED order; mocked 200 fixture (separate opt-in live smoke test)
- **Input:** order_id
- **Steps:** Call estimate
- **Expected:** status ESTIMATED; metres and seconds equal the fixture

### TC-004 Google failure invents no ETA
- **Requirement:** FR-015, NFR-003, NFR-008 · **Priority:** Critical · **Type:** Integration
- **Preconditions:** Adapter forced to timeout, 403 and empty response
- **Input:** order_id
- **Steps:** Call estimate for each fault; then plan manually
- **Expected:** status UNAVAILABLE, null distance and duration, manual delivery 201

### TC-005 Summary matches supplied quantities
- **Requirement:** FR-020 · **Priority:** Critical · **Type:** Integration
- **Preconditions:** Seeded stock; mocked valid model output
- **Input:** SHORTAGE request
- **Steps:** Call summary and compare text with fact snapshot
- **Expected:** Every number equals its fact; source AI

### TC-006 Unsupported quantity rejected
- **Requirement:** FR-021 · **Priority:** Critical · **Type:** Integration
- **Preconditions:** Mock output says "500 bags" as literal text, or cites {{F99}}
- **Input:** INVENTORY request
- **Steps:** Call summary
- **Expected:** Model text discarded; source FALLBACK; reason VALIDATION_FAILED

### TC-007 Gemini failure falls back
- **Requirement:** FR-022, NFR-003, NFR-008 · **Priority:** Critical · **Type:** Integration
- **Preconditions:** Faults: timeout, 401, 429, 500, safety block, incomplete
- **Input:** INVENTORY request
- **Steps:** Call once per fault
- **Expected:** 200 with deterministic summary and reason code

### TC-008 Unassigned driver cannot submit proof
- **Requirement:** FR-018, NFR-005 · **Priority:** Critical · **Type:** Authorization
- **Preconditions:** ARRIVED delivery assigned to driver 1
- **Input:** Proof by driver 2 with correct code
- **Steps:** POST proof
- **Expected:** 404 NOT_FOUND; no proof row

### TC-009 Assigned driver submits valid proof
- **Requirement:** FR-018 · **Priority:** Critical · **Type:** Acceptance
- **Preconditions:** ARRIVED delivery
- **Input:** Correct code and quantities
- **Steps:** POST proof
- **Expected:** 201; DELIVERED; proof event stored

### TC-010 Reconciliation separates quantities
- **Requirement:** FR-023 · **Priority:** Critical · **Type:** Acceptance
- **Preconditions:** Dispatch 10; proof delivered 7, rejected 3; 3 received back
- **Input:** warehouse and period
- **Steps:** Run report
- **Expected:** dispatched 10, delivered 7, rejected 3, returned 3, lost 0, outstanding 0

### TC-011 Valid login
- **Requirement:** FR-001, NFR-004 · **Priority:** High · **Type:** API
- **Preconditions:** Active user
- **Input:** Email and password
- **Steps:** POST login, then GET me
- **Expected:** 200 token; me returns the user

### TC-012 Bad or expired token refused
- **Requirement:** FR-001, NFR-004 · **Priority:** High · **Type:** Security
- **Preconditions:** Inactive user; expired token
- **Input:** Credentials; token
- **Steps:** Login; call me
- **Expected:** 401 in both cases

### TC-013 Admin-only operations
- **Requirement:** FR-002, FR-005, NFR-005 · **Priority:** High · **Type:** Authorization
- **Preconditions:** Warehouse manager token
- **Input:** New user; new warehouse
- **Steps:** POST users and warehouses
- **Expected:** 403 FORBIDDEN

### TC-014 Supplier registration and duplicate
- **Requirement:** FR-003 · **Priority:** Medium · **Type:** API
- **Preconditions:** Manager token
- **Input:** Same name twice
- **Steps:** POST twice
- **Expected:** 201 then 409

### TC-015 Product uniqueness and fixed unit
- **Requirement:** FR-004 · **Priority:** Medium · **Type:** API
- **Preconditions:** Product with batch
- **Input:** Duplicate SKU; unit change
- **Steps:** POST, PATCH
- **Expected:** 409 for both

### TC-016 Batch reception writes ledger
- **Requirement:** FR-006 · **Priority:** High · **Type:** Database
- **Preconditions:** Active product and supplier
- **Input:** quantity 40
- **Steps:** POST batch, read movements
- **Expected:** 201; one RECEIPT of +40

### TC-017 Invalid batch refused
- **Requirement:** FR-006 · **Priority:** High · **Type:** API
- **Preconditions:** Manager token
- **Input:** Past expiry; quantity 0; other warehouse
- **Steps:** POST each
- **Expected:** 422, 422, 403

### TC-018 Inventory arithmetic
- **Requirement:** FR-007 · **Priority:** High · **Type:** API
- **Preconditions:** Eligible 20 (5 reserved) and expired 4
- **Input:** GET inventory
- **Steps:** Compare values
- **Expected:** on_hand 24, reserved 5, available 15, expired 4

### TC-019 Ledger is immutable and complete
- **Requirement:** FR-008 · **Priority:** High · **Type:** Database
- **Preconditions:** Seeded movements
- **Input:** SQL UPDATE; adjustment below reserved
- **Steps:** Execute
- **Expected:** UPDATE rejected by trigger; adjustment 409

### TC-020 Order validation
- **Requirement:** FR-009 · **Priority:** Medium · **Type:** API
- **Preconditions:** Client token
- **Input:** Empty items; duplicate product; negative quantity
- **Steps:** POST each
- **Expected:** 422 each

### TC-021 Client isolation
- **Requirement:** FR-009, NFR-005 · **Priority:** Critical · **Type:** Authorization
- **Preconditions:** Two clients
- **Input:** Client B reads and cancels client A order
- **Steps:** GET and POST
- **Expected:** 404 both

### TC-022 Approval precondition
- **Requirement:** FR-010 · **Priority:** High · **Type:** API
- **Preconditions:** PENDING order
- **Input:** Allocate before approval; approve twice
- **Steps:** Call
- **Expected:** 409 both times; first approval 200

### TC-023 FEFO order across batches
- **Requirement:** FR-011 · **Priority:** Critical · **Type:** Unit
- **Preconditions:** Batches 5 (expires first) and 10
- **Input:** Order 8
- **Steps:** Allocate
- **Expected:** 5 from first, 3 from second

### TC-024 All-or-nothing multi-line
- **Requirement:** FR-012 · **Priority:** Critical · **Type:** Database
- **Preconditions:** Line 1 satisfiable, line 2 short
- **Input:** Allocate
- **Steps:** Call and inspect tables
- **Expected:** 409; zero allocations and movements

### TC-025 Cancellation releases stock
- **Requirement:** FR-013 · **Priority:** High · **Type:** API
- **Preconditions:** ALLOCATED order with PLANNED delivery
- **Input:** Cancel
- **Steps:** POST cancel
- **Expected:** reserved restored; delivery CANCELLED; RELEASE movements

### TC-026 Google request contract
- **Requirement:** FR-014 · **Priority:** High · **Type:** Unit
- **Preconditions:** Captured outbound request
- **Input:** Estimate
- **Steps:** Inspect URL, headers, body
- **Expected:** Official URL, key header, explicit field mask, DRIVE

### TC-027 Assignment conflicts
- **Requirement:** FR-016 · **Priority:** High · **Type:** API
- **Preconditions:** Driver already on an active delivery
- **Input:** Second delivery
- **Steps:** POST delivery
- **Expected:** 409 RESOURCE_BUSY

### TC-028 State machine and role rules
- **Requirement:** FR-017 · **Priority:** High · **Type:** API
- **Preconditions:** PLANNED delivery
- **Input:** Skip to ARRIVED; driver dispatches; PATCH DELIVERED
- **Steps:** PATCH each
- **Expected:** 409, 403, 422

### TC-029 Handoff code limits
- **Requirement:** FR-018 · **Priority:** High · **Type:** Security
- **Preconditions:** ARRIVED delivery
- **Input:** Five wrong codes then the right one
- **Steps:** POST proof
- **Expected:** 422 four times, 429 on fifth and after

### TC-030 Failed delivery keeps stock unavailable
- **Requirement:** FR-019 · **Priority:** High · **Type:** API
- **Preconditions:** IN_TRANSIT delivery
- **Input:** FAILED with reason
- **Steps:** PATCH and GET inventory
- **Expected:** Order DELIVERY_FAILED; available unchanged

### TC-031 Return inspection
- **Requirement:** FR-019 · **Priority:** Critical · **Type:** API
- **Preconditions:** PENDING return lines; one batch expired
- **Input:** RESTOCK and DISPOSE
- **Steps:** Inspect
- **Expected:** Only approved unexpired quantity re-enters; expired restock 409

### TC-032 AI payload is minimal and read-only
- **Requirement:** FR-020, NFR-007 · **Priority:** Critical · **Type:** Security
- **Preconditions:** Captured payload; row counts
- **Input:** Summary
- **Steps:** Inspect payload and tables
- **Expected:** No personal fields; no tools or stored content; only ai_reports gains a row

### TC-033 Missing data disclosed
- **Requirement:** FR-022 · **Priority:** High · **Type:** Integration
- **Preconditions:** Product with no reorder level
- **Input:** SHORTAGE request
- **Steps:** Call summary
- **Expected:** missing_data names it

### TC-034 Latency target
- **Requirement:** NFR-002 · **Priority:** Medium · **Type:** Performance
- **Preconditions:** 1,000 batches seeded
- **Input:** 20 virtual users, 5 min
- **Steps:** Run load script
- **Expected:** p95 under 500 ms (to be measured)

### TC-035 Request ID and redaction
- **Requirement:** NFR-006, NFR-009 · **Priority:** High · **Type:** Security
- **Preconditions:** Log capture
- **Input:** Login and provider failure
- **Steps:** Inspect logs and headers
- **Expected:** X-Request-ID present; no secrets

### TC-036 Service coverage
- **Requirement:** NFR-010 · **Priority:** Medium · **Type:** Quality
- **Preconditions:** Test suite complete
- **Input:** pytest with coverage
- **Steps:** Run
- **Expected:** Service coverage at least 80%

### TC-037 Compose start-up
- **Requirement:** NFR-011 · **Priority:** Medium · **Type:** Acceptance
- **Preconditions:** Clean clone and .env
- **Input:** docker compose up
- **Steps:** Start and open /docs
- **Expected:** API healthy and migrations applied

### TC-038 Contract conformance
- **Requirement:** NFR-012 · **Priority:** Medium · **Type:** API
- **Preconditions:** Running API
- **Input:** openapi.yaml
- **Steps:** Compare generated schema and error bodies
- **Expected:** No missing paths; standard error body

### TC-039 AI limits enforced
- **Requirement:** NFR-013 · **Priority:** Medium · **Type:** Integration
- **Preconditions:** Capture and counter
- **Input:** 11 requests; 100 products
- **Steps:** Call
- **Expected:** Max 1000 output tokens, at most 60 facts, 11th request 429
