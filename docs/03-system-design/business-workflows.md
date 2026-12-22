# Business Logic and Workflow Specification (Document 07)

Rule IDs (BR-xxx) are defined in the [SRS](../02-requirements-analysis/requirements-specification.md).

### 1. Supplier registration
- **Objective:** Maintain trusted sources
- **Preconditions:** Manager authenticated
- **Processing steps:** Enter data; check unique name; save active
- **Validation rules:** BR-003
- **Expected outcome:** Supplier selectable
- **Failure scenarios:** Duplicate → 409

### 2. Food product registration
- **Objective:** Maintain a catalogue
- **Preconditions:** Manager authenticated
- **Processing steps:** Enter SKU, unit, category; check SKU; save
- **Validation rules:** BR-004
- **Expected outcome:** Product orderable
- **Failure scenarios:** Duplicate SKU, unit change → 409

### 3. Batch reception
- **Objective:** Record goods with traceable expiry
- **Preconditions:** Active product and supplier; warehouse scope
- **Processing steps:** Validate; insert batch with on_hand = quantity; insert RECEIPT movement; commit
- **Validation rules:** BR-005, BR-006, BR-008
- **Expected outcome:** Stock visible at once
- **Failure scenarios:** Past expiry or zero quantity → 422

### 4. Inventory updates
- **Objective:** Keep counters and ledger identical
- **Preconditions:** Any stock-changing command
- **Processing steps:** Lock batch rows; update counters; append movement in the same transaction
- **Validation rules:** BR-007, BR-008
- **Expected outcome:** Invariant holds (database design §5)
- **Failure scenarios:** Counter would go negative → CHECK fails, 409

### 5. FEFO allocation
- **Objective:** Use the earliest-expiring eligible stock
- **Preconditions:** Order APPROVED
- **Processing steps:** Per line, take eligible batches ordered by expiry, received time, id until the quantity is met; see activity diagram
- **Validation rules:** BR-006, BR-011, BR-012, BR-013
- **Expected outcome:** Allocations and RESERVE movements; order ALLOCATED
- **Failure scenarios:** Any line short → whole request rolls back with shortfall list

### 6. Order approval
- **Objective:** Control who may commit stock
- **Preconditions:** Order PENDING_APPROVAL
- **Processing steps:** Review; approve or reject with reason
- **Validation rules:** BR-010
- **Expected outcome:** APPROVED or REJECTED
- **Failure scenarios:** Wrong state → 409

### 7. Atomic stock reservation
- **Objective:** Never over-promise
- **Preconditions:** Order APPROVED
- **Processing steps:** Single transaction with row locks (database design §6)
- **Validation rules:** BR-012, BR-013
- **Expected outcome:** Reserved ≤ on hand always
- **Failure scenarios:** Deadlock → one retry; then 409

### 8. Delivery planning
- **Objective:** Choose time, route information and resources
- **Preconditions:** Order ALLOCATED
- **Processing steps:** Estimate route (optional); create delivery PLANNED with items copied from allocations
- **Validation rules:** BR-015, BR-016, BR-017
- **Expected outcome:** Delivery PLANNED
- **Failure scenarios:** Resource busy → 409; no route → manual schedule

### 9. Driver assignment
- **Objective:** Give one driver and one vehicle a delivery
- **Preconditions:** Free driver and vehicle in the warehouse
- **Processing steps:** Partial unique indexes enforce one active delivery per driver and vehicle
- **Validation rules:** BR-017
- **Expected outcome:** Driver sees it
- **Failure scenarios:** Conflict → 409

### 10. Status transitions
- **Objective:** Reflect physical progress
- **Preconditions:** See state diagram
- **Processing steps:** Validate transition and role; write event; for DISPATCHED run the dispatch step
- **Validation rules:** BR-018
- **Expected outcome:** History recorded
- **Failure scenarios:** Illegal → 409; wrong role → 403

### 11. Proof of delivery
- **Objective:** Evidence of handoff
- **Preconditions:** Delivery ARRIVED; assigned driver
- **Processing steps:** Verify code; validate quantities; set item totals; DELIVERED if all accepted, PARTIALLY_DELIVERED otherwise; order FULFILLED or PARTIALLY_FULFILLED
- **Validation rules:** BR-019, BR-020
- **Expected outcome:** Immutable proof event
- **Failure scenarios:** Wrong code → 422 and counter; five failures → 429

### 12. Failed delivery
- **Objective:** Handle an unsuccessful visit
- **Preconditions:** Delivery DISPATCHED, IN_TRANSIT or ARRIVED
- **Processing steps:** Driver sets FAILED with reason; order DELIVERY_FAILED; all dispatched quantity becomes outstanding
- **Validation rules:** BR-018, BR-021
- **Expected outcome:** Goods stay unavailable until returned
- **Failure scenarios:** Missing reason → 422

### 13. Returns and inspection
- **Objective:** Return goods to control without silently redistributing them
- **Preconditions:** Outstanding quantity exists
- **Processing steps:** Manager records quantity → RETURN_RECEIPT (0,0), inspection PENDING. Inspect: RESTOCK (+on hand if unexpired) or DISPOSE. MISSING lines become LOST
- **Validation rules:** BR-021, BR-022
- **Expected outcome:** Only approved food re-enters stock
- **Failure scenarios:** Over-return or expired restock → 409

### 14. Reconciliation
- **Objective:** Prove quantities add up
- **Preconditions:** Warehouse in scope
- **Processing steps:** Aggregate ledger per product; per delivery item compute delivered, rejected, returned, lost, outstanding; compare counters with ledger sums
- **Validation rules:** BR-027
- **Expected outcome:** Report, with mismatches flagged
- **Failure scenarios:** Invalid period → 422

### 15. AI insight generation
- **Objective:** Explain verified numbers
- **Preconditions:** Warehouse in scope; under rate limit
- **Processing steps:** Compute facts; call Gemini; validate; render; store; or fallback
- **Validation rules:** BR-023 to BR-026
- **Expected outcome:** Stored report; data unchanged
- **Failure scenarios:** See Gemini specification

## Cancelled reservations
Cancelling an ALLOCATED order locks the same rows, sets each RESERVED allocation to RELEASED, decreases `quantity_reserved`, appends RELEASE movements and cancels a PLANNED delivery, all in one transaction. A dispatched order cannot be cancelled; it follows the delivery path instead.

## Returned food
A return never increases on-hand stock automatically. It is quarantined as a `return_items` row with `PENDING`. Only an explicit inspection decision by a manager, on a batch that is still unexpired, produces a RESTOCK movement. Everything else is disposed of or recorded as lost.

## Order state diagram
```mermaid
stateDiagram-v2
  [*] --> PENDING_APPROVAL
  PENDING_APPROVAL --> APPROVED: approve
  PENDING_APPROVAL --> REJECTED: reject
  PENDING_APPROVAL --> CANCELLED: cancel
  APPROVED --> ALLOCATED: allocate
  APPROVED --> CANCELLED: cancel
  ALLOCATED --> CANCELLED: cancel and release
  ALLOCATED --> DISPATCHED: delivery dispatched
  DISPATCHED --> FULFILLED: all delivered
  DISPATCHED --> PARTIALLY_FULFILLED: some rejected
  DISPATCHED --> DELIVERY_FAILED: delivery failed
```

## Delivery state diagram
DELIVERED and PARTIALLY_DELIVERED are reachable only through accepted proof, not through `PATCH`.

```mermaid
stateDiagram-v2
  [*] --> PLANNED
  PLANNED --> DISPATCHED: dispatcher or manager
  PLANNED --> CANCELLED: dispatcher or admin
  DISPATCHED --> IN_TRANSIT: driver
  IN_TRANSIT --> ARRIVED: driver
  ARRIVED --> DELIVERED: accepted proof, all accepted
  ARRIVED --> PARTIALLY_DELIVERED: accepted proof, some rejected
  DISPATCHED --> FAILED: driver
  IN_TRANSIT --> FAILED: driver
  ARRIVED --> FAILED: driver
```

## FEFO allocation activity diagram

```mermaid
flowchart TD
  A[Receive allocate request] --> B{Order APPROVED?}
  B -- no --> X1[409 INVALID_STATE]
  B -- yes --> C[Begin transaction, lock order]
  C --> D[Lock eligible batches ordered by product, expiry, received_at, id]
  D --> E[For each line take stock from earliest expiry]
  E --> F{Every line fully covered?}
  F -- no --> G[Rollback] --> X2[409 INSUFFICIENT_STOCK with shortfalls]
  F -- yes --> H[Increase reserved, insert allocations and RESERVE movements]
  H --> I[Order becomes ALLOCATED, commit]
  I --> J[200 allocations]
```
