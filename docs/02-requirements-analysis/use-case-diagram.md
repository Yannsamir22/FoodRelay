# Use Case Diagram and Specifications (Document 03, part 2)

Mermaid has no native UML use case notation, so actors are boxes, use cases are rounded nodes and the subgraph is the system boundary.

```mermaid
flowchart LR
  AD[Administrator]
  WM[Warehouse Manager]
  DI[Dispatcher]
  DR[Driver]
  CL[Client or Beneficiary]
  subgraph SYS[Food Distribution API]
    U1(["UC-001 User authentication"])
    U2(["UC-002 User and warehouse administration"])
    U3(["UC-003 Supplier registration"])
    U4(["UC-004 Product registration"])
    U5(["UC-005 Batch reception"])
    U6(["UC-006 Inventory monitoring"])
    U7(["UC-007 Order creation"])
    U8(["UC-008 Order approval"])
    U9(["UC-009 FEFO allocation"])
    U10(["UC-010 Route estimation"])
    U11(["UC-011 Delivery assignment"])
    U12(["UC-012 Delivery status update"])
    U13(["UC-013 Proof of delivery"])
    U14(["UC-014 AI operational summary"])
    U15(["UC-015 Order cancellation"])
    U16(["UC-016 Return and inspection"])
    U17(["UC-017 Reconciliation reporting"])
  end
  G[Google Routes API]
  O[Google Gemini API]
  AD --- U1
  AD --- U2
  AD --- U3
  AD --- U4
  AD --- U14
  WM --- U1
  WM --- U3
  WM --- U4
  WM --- U5
  WM --- U6
  WM --- U8
  WM --- U9
  WM --- U14
  WM --- U16
  WM --- U17
  DI --- U1
  DI --- U6
  DI --- U10
  DI --- U11
  DI --- U12
  DI --- U14
  DR --- U1
  DR --- U12
  DR --- U13
  CL --- U1
  CL --- U7
  CL --- U13
  CL --- U15
  U10 --- G
  U14 --- O
```

The diagram shows primary participation; the Administrator may also perform warehouse and dispatch use cases, as the permission matrix defines.

## Use case catalogue
| ID | Name | Primary actor | Requirements |
|---|---|---|---|
| UC-001 | User authentication | Any user | FR-001 |
| UC-002 | User and warehouse administration | Administrator | FR-002, FR-005 |
| UC-003 | Supplier registration | Warehouse Manager | FR-003 |
| UC-004 | Product registration | Warehouse Manager | FR-004 |
| UC-005 | Batch reception | Warehouse Manager | FR-006 |
| UC-006 | Inventory monitoring | Warehouse Manager | FR-007, FR-008 |
| UC-007 | Order creation | Client/Beneficiary | FR-009 |
| UC-008 | Order approval | Warehouse Manager | FR-010 |
| UC-009 | FEFO allocation | Warehouse Manager | FR-011, FR-012 |
| UC-010 | Route estimation | Dispatcher | FR-014, FR-015 |
| UC-011 | Delivery assignment | Dispatcher | FR-015, FR-016 |
| UC-012 | Delivery status update | Driver | FR-017 |
| UC-013 | Proof of delivery | Driver | FR-018 |
| UC-014 | AI operational summary | Warehouse Manager | FR-008, FR-020, FR-021, FR-022 |
| UC-015 | Order cancellation | Client/Beneficiary | FR-013 |
| UC-016 | Return and inspection | Warehouse Manager | FR-019 |
| UC-017 | Reconciliation reporting | Warehouse Manager | FR-023 |

## Specifications

### UC-001 User authentication
- **Primary actor:** Any user · **Supporting:** None
- **Description:** The system shall authenticate an active user by email and password and issue an expiring JWT.
- **Preconditions:** Active account exists
- **Trigger:** User submits credentials
- **Main success scenario:**
  1. Submit email and password
  2. Verify hash
  3. Issue JWT with subject and expiry
  4. Client sends the token on later requests
- **Alternative flow:** Token expired: log in again
- **Exception flow:** Wrong credentials or inactive account: 401. Too many attempts: 429
- **Postconditions:** Authenticated session; no stored server session

### UC-002 User and warehouse administration
- **Primary actor:** Administrator · **Supporting:** None
- **Description:** The system shall allow only an administrator to create, deactivate and assign roles and warehouses to users. The system shall allow an administrator to create warehouses with coordinates.
- **Preconditions:** Administrator authenticated
- **Trigger:** New staff member, driver, client or site
- **Main success scenario:**
  1. Enter account or warehouse data
  2. Validate uniqueness
  3. Save
  4. Assign warehouse scope where relevant
- **Alternative flow:** Deactivate instead of delete
- **Exception flow:** Duplicate email or name: 409. Non-administrator: 403
- **Postconditions:** Account or warehouse available

### UC-003 Supplier registration
- **Primary actor:** Warehouse Manager · **Supporting:** Administrator
- **Description:** The system shall allow an authorized warehouse manager or administrator to register and maintain suppliers.
- **Preconditions:** Manager authenticated
- **Trigger:** A new supplier is engaged
- **Main success scenario:**
  1. Enter supplier details
  2. Check unique name
  3. Save supplier as active
- **Alternative flow:** Update or deactivate an existing supplier
- **Exception flow:** Duplicate name: 409
- **Postconditions:** Supplier selectable at batch reception

### UC-004 Product registration
- **Primary actor:** Warehouse Manager · **Supporting:** Administrator
- **Description:** The system shall allow products to be registered, maintained and listed with a unique SKU and fixed unit.
- **Preconditions:** Manager authenticated
- **Trigger:** A new food item is introduced
- **Main success scenario:**
  1. Enter SKU, name, category, unit, reorder level
  2. Check unique SKU
  3. Save product
- **Alternative flow:** Edit non-unit attributes
- **Exception flow:** Duplicate SKU or unit change after batches: 409
- **Postconditions:** Product can be received and ordered

### UC-005 Batch reception
- **Primary actor:** Warehouse Manager · **Supporting:** Supplier (offline)
- **Description:** The system shall allow an authorized warehouse manager to register an incoming batch with supplier, product, quantity and expiry date.
- **Preconditions:** Product and supplier active; warehouse in scope
- **Trigger:** Goods arrive
- **Main success scenario:**
  1. Enter batch code, quantity, expiry date
  2. Validate
  3. Insert batch and RECEIPT movement in one transaction
  4. Return batch
- **Alternative flow:** Same supplier batch code received again is a conflict; record it with a distinct receipt suffix
- **Exception flow:** Expired or non-positive: 422. Other warehouse: 403
- **Postconditions:** On-hand stock increased and traceable

### UC-006 Inventory monitoring
- **Primary actor:** Warehouse Manager · **Supporting:** Dispatcher, Administrator
- **Description:** The system shall report on-hand, reserved, available and expired quantities per product and warehouse. The system shall record every stock change as an immutable inventory movement.
- **Preconditions:** Authenticated and in scope
- **Trigger:** User opens the stock view
- **Main success scenario:**
  1. Select warehouse or product
  2. System aggregates batches
  3. Show on-hand, reserved, available, expired
  4. Inspect movements if needed
- **Alternative flow:** Filter below reorder level
- **Exception flow:** Out-of-scope warehouse: 403
- **Postconditions:** No data changed

### UC-007 Order creation
- **Primary actor:** Client/Beneficiary · **Supporting:** Administrator (on behalf)
- **Description:** The system shall allow a client to create orders and view only their own orders.
- **Preconditions:** Active products and warehouse
- **Trigger:** Client needs food
- **Main success scenario:**
  1. Choose warehouse, items, quantities and synthetic destination
  2. Validate
  3. Save as PENDING_APPROVAL
- **Alternative flow:** Client cancels before dispatch (UC-015)
- **Exception flow:** Unknown product: 404. Inactive product: 409. Bad quantity: 422
- **Postconditions:** Order awaits approval; no stock reserved

### UC-008 Order approval
- **Primary actor:** Warehouse Manager · **Supporting:** Administrator
- **Description:** The system shall require approval by an authorized user before allocation.
- **Preconditions:** Order PENDING_APPROVAL in scope
- **Trigger:** Pending order appears
- **Main success scenario:**
  1. Review items and stock
  2. Approve
  3. Record approver and time
- **Alternative flow:** Reject with reason
- **Exception flow:** Already decided: 409
- **Postconditions:** Order APPROVED or REJECTED

### UC-009 FEFO allocation
- **Primary actor:** Warehouse Manager · **Supporting:** Administrator
- **Description:** The system shall allocate eligible batches in first-expired, first-out order. The system shall reserve all lines of an order in one transaction or reserve nothing.
- **Preconditions:** Order APPROVED
- **Trigger:** Manager requests allocation
- **Main success scenario:**
  1. Lock order
  2. Lock candidate batches
  3. Select by FEFO
  4. Reserve quantities, insert allocations and RESERVE movements
  5. Set order ALLOCATED and commit
- **Alternative flow:** One line spans several batches
- **Exception flow:** Any shortage: 409 INSUFFICIENT_STOCK with per-product shortfall; nothing changes
- **Postconditions:** Stock reserved exactly once

### UC-010 Route estimation
- **Primary actor:** Dispatcher · **Supporting:** Google Routes API
- **Description:** The system shall obtain road distance and duration from Google Routes through a server-side adapter. When no estimate is available, the system shall return no distance or duration and shall permit manual scheduling.
- **Preconditions:** Order ALLOCATED; coordinates present
- **Trigger:** Dispatcher plans an allocated order
- **Main success scenario:**
  1. Request estimate
  2. Adapter calls computeRoutes
  3. Parse distance and duration
  4. Store and return estimate
- **Alternative flow:** Manual scheduling without an estimate
- **Exception flow:** No route, timeout, quota or credential failure: status UNAVAILABLE with null values
- **Postconditions:** Estimate or unavailability recorded

### UC-011 Delivery assignment
- **Primary actor:** Dispatcher · **Supporting:** Driver
- **Description:** When no estimate is available, the system shall return no distance or duration and shall permit manual scheduling. The system shall maintain vehicles and assign one driver and one vehicle to an allocated order.
- **Preconditions:** Order ALLOCATED; free driver and vehicle
- **Trigger:** Estimate reviewed or unavailable
- **Main success scenario:**
  1. Choose driver, vehicle, schedule and optional route
  2. Validate conflicts
  3. Create delivery PLANNED with one line per allocation
- **Alternative flow:** Cancel a PLANNED delivery and plan again
- **Exception flow:** Driver or vehicle busy: 409
- **Postconditions:** Driver can see the assignment

### UC-012 Delivery status update
- **Primary actor:** Driver · **Supporting:** Dispatcher, Warehouse Manager
- **Description:** The system shall enforce the delivery state machine and record each transition.
- **Preconditions:** Delivery exists
- **Trigger:** A delivery milestone occurs
- **Main success scenario:**
  1. Staff marks DISPATCHED (stock leaves)
  2. Driver marks IN_TRANSIT
  3. Driver marks ARRIVED
  4. Each transition is logged
- **Alternative flow:** Driver marks FAILED with reason
- **Exception flow:** Illegal transition: 409. Unassigned driver: 403/404. Expired reserved batch at dispatch: 409
- **Postconditions:** Status and history updated

### UC-013 Proof of delivery
- **Primary actor:** Driver · **Supporting:** Client/Beneficiary
- **Description:** The system shall accept proof only from the assigned driver with a valid handoff code.
- **Preconditions:** Delivery ARRIVED
- **Trigger:** Driver arrives
- **Main success scenario:**
  1. Client reads handoff code to driver
  2. Driver submits code, recipient name and per-line quantities
  3. System verifies assignment, code and quantities
  4. Set DELIVERED or PARTIALLY_DELIVERED
- **Alternative flow:** Some lines rejected: PARTIALLY_DELIVERED
- **Exception flow:** Wrong code: 422; fifth failure locks proof: 429. Not assigned: 404
- **Postconditions:** Immutable proof event stored

### UC-014 AI operational summary
- **Primary actor:** Warehouse Manager · **Supporting:** Dispatcher, Administrator, Gemini
- **Description:** The system shall record every stock change as an immutable inventory movement. The system shall generate inventory, shortage and delivery summaries from backend-calculated facts without modifying operational data. The system shall reject generated text containing unsupported quantities or unknown fact references. The system shall return a deterministic summary when Gemini cannot be used, and shall disclose missing data.
- **Preconditions:** Warehouse in scope
- **Trigger:** User requests a summary
- **Main success scenario:**
  1. Compute facts
  2. Call Gemini with facts only
  3. Validate structure and placeholders
  4. Substitute values, store and return report
- **Alternative flow:** Deterministic fallback
- **Exception flow:** Timeout, quota, credential, safety block or validation failure: fallback report
- **Postconditions:** Report stored; operational data unchanged

### UC-015 Order cancellation
- **Primary actor:** Client/Beneficiary · **Supporting:** Warehouse Manager, Administrator
- **Description:** The system shall release reservations when an allocated order is cancelled.
- **Preconditions:** Order not dispatched
- **Trigger:** Order no longer needed
- **Main success scenario:**
  1. Submit reason
  2. Release reservations
  3. Cancel planned delivery
  4. Set CANCELLED
- **Alternative flow:** Cancel before allocation: nothing to release
- **Exception flow:** Already dispatched: 409
- **Postconditions:** Reserved stock available again

### UC-016 Return and inspection
- **Primary actor:** Warehouse Manager · **Supporting:** Driver (offline)
- **Description:** The system shall record failed, rejected and returned quantities and hold returns pending inspection.
- **Preconditions:** Delivery FAILED or PARTIALLY_DELIVERED
- **Trigger:** Goods come back
- **Main success scenario:**
  1. Record received quantity and reason
  2. Hold as PENDING
  3. Inspect
  4. Restock or dispose
- **Alternative flow:** Missing goods recorded as lost
- **Exception flow:** Quantity above outstanding or restock of expired batch: 409
- **Postconditions:** Return traceable; no automatic redistribution

### UC-017 Reconciliation reporting
- **Primary actor:** Warehouse Manager · **Supporting:** Administrator
- **Description:** The system shall reconcile dispatched, delivered, rejected, returned, lost and outstanding quantities and verify the ledger.
- **Preconditions:** In-scope warehouse
- **Trigger:** End of day or period
- **Main success scenario:**
  1. Choose period
  2. Aggregate ledger and delivery lines
  3. Compare ledger with batch counters
  4. Show totals and discrepancies
- **Alternative flow:** Export the JSON response
- **Exception flow:** Invalid period: 422
- **Postconditions:** Read-only report
