# Role and Permission Matrix (Document 04)

**Authentication** answers “who is calling?” (password check, then a signed JWT). **Authorization** answers “may this caller do this to this record?” and is evaluated on every request: role check, then resource scope. The token’s user is reloaded from the database so deactivation and role changes apply immediately.

Legend: ✓ allowed, S within assigned warehouse(s), O own records, A assigned delivery, — denied.

## 1. Action matrix
| Resource / action | ADMIN | WAREHOUSE_MANAGER | DISPATCHER | DRIVER | CLIENT |
|---|---|---|---|---|---|
| Users: read, create, update | ✓ | — | — | — | — |
| Warehouses: create | ✓ | — | — | — | — |
| Warehouses: read | ✓ | S | S | — | ✓ (active) |
| Suppliers: read, create, update | ✓ | ✓ | — | — | — |
| Products: read | ✓ | ✓ | ✓ | — | ✓ (active) |
| Products: create, update | ✓ | ✓ | — | — | — |
| Batches: create, read | ✓ | S | — | — | — |
| Inventory: read | ✓ | S | S | — | — |
| Movements: read; adjustment: create | ✓ | S | — | — | — |
| Orders: create | ✓ (for client) | — | — | — | O |
| Orders: read | ✓ | S | S | — | O |
| Orders: approve, reject | ✓ | S | — | — | — |
| Orders: allocate | ✓ | S | — | — | — |
| Orders: cancel | ✓ | S | — | — | O |
| Vehicles: create | ✓ | — | — | — | — |
| Vehicles, drivers: read | ✓ | — | S | — | — |
| Routes: estimate | ✓ | — | S | — | — |
| Deliveries: assign (create) | ✓ | — | S | — | — |
| Deliveries: read | ✓ | S | S | A | O |
| Status: DISPATCHED | ✓ | S | S | — | — |
| Status: IN_TRANSIT, ARRIVED, FAILED | — | — | — | A | — |
| Status: CANCELLED | ✓ | — | S | — | — |
| Handoff code: read | — | — | — | — | O |
| Proof: submit | — | — | — | A | — |
| Returns: record, inspect | ✓ | S | — | — | — |
| AI summary: create, read | ✓ | S | S | — | — |
| Reports: reconciliation | ✓ | S | — | — | — |
| Any record: delete | — | — | — | — | — |

## 2. Resource-level restrictions
- A driver query always filters `deliveries.driver_id = current_user.id`.
- A client query always filters `orders.client_id = current_user.id`; the client sees delivery status but no other client’s data.
- Warehouse staff queries join `warehouse_staff`. Suppliers and products are a shared catalogue.
- A dispatcher assigns only `ALLOCATED` (therefore approved) orders.
- Only an administrator manages accounts. System configuration is environment variables, changed by the deployment operator, not through the API.

## 3. Endpoint access
| Endpoint | Route | Roles |
|---|---|---|
| API-001 | POST `/auth/login` | Public |
| API-002 | GET `/auth/me` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER, CLIENT |
| API-003 | GET `/users` | ADMIN |
| API-004 | POST `/users` | ADMIN |
| API-005 | PATCH `/users/{id}` | ADMIN |
| API-006 | GET `/suppliers` | ADMIN, WAREHOUSE_MANAGER |
| API-007 | POST `/suppliers` | ADMIN, WAREHOUSE_MANAGER |
| API-008 | PATCH `/suppliers/{id}` | ADMIN, WAREHOUSE_MANAGER |
| API-009 | GET `/products` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT |
| API-010 | POST `/products` | ADMIN, WAREHOUSE_MANAGER |
| API-011 | PATCH `/products/{id}` | ADMIN, WAREHOUSE_MANAGER |
| API-012 | GET `/warehouses` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT |
| API-013 | POST `/warehouses` | ADMIN |
| API-014 | POST `/stock/batches` | ADMIN, WAREHOUSE_MANAGER |
| API-015 | GET `/stock/batches` | ADMIN, WAREHOUSE_MANAGER |
| API-016 | GET `/inventory` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER |
| API-017 | GET `/inventory/movements` | ADMIN, WAREHOUSE_MANAGER |
| API-018 | POST `/stock/adjustments` | ADMIN, WAREHOUSE_MANAGER |
| API-019 | POST `/orders` | ADMIN, CLIENT |
| API-020 | GET `/orders` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT |
| API-021 | GET `/orders/{id}` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, CLIENT |
| API-022 | POST `/orders/{id}/approve` | ADMIN, WAREHOUSE_MANAGER |
| API-023 | POST `/orders/{id}/reject` | ADMIN, WAREHOUSE_MANAGER |
| API-024 | POST `/orders/{id}/allocate` | ADMIN, WAREHOUSE_MANAGER |
| API-025 | POST `/orders/{id}/cancel` | ADMIN, WAREHOUSE_MANAGER, CLIENT |
| API-026 | GET `/vehicles` | ADMIN, DISPATCHER |
| API-027 | POST `/vehicles` | ADMIN |
| API-028 | POST `/deliveries/routes/estimate` | ADMIN, DISPATCHER |
| API-029 | POST `/deliveries` | ADMIN, DISPATCHER |
| API-030 | GET `/deliveries` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER, CLIENT |
| API-031 | GET `/deliveries/{id}` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER, CLIENT |
| API-032 | PATCH `/deliveries/{id}/status` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER, DRIVER |
| API-033 | GET `/deliveries/{id}/handoff-code` | CLIENT |
| API-034 | POST `/deliveries/{id}/proof` | DRIVER |
| API-035 | POST `/deliveries/{id}/returns` | ADMIN, WAREHOUSE_MANAGER |
| API-036 | POST `/returns/{id}/inspection` | ADMIN, WAREHOUSE_MANAGER |
| API-037 | GET `/drivers` | ADMIN, DISPATCHER |
| API-038 | POST `/insights/ai/summary` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER |
| API-039 | GET `/insights/ai/reports/{id}` | ADMIN, WAREHOUSE_MANAGER, DISPATCHER |
| API-040 | GET `/reports/reconciliation` | ADMIN, WAREHOUSE_MANAGER |
