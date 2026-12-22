# REST API Design Specification (Document 08)

Status: **planned contract**. No endpoint is implemented or tested. Machine-readable form: [openapi.yaml](openapi.yaml). Examples: [api-examples.md](api-examples.md).

## 1. Overview and conventions
- Base path `/api/v1`; JSON over HTTPS in deployment (HTTP on localhost only).
- Resources are plural nouns. State changes with business meaning are sub-resources or actions (`/orders/{id}/allocate`).
- `GET` reads without side effects, `POST` creates or performs an action, `PATCH` changes part of a resource. No `DELETE` is exposed: records are deactivated or cancelled to keep history.
- Identifiers are UUIDs; timestamps are ISO 8601 UTC; dates are `YYYY-MM-DD`; quantities are whole units of the product.
- `/stock/batches` and `/stock/adjustments` are write-side stock resources; `/inventory` is the read model.

## 2. Authentication and authorization
`POST /auth/login` (JSON) returns a 30-minute JWT sent as `Authorization: Bearer <token>`. Authentication establishes identity (failure: 401). Authorization then checks role (failure: 403) and resource scope. A resource outside a user’s ownership or assignment returns **404**, so its existence is not disclosed. A role that may never use the endpoint receives 403. See the [permission matrix](../02-requirements-analysis/role-permission-matrix.md).

## 3. Validation, pagination, filtering, sorting
- Pydantic models forbid unknown fields; FastAPI’s default 422 handler is replaced with the standard error body.
- Lists accept `page` (default 1) and `page_size` (default 20, maximum 100) and return `items, page, page_size, total`.
- Filters are listed per endpoint and combine with AND. Scope filters are applied by the server and cannot be widened by a query.
- `sort` takes one allow-listed field, `-` for descending (for example `-created_at`). Unknown values give 422.

## 4. Errors and status codes
```json
{
  "error": {
    "code": "INSUFFICIENT_STOCK",
    "message": "The order cannot be fully allocated.",
    "details": [
      {
        "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
        "requested": 12,
        "available": 5,
        "shortfall": 7
      }
    ],
    "request_id": "req-7f3a"
  }
}
```

| Status | Default code | Meaning |
|---|---|---|
| 200 / 201 | — | Success / created |
| 401 | UNAUTHENTICATED | Missing, invalid or expired token, or bad credentials |
| 403 | FORBIDDEN | Role or warehouse scope not permitted |
| 404 | NOT_FOUND | Resource absent or not visible to the caller |
| 409 | CONFLICT | State, uniqueness or stock conflict |
| 422 | VALIDATION_ERROR | Input failed validation |
| 429 | RATE_LIMITED | Rate or attempt limit reached |
| 500 | INTERNAL_ERROR | Unexpected server error |

Specific 409 codes: `INSUFFICIENT_STOCK`, `INVALID_STATE`, `DUPLICATE`, `RESOURCE_BUSY`, `EXPIRED_STOCK`. A provider failure is **not** an API error: route estimation returns 200 with `UNAVAILABLE`, and summaries return 200 with `source=FALLBACK`.

### Validation error example
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed.",
    "details": [
      {
        "field": "items.0.quantity",
        "issue": "must be greater than 0"
      }
    ],
    "request_id": "req-7f3b"
  }
}
```

### Authorization failure example
```json
{
  "error": {
    "code": "FORBIDDEN",
    "message": "Your role cannot perform this action.",
    "details": [],
    "request_id": "req-7f3c"
  }
}
```

## 5. Endpoint catalogue

| ID | Method | Route | Roles | Module |
|---|---|---|---|---|
| API-001 | POST | `/auth/login` | Public | auth |
| API-002 | GET | `/auth/me` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER, CLIENT | auth |
| API-003 | GET | `/users` | ADMIN | auth |
| API-004 | POST | `/users` | ADMIN | auth |
| API-005 | PATCH | `/users/{id}` | ADMIN | auth |
| API-006 | GET | `/suppliers` | ADMIN, WAREHOUSE_MANAGER | catalog |
| API-007 | POST | `/suppliers` | ADMIN, WAREHOUSE_MANAGER | catalog |
| API-008 | PATCH | `/suppliers/{id}` | ADMIN, WAREHOUSE_MANAGER | catalog |
| API-009 | GET | `/products` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT | catalog |
| API-010 | POST | `/products` | ADMIN, WAREHOUSE_MANAGER | catalog |
| API-011 | PATCH | `/products/{id}` | ADMIN, WAREHOUSE_MANAGER | catalog |
| API-012 | GET | `/warehouses` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT | catalog |
| API-013 | POST | `/warehouses` | ADMIN | catalog |
| API-014 | POST | `/stock/batches` | ADMIN, WAREHOUSE_MANAGER | inventory |
| API-015 | GET | `/stock/batches` | ADMIN, WAREHOUSE_MANAGER | inventory |
| API-016 | GET | `/inventory` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER | inventory |
| API-017 | GET | `/inventory/movements` | ADMIN, WAREHOUSE_MANAGER | inventory |
| API-018 | POST | `/stock/adjustments` | ADMIN, WAREHOUSE_MANAGER | inventory |
| API-019 | POST | `/orders` | ADMIN, CLIENT | orders |
| API-020 | GET | `/orders` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT | orders |
| API-021 | GET | `/orders/{id}` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT | orders |
| API-022 | POST | `/orders/{id}/approve` | ADMIN, WAREHOUSE_MANAGER | orders |
| API-023 | POST | `/orders/{id}/reject` | ADMIN, WAREHOUSE_MANAGER | orders |
| API-024 | POST | `/orders/{id}/allocate` | ADMIN, WAREHOUSE_MANAGER | orders |
| API-025 | POST | `/orders/{id}/cancel` | ADMIN, WAREHOUSE_MANAGER, CLIENT | orders |
| API-026 | GET | `/vehicles` | ADMIN, DISPATCHER | deliveries |
| API-027 | POST | `/vehicles` | ADMIN | deliveries |
| API-028 | POST | `/deliveries/routes/estimate` | ADMIN, DISPATCHER | deliveries |
| API-029 | POST | `/deliveries` | ADMIN, DISPATCHER | deliveries |
| API-030 | GET | `/deliveries` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER, CLIENT | deliveries |
| API-031 | GET | `/deliveries/{id}` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER, CLIENT | deliveries |
| API-032 | PATCH | `/deliveries/{id}/status` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER | deliveries |
| API-033 | GET | `/deliveries/{id}/handoff-code` | CLIENT | deliveries |
| API-034 | POST | `/deliveries/{id}/proof` | DRIVER | deliveries |
| API-035 | POST | `/deliveries/{id}/returns` | ADMIN, WAREHOUSE_MANAGER | deliveries |
| API-036 | POST | `/returns/{id}/inspection` | ADMIN, WAREHOUSE_MANAGER | deliveries |
| API-037 | GET | `/drivers` | ADMIN, DISPATCHER | deliveries |
| API-038 | POST | `/insights/ai/summary` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER | insights |
| API-039 | GET | `/insights/ai/reports/{id}` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER | insights |
| API-040 | GET | `/reports/reconciliation` | ADMIN, WAREHOUSE_MANAGER | reports |

## 6. Endpoint details
Every request may send `X-Request-ID`; the server generates one otherwise. Authenticated requests send `Authorization`; requests with a body send `Content-Type: application/json`.

### API-001 — POST `/auth/login`
Obtain a JWT access token.
- **Authentication / role:** None (public)
- **Path parameters:** none · **Query:** none
- **Request body:** LoginRequest · **Success:** 200 Token
- **Errors:** 401 UNAUTHENTICATED, 422 VALIDATION_ERROR, 429 RATE_LIMITED, 500 INTERNAL_ERROR
- **Business validation:** Generic failure message; account must be active

### API-002 — GET `/auth/me`
Return the authenticated user.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER, CLIENT
- **Path parameters:** none · **Query:** none
- **Request body:** none · **Success:** 200 User
- **Errors:** 401 UNAUTHENTICATED, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-003 — GET `/users`
List user accounts.
- **Authentication / role:** Bearer JWT; ADMIN
- **Path parameters:** none · **Query:** role, is_active, page, page_size, sort
- **Request body:** none · **Success:** 200 UserPage
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-004 — POST `/users`
Create a user account.
- **Authentication / role:** Bearer JWT; ADMIN
- **Path parameters:** none · **Query:** none
- **Request body:** UserCreate · **Success:** 201 User
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Email unique; password at least 12 characters

### API-005 — PATCH `/users/{id}`
Change role, active flag or warehouse assignments.
- **Authentication / role:** Bearer JWT; ADMIN
- **Path parameters:** id · **Query:** none
- **Request body:** UserUpdate · **Success:** 200 User
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Cannot deactivate the last active administrator

### API-006 — GET `/suppliers`
List suppliers.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** none · **Query:** is_active, search, page, page_size, sort
- **Request body:** none · **Success:** 200 SupplierPage
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-007 — POST `/suppliers`
Register a supplier.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** none · **Query:** none
- **Request body:** SupplierCreate · **Success:** 201 Supplier
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Name unique

### API-008 — PATCH `/suppliers/{id}`
Update or deactivate a supplier.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** id · **Query:** none
- **Request body:** SupplierUpdate · **Success:** 200 Supplier
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-009 — GET `/products`
List food products.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT
- **Path parameters:** none · **Query:** is_active, category, search, page, page_size, sort
- **Request body:** none · **Success:** 200 ProductPage
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-010 — POST `/products`
Register a food product.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** none · **Query:** none
- **Request body:** ProductCreate · **Success:** 201 Product
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** SKU unique; unit required

### API-011 — PATCH `/products/{id}`
Update or deactivate a product.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** id · **Query:** none
- **Request body:** ProductUpdate · **Success:** 200 Product
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Unit is immutable once batches exist

### API-012 — GET `/warehouses`
List warehouses in scope.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT
- **Path parameters:** none · **Query:** page, page_size, sort
- **Request body:** none · **Success:** 200 WarehousePage
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-013 — POST `/warehouses`
Create a warehouse.
- **Authentication / role:** Bearer JWT; ADMIN
- **Path parameters:** none · **Query:** none
- **Request body:** WarehouseCreate · **Success:** 201 Warehouse
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Valid latitude and longitude

### API-014 — POST `/stock/batches`
Receive a food batch.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** none · **Query:** none
- **Request body:** BatchCreate · **Success:** 201 Batch
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Expiry after today; quantity > 0; supplier and product active

### API-015 — GET `/stock/batches`
List batches.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** none · **Query:** warehouse_id, product_id, expiring_within_days, page, page_size, sort
- **Request body:** none · **Success:** 200 BatchPage
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-016 — GET `/inventory`
Stock position per product and warehouse.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, DISPATCHER
- **Path parameters:** none · **Query:** warehouse_id, product_id, below_reorder_level, page, page_size, sort
- **Request body:** none · **Success:** 200 InventoryPage
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-017 — GET `/inventory/movements`
Append-only movement ledger.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** none · **Query:** warehouse_id, batch_id, type, from, to, page, page_size, sort
- **Request body:** none · **Success:** 200 MovementPage
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-018 — POST `/stock/adjustments`
Record a counted correction or disposal.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** none · **Query:** none
- **Request body:** AdjustmentCreate · **Success:** 201 Movement
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Reason mandatory; result cannot fall below reserved quantity

### API-019 — POST `/orders`
Create an order.
- **Authentication / role:** Bearer JWT; ADMIN, CLIENT
- **Path parameters:** none · **Query:** none
- **Request body:** OrderCreate · **Success:** 201 Order
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** At least one item; unique products; quantity > 0; active warehouse

### API-020 — GET `/orders`
List orders in scope.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT
- **Path parameters:** none · **Query:** status, warehouse_id, from, to, page, page_size, sort
- **Request body:** none · **Success:** 200 OrderPage
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-021 — GET `/orders/{id}`
Order with items and allocations.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT
- **Path parameters:** id · **Query:** none
- **Request body:** none · **Success:** 200 Order
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-022 — POST `/orders/{id}/approve`
Approve a pending order.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** id · **Query:** none
- **Request body:** none · **Success:** 200 Order
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Status PENDING_APPROVAL

### API-023 — POST `/orders/{id}/reject`
Reject a pending order.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** id · **Query:** none
- **Request body:** ReasonBody · **Success:** 200 Order
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Status PENDING_APPROVAL; reason mandatory

### API-024 — POST `/orders/{id}/allocate`
Atomically reserve stock using FEFO.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** id · **Query:** none
- **Request body:** none · **Success:** 200 AllocationResult
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Status APPROVED; every line fully satisfiable

### API-025 — POST `/orders/{id}/cancel`
Cancel an order and release reservations.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, CLIENT
- **Path parameters:** id · **Query:** none
- **Request body:** ReasonBody · **Success:** 200 Order
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Status PENDING_APPROVAL, APPROVED or ALLOCATED

### API-026 — GET `/vehicles`
List vehicles.
- **Authentication / role:** Bearer JWT; ADMIN, DISPATCHER
- **Path parameters:** none · **Query:** warehouse_id, is_active, page, page_size, sort
- **Request body:** none · **Success:** 200 VehiclePage
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-027 — POST `/vehicles`
Register a vehicle.
- **Authentication / role:** Bearer JWT; ADMIN
- **Path parameters:** none · **Query:** none
- **Request body:** VehicleCreate · **Success:** 201 Vehicle
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Registration number unique

### API-028 — POST `/deliveries/routes/estimate`
Estimate road distance and duration.
- **Authentication / role:** Bearer JWT; ADMIN, DISPATCHER
- **Path parameters:** none · **Query:** none
- **Request body:** RouteRequest · **Success:** 200 RouteEstimate
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Order ALLOCATED; warehouse and order have coordinates

### API-029 — POST `/deliveries`
Plan a delivery and assign driver and vehicle.
- **Authentication / role:** Bearer JWT; ADMIN, DISPATCHER
- **Path parameters:** none · **Query:** none
- **Request body:** DeliveryCreate · **Success:** 201 Delivery
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Order ALLOCATED; no other active delivery; driver and vehicle free

### API-030 — GET `/deliveries`
List deliveries in scope.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER, CLIENT
- **Path parameters:** none · **Query:** status, driver_id, from, to, page, page_size, sort
- **Request body:** none · **Success:** 200 DeliveryPage
- **Errors:** 401 UNAUTHENTICATED, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-031 — GET `/deliveries/{id}`
Delivery with items and event history.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER, CLIENT
- **Path parameters:** id · **Query:** none
- **Request body:** none · **Success:** 200 Delivery
- **Errors:** 401 UNAUTHENTICATED, 404 NOT_FOUND, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-032 — PATCH `/deliveries/{id}/status`
Apply a delivery status transition.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER
- **Path parameters:** id · **Query:** none
- **Request body:** StatusChange · **Success:** 200 Delivery
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Transition and role permitted by the state machine; reason required for FAILED and CANCELLED

### API-033 — GET `/deliveries/{id}/handoff-code`
Show the one-time handoff code to the ordering client.
- **Authentication / role:** Bearer JWT; CLIENT
- **Path parameters:** id · **Query:** none
- **Request body:** none · **Success:** 200 HandoffCode
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Own order; delivery DISPATCHED, IN_TRANSIT or ARRIVED

### API-034 — POST `/deliveries/{id}/proof`
Submit proof of handoff.
- **Authentication / role:** Bearer JWT; DRIVER
- **Path parameters:** id · **Query:** none
- **Request body:** ProofCreate · **Success:** 201 Delivery
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 429 RATE_LIMITED, 500 INTERNAL_ERROR
- **Business validation:** Assigned driver; status ARRIVED; correct code; quantities balance

### API-035 — POST `/deliveries/{id}/returns`
Record goods received back at the warehouse.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** id · **Query:** none
- **Request body:** ReturnCreate · **Success:** 201 ReturnList
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Quantity not above outstanding quantity

### API-036 — POST `/returns/{id}/inspection`
Record the inspection decision for a return line.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** id · **Query:** none
- **Request body:** InspectionCreate · **Success:** 200 ReturnItem
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** Status PENDING; restock refused if batch expired

### API-037 — GET `/drivers`
List drivers and whether each is free.
- **Authentication / role:** Bearer JWT; ADMIN, DISPATCHER
- **Path parameters:** none · **Query:** warehouse_id, page, page_size, sort
- **Request body:** none · **Success:** 200 DriverPage
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-038 — POST `/insights/ai/summary`
Generate a grounded operational summary.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, DISPATCHER
- **Path parameters:** none · **Query:** none
- **Request body:** SummaryRequest · **Success:** 200 AiReport
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 422 VALIDATION_ERROR, 429 RATE_LIMITED, 500 INTERNAL_ERROR
- **Business validation:** Warehouse in scope; period at most 31 days

### API-039 — GET `/insights/ai/reports/{id}`
Retrieve a stored summary with its fact snapshot.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER, DISPATCHER
- **Path parameters:** id · **Query:** none
- **Request body:** none · **Success:** 200 AiReport
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 404 NOT_FOUND, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation

### API-040 — GET `/reports/reconciliation`
Reconcile stock and delivery quantities.
- **Authentication / role:** Bearer JWT; ADMIN, WAREHOUSE_MANAGER
- **Path parameters:** none · **Query:** warehouse_id, from, to
- **Request body:** none · **Success:** 200 Reconciliation
- **Errors:** 401 UNAUTHENTICATED, 403 FORBIDDEN, 422 VALIDATION_ERROR, 500 INTERNAL_ERROR
- **Business validation:** None beyond schema validation
