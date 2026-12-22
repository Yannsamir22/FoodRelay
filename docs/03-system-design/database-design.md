# Database Design (Document 06)
Planned PostgreSQL schema, managed by Alembic. Relationships and diagram: [erd.md](erd.md).

## 1. Overview
18 tables: the 14 proposed, plus four additions.
| Added table | Why it is necessary |
|---|---|
| warehouse_staff | Resource-level authorization needs to know which warehouses a user serves |
| delivery_items | Delivered and rejected quantities are per allocation; one total per delivery loses batch traceability |
| delivery_events | `proof_events` covers handoff only; status history needs its own append-only record |
| return_items | Returns arrive later and in parts, and need their own inspection state |

All foreign keys are `ON DELETE RESTRICT` (except where noted), indexed where used in joins. Money is out of scope. Quantities are whole units.

## 2. Table specifications and data dictionary

### users
Accounts for all five roles. **Deletion:** Deactivate only.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| email | varchar(254) | NO | — | UQ | Email |
| password_hash | text | NO | — | — | Password hash |
| full_name | varchar(120) | NO | — | — | Full name |
| role | varchar(20) | NO | — | — | Role |
| is_active | boolean | NO | `true` | — | Is active |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |
| updated_at | timestamptz | NO | `now()` | — | Audit: last change (UTC) |

Constraints and indexes: `CHECK role IN the five roles`; `unique index on lower(email)`.

### warehouses
Storage and dispatch sites. **Deletion:** Deactivate only.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| name | varchar(120) | NO | — | UQ | Name |
| latitude | numeric(9,6) | NO | — | — | Latitude |
| longitude | numeric(9,6) | NO | — | — | Longitude |
| is_active | boolean | NO | `true` | — | Is active |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |
| updated_at | timestamptz | NO | `now()` | — | Audit: last change (UTC) |

Constraints and indexes: `CHECK latitude BETWEEN -90 AND 90`; `CHECK longitude BETWEEN -180 AND 180`.

### warehouse_staff
ADDED: scopes managers, dispatchers and drivers to warehouses. **Deletion:** Row may be deleted.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| user_id | uuid | NO | — | PK, FK users | Reference to users |
| warehouse_id | uuid | NO | — | PK, FK warehouses | Reference to warehouses |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |

Constraints and indexes: `PRIMARY KEY (user_id, warehouse_id)`.

### suppliers
Food suppliers. **Deletion:** Deactivate only.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| name | varchar(150) | NO | — | UQ | Name |
| contact_email | varchar(254) | YES | — | — | Contact email |
| phone | varchar(30) | YES | — | — | Phone |
| is_active | boolean | NO | `true` | — | Is active |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |
| updated_at | timestamptz | NO | `now()` | — | Audit: last change (UTC) |

Constraints and indexes: `unique name`.

### food_products
Product catalogue. **Deletion:** Deactivate only.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| sku | varchar(40) | NO | — | UQ | Sku |
| name | varchar(150) | NO | — | — | Name |
| category | varchar(60) | NO | — | — | Category |
| unit | varchar(30) | NO | — | — | Unit |
| reorder_level | integer | YES | — | — | Reorder level |
| is_active | boolean | NO | `true` | — | Is active |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |
| updated_at | timestamptz | NO | `now()` | — | Audit: last change (UTC) |

Constraints and indexes: `CHECK reorder_level >= 0`.

### batches
Traceable stock lots with cached counters. **Deletion:** Never deleted.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| product_id | uuid | NO | — | FK food_products | Reference to food_products |
| warehouse_id | uuid | NO | — | FK warehouses | Reference to warehouses |
| supplier_id | uuid | NO | — | FK suppliers | Reference to suppliers |
| batch_code | varchar(60) | NO | — | — | Batch code |
| expiry_date | date | NO | — | — | Expiry date |
| received_at | timestamptz | NO | `now()` | — | Received at |
| quantity_received | integer | NO | — | — | Quantity received |
| quantity_on_hand | integer | NO | — | — | Cached physical units |
| quantity_reserved | integer | NO | `0` | — | Cached reserved units |
| updated_at | timestamptz | NO | `now()` | — | Audit: last change (UTC) |

Constraints and indexes: `CHECK quantity_received > 0`; `CHECK quantity_on_hand >= 0`; `CHECK quantity_reserved BETWEEN 0 AND quantity_on_hand`; `UNIQUE (warehouse_id, supplier_id, product_id, batch_code)`; `INDEX (warehouse_id, product_id, expiry_date, received_at, id)`.

### inventory_movements
Append-only stock ledger. **Deletion:** Never updated or deleted.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| batch_id | uuid | NO | — | FK batches | Reference to batches |
| movement_type | varchar(20) | NO | — | — | Movement type |
| quantity | integer | NO | — | — | Quantity |
| delta_on_hand | integer | NO | — | — | Delta on hand |
| delta_reserved | integer | NO | — | — | Delta reserved |
| allocation_id | uuid | YES | — | FK allocations | Reference to allocations |
| return_item_id | uuid | YES | — | FK return_items | Reference to return_items |
| reason | varchar(300) | YES | — | — | Reason |
| actor_id | uuid | NO | — | FK users | Reference to users |
| request_id | varchar(64) | NO | — | — | Correlates with logs |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |

Constraints and indexes: `CHECK quantity > 0`; `CHECK movement_type IN (RECEIPT,RESERVE,RELEASE,DISPATCH,RETURN_RECEIPT,RESTOCK,DISPOSAL,ADJUSTMENT)`; `INDEX (batch_id, created_at)`; `trigger rejects UPDATE and DELETE`.

### orders
Beneficiary orders. **Deletion:** Cancel, never delete.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| client_id | uuid | NO | — | FK users | Reference to users |
| warehouse_id | uuid | NO | — | FK warehouses | Reference to warehouses |
| status | varchar(24) | NO | `PENDING_APPROVAL` | — | Status |
| destination_label | varchar(200) | NO | — | — | Destination label |
| destination_latitude | numeric(9,6) | NO | — | — | Destination latitude |
| destination_longitude | numeric(9,6) | NO | — | — | Destination longitude |
| approved_by | uuid | YES | — | FK users | Reference to users |
| approved_at | timestamptz | YES | — | — | Approved at |
| status_reason | varchar(300) | YES | — | — | Status reason |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |
| updated_at | timestamptz | NO | `now()` | — | Audit: last change (UTC) |

Constraints and indexes: `CHECK status IN the order states`; `INDEX (client_id, created_at)`; `INDEX (warehouse_id, status)`.

### order_items
Order lines. **Deletion:** Cascade only with a purged order (not exposed).

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| order_id | uuid | NO | — | FK orders | Reference to orders |
| product_id | uuid | NO | — | FK food_products | Reference to food_products |
| quantity | integer | NO | — | — | Quantity |

Constraints and indexes: `CHECK quantity > 0`; `UNIQUE (order_id, product_id)`.

### allocations
Reservation of a batch for an order line. **Deletion:** Never deleted.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| order_item_id | uuid | NO | — | FK order_items | Reference to order_items |
| batch_id | uuid | NO | — | FK batches | Reference to batches |
| quantity | integer | NO | — | — | Quantity |
| status | varchar(12) | NO | `RESERVED` | — | Status |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |

Constraints and indexes: `CHECK quantity > 0`; `CHECK status IN (RESERVED,RELEASED,DISPATCHED)`; `UNIQUE (order_item_id, batch_id) WHERE status <> RELEASED`; `INDEX (batch_id)`.

### vehicles
Delivery vehicles. **Deletion:** Deactivate only.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| warehouse_id | uuid | NO | — | FK warehouses | Reference to warehouses |
| registration_number | varchar(20) | NO | — | UQ | Registration number |
| description | varchar(100) | YES | — | — | Description |
| is_active | boolean | NO | `true` | — | Is active |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |

Constraints and indexes: `unique registration`.

### delivery_routes
Stored route estimate or unavailability. **Deletion:** Retained.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| order_id | uuid | NO | — | FK orders | Reference to orders |
| status | varchar(12) | NO | — | — | Status |
| distance_meters | integer | YES | — | — | Distance meters |
| duration_seconds | integer | YES | — | — | Duration seconds |
| failure_reason | varchar(30) | YES | — | — | Failure reason |
| requested_by | uuid | NO | — | FK users | Reference to users |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |

Constraints and indexes: `CHECK status IN (ESTIMATED,UNAVAILABLE)`; `CHECK (status=ESTIMATED AND distance_meters IS NOT NULL AND duration_seconds IS NOT NULL) OR (status=UNAVAILABLE AND distance_meters IS NULL AND duration_seconds IS NULL)`.

### deliveries
Dispatch of one order. **Deletion:** Cancel, never delete.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| order_id | uuid | NO | — | FK orders | Reference to orders |
| route_id | uuid | YES | — | FK delivery_routes | Reference to delivery_routes |
| driver_id | uuid | NO | — | FK users | Reference to users |
| vehicle_id | uuid | NO | — | FK vehicles | Reference to vehicles |
| status | varchar(24) | NO | `PLANNED` | — | Status |
| scheduled_at | timestamptz | NO | — | — | Scheduled at |
| dispatched_at | timestamptz | YES | — | — | Dispatched at |
| completed_at | timestamptz | YES | — | — | Completed at |
| failure_reason | varchar(300) | YES | — | — | Failure reason |
| proof_attempts | smallint | NO | `0` | — | Wrong-code counter |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |
| updated_at | timestamptz | NO | `now()` | — | Audit: last change (UTC) |

Constraints and indexes: `CHECK proof_attempts BETWEEN 0 AND 5`; `partial UNIQUE (order_id), (driver_id), (vehicle_id) WHERE status IN (PLANNED,DISPATCHED,IN_TRANSIT,ARRIVED)`.

### delivery_items
ADDED: per-allocation outcome, required for reconciliation. **Deletion:** Retained.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| delivery_id | uuid | NO | — | FK deliveries | Reference to deliveries |
| allocation_id | uuid | NO | — | FK allocations | Reference to allocations |
| quantity_dispatched | integer | NO | `0` | — | Quantity dispatched |
| quantity_delivered | integer | NO | `0` | — | Quantity delivered |
| quantity_rejected | integer | NO | `0` | — | Quantity rejected |

Constraints and indexes: `UNIQUE (delivery_id, allocation_id)`; `CHECK quantity_delivered >= 0 AND quantity_rejected >= 0 AND quantity_delivered + quantity_rejected <= quantity_dispatched`.

### delivery_events
ADDED: status transition history. **Deletion:** Append-only.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| delivery_id | uuid | NO | — | FK deliveries | Reference to deliveries |
| from_status | varchar(24) | YES | — | — | From status |
| to_status | varchar(24) | NO | — | — | To status |
| actor_id | uuid | NO | — | FK users | Reference to users |
| note | varchar(300) | YES | — | — | Note |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |

Constraints and indexes: `INDEX (delivery_id, created_at)`.

### proof_events
Accepted and refused proof submissions. **Deletion:** Append-only.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| delivery_id | uuid | NO | — | FK deliveries | Reference to deliveries |
| driver_id | uuid | NO | — | FK users | Reference to users |
| outcome | varchar(10) | NO | — | — | Outcome |
| recipient_name | varchar(120) | YES | — | — | Recipient name |
| note | varchar(300) | YES | — | — | Note |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |

Constraints and indexes: `CHECK outcome IN (ACCEPTED,REFUSED)`; `UNIQUE (delivery_id) WHERE outcome=ACCEPTED`.

### return_items
ADDED: goods returned or lost, with inspection state. **Deletion:** Retained.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| delivery_item_id | uuid | NO | — | FK delivery_items | Reference to delivery_items |
| quantity | integer | NO | — | — | Quantity |
| reason | varchar(15) | NO | — | — | Reason |
| inspection_status | varchar(12) | NO | `PENDING` | — | Inspection status |
| inspected_by | uuid | YES | — | FK users | Reference to users |
| inspected_at | timestamptz | YES | — | — | Inspected at |
| inspection_note | varchar(300) | YES | — | — | Inspection note |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |

Constraints and indexes: `CHECK quantity > 0`; `CHECK reason IN (REJECTED,UNDELIVERED,DAMAGED,MISSING)`; `CHECK inspection_status IN (PENDING,RESTOCKED,DISPOSED,LOST)`.

### ai_reports
Summary snapshots and provenance. **Deletion:** Retained for the project; purge optional.

| Column | Type | Null | Default | Key | Meaning |
|---|---|---|---|---|---|
| id | uuid | NO | `gen_random_uuid()` | PK | Surrogate identifier |
| warehouse_id | uuid | NO | — | FK warehouses | Reference to warehouses |
| requested_by | uuid | NO | — | FK users | Reference to users |
| report_type | varchar(12) | NO | — | — | Report type |
| period_from | date | NO | — | — | Period from |
| period_to | date | NO | — | — | Period to |
| facts | jsonb | NO | — | — | Frozen backend facts |
| output | jsonb | NO | — | — | Returned summary |
| source | varchar(8) | NO | — | — | Source |
| fallback_reason | varchar(30) | YES | — | — | Fallback reason |
| model | varchar(60) | YES | — | — | Model |
| input_tokens | integer | YES | — | — | Input tokens |
| output_tokens | integer | YES | — | — | Output tokens |
| created_at | timestamptz | NO | `now()` | — | Audit: creation time (UTC) |

Constraints and indexes: `CHECK source IN (AI,FALLBACK)`; `CHECK report_type IN (INVENTORY,SHORTAGE,DELIVERY)`; `INDEX (warehouse_id, created_at)`.

## 3. Constraint register
| ID | Table | Constraint |
|---|---|---|
| DB-001 | users | `CHECK role IN the five roles` |
| DB-002 | users | `unique index on lower(email)` |
| DB-003 | warehouses | `CHECK latitude BETWEEN -90 AND 90` |
| DB-004 | warehouses | `CHECK longitude BETWEEN -180 AND 180` |
| DB-005 | warehouse_staff | `PRIMARY KEY (user_id, warehouse_id)` |
| DB-006 | suppliers | `unique name` |
| DB-007 | food_products | `CHECK reorder_level >= 0` |
| DB-008 | batches | `CHECK quantity_received > 0` |
| DB-009 | batches | `CHECK quantity_on_hand >= 0` |
| DB-010 | batches | `CHECK quantity_reserved BETWEEN 0 AND quantity_on_hand` |
| DB-011 | batches | `UNIQUE (warehouse_id, supplier_id, product_id, batch_code)` |
| DB-012 | batches | `INDEX (warehouse_id, product_id, expiry_date, received_at, id)` |
| DB-013 | inventory_movements | `CHECK quantity > 0` |
| DB-014 | inventory_movements | `CHECK movement_type IN (RECEIPT,RESERVE,RELEASE,DISPATCH,RETURN_RECEIPT,RESTOCK,DISPOSAL,ADJUSTMENT)` |
| DB-015 | inventory_movements | `INDEX (batch_id, created_at)` |
| DB-016 | inventory_movements | `trigger rejects UPDATE and DELETE` |
| DB-017 | orders | `CHECK status IN the order states` |
| DB-018 | orders | `INDEX (client_id, created_at)` |
| DB-019 | orders | `INDEX (warehouse_id, status)` |
| DB-020 | order_items | `CHECK quantity > 0` |
| DB-021 | order_items | `UNIQUE (order_id, product_id)` |
| DB-022 | allocations | `CHECK quantity > 0` |
| DB-023 | allocations | `CHECK status IN (RESERVED,RELEASED,DISPATCHED)` |
| DB-024 | allocations | `UNIQUE (order_item_id, batch_id) WHERE status <> RELEASED` |
| DB-025 | allocations | `INDEX (batch_id)` |
| DB-026 | vehicles | `unique registration` |
| DB-027 | delivery_routes | `CHECK status IN (ESTIMATED,UNAVAILABLE)` |
| DB-028 | delivery_routes | `CHECK (status=ESTIMATED AND distance_meters IS NOT NULL AND duration_seconds IS NOT NULL) OR (status=UNAVAILABLE AND distance_meters IS NULL AND duration_seconds IS NULL)` |
| DB-029 | deliveries | `CHECK proof_attempts BETWEEN 0 AND 5` |
| DB-030 | deliveries | `partial UNIQUE (order_id), (driver_id), (vehicle_id) WHERE status IN (PLANNED,DISPATCHED,IN_TRANSIT,ARRIVED)` |
| DB-031 | delivery_items | `UNIQUE (delivery_id, allocation_id)` |
| DB-032 | delivery_items | `CHECK quantity_delivered >= 0 AND quantity_rejected >= 0 AND quantity_delivered + quantity_rejected <= quantity_dispatched` |
| DB-033 | delivery_events | `INDEX (delivery_id, created_at)` |
| DB-034 | proof_events | `CHECK outcome IN (ACCEPTED,REFUSED)` |
| DB-035 | proof_events | `UNIQUE (delivery_id) WHERE outcome=ACCEPTED` |
| DB-036 | return_items | `CHECK quantity > 0` |
| DB-037 | return_items | `CHECK reason IN (REJECTED,UNDELIVERED,DAMAGED,MISSING)` |
| DB-038 | return_items | `CHECK inspection_status IN (PENDING,RESTOCKED,DISPOSED,LOST)` |
| DB-039 | ai_reports | `CHECK source IN (AI,FALLBACK)` |
| DB-040 | ai_reports | `CHECK report_type IN (INVENTORY,SHORTAGE,DELIVERY)` |
| DB-041 | ai_reports | `INDEX (warehouse_id, created_at)` |

## 4. How available stock is calculated
```sql
SELECT product_id,
       SUM(quantity_on_hand) AS on_hand,
       SUM(quantity_reserved) AS reserved,
       COALESCE(SUM(quantity_on_hand - quantity_reserved)
         FILTER (WHERE expiry_date > :business_date), 0) AS available,
       COALESCE(SUM(quantity_on_hand)
         FILTER (WHERE expiry_date <= :business_date), 0) AS expired
FROM batches WHERE warehouse_id = :warehouse_id GROUP BY product_id;
```
`available` is never stored.

## 5. Cached counters and the ledger
`quantity_on_hand` and `quantity_reserved` are deliberate denormalizations used for locking and fast reads. Only the inventory service writes them, always in the same transaction as the movement that explains the change. Invariants per batch: `on_hand = SUM(delta_on_hand)` and `reserved = SUM(delta_reserved)`. The reconciliation report checks both and reports a mismatch; it does not silently repair it.

| Movement | delta_on_hand | delta_reserved |
|---|---|---|
| RECEIPT | +q | 0 |
| RESERVE | 0 | +q |
| RELEASE | 0 | −q |
| DISPATCH | −q | −q |
| RETURN_RECEIPT (held for inspection) | 0 | 0 |
| RESTOCK | +q | 0 |
| DISPOSAL of stock on hand / of a returned line | −q / 0 | 0 |
| ADJUSTMENT | ±q | 0 |

Reservation is a promise (goods still on the shelf); dispatch is the physical issue. Returned goods are visible in `return_items` but not in on-hand until restocked.

## 6. Transactions and row locks
Allocation runs in one `READ COMMITTED` transaction:

```sql
BEGIN;
SELECT * FROM orders WHERE id = :order_id FOR UPDATE;      -- must be APPROVED
SELECT * FROM batches
 WHERE warehouse_id = :wh AND product_id = ANY(:products)
   AND expiry_date > :business_date
   AND quantity_on_hand > quantity_reserved
 ORDER BY product_id, expiry_date, received_at, id
 FOR UPDATE;
-- plan FEFO in the service; if any line is short: ROLLBACK
UPDATE batches SET quantity_reserved = quantity_reserved + :q WHERE id = :batch_id;
INSERT INTO allocations (...);  INSERT INTO inventory_movements (...);
UPDATE orders SET status = 'ALLOCATED' WHERE id = :order_id;
COMMIT;
```
A competing transaction waits on the locked rows; PostgreSQL then re-evaluates the updated row before returning it, so it sees the reduced availability. The consistent lock order (order row, then batches in the order above) reduces deadlocks; a deadlock (`40P01`) is retried once. `SKIP LOCKED` is not used because it could report a false shortage. The `CHECK` on reserved quantity is the final guard. Cancellation, dispatch and adjustment use the same lock order. No external call is made while locks are held.

## 7. Traceability, proof and AI snapshots
Batch → allocations → delivery_items → delivery → order links any recipient back to a supplier lot. Proof is stored as events including refused attempts; the handoff code itself is not stored (it is derived by HMAC from a server secret and the delivery ID). `ai_reports.facts` preserves exactly what the model was given, so a summary stays checkable after stock changes.
