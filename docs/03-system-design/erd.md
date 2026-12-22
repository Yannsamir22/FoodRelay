# Entity Relationship Diagram

Generated from the same definitions as the table specifications. All columns are shown; constraints and meanings are in [database-design.md](database-design.md). `o|` on the parent side marks an optional reference.

```mermaid
erDiagram
  users ||--o{ warehouse_staff : "user_id"
  warehouses ||--o{ warehouse_staff : "warehouse_id"
  food_products ||--o{ batches : "product_id"
  warehouses ||--o{ batches : "warehouse_id"
  suppliers ||--o{ batches : "supplier_id"
  batches ||--o{ inventory_movements : "batch_id"
  allocations o|--o{ inventory_movements : "allocation_id"
  return_items o|--o{ inventory_movements : "return_item_id"
  users ||--o{ inventory_movements : "actor_id"
  users ||--o{ orders : "client_id"
  warehouses ||--o{ orders : "warehouse_id"
  users o|--o{ orders : "approved_by"
  orders ||--o{ order_items : "order_id"
  food_products ||--o{ order_items : "product_id"
  order_items ||--o{ allocations : "order_item_id"
  batches ||--o{ allocations : "batch_id"
  warehouses ||--o{ vehicles : "warehouse_id"
  orders ||--o{ delivery_routes : "order_id"
  users ||--o{ delivery_routes : "requested_by"
  orders ||--o{ deliveries : "order_id"
  delivery_routes o|--o{ deliveries : "route_id"
  users ||--o{ deliveries : "driver_id"
  vehicles ||--o{ deliveries : "vehicle_id"
  deliveries ||--o{ delivery_items : "delivery_id"
  allocations ||--o{ delivery_items : "allocation_id"
  deliveries ||--o{ delivery_events : "delivery_id"
  users ||--o{ delivery_events : "actor_id"
  deliveries ||--o{ proof_events : "delivery_id"
  users ||--o{ proof_events : "driver_id"
  delivery_items ||--o{ return_items : "delivery_item_id"
  users o|--o{ return_items : "inspected_by"
  warehouses ||--o{ ai_reports : "warehouse_id"
  users ||--o{ ai_reports : "requested_by"
  users {
    uuid id PK
    varchar email
    text password_hash
    varchar full_name
    varchar role
    boolean is_active
    timestamptz created_at
    timestamptz updated_at
  }
  warehouses {
    uuid id PK
    varchar name
    numeric latitude
    numeric longitude
    boolean is_active
    timestamptz created_at
    timestamptz updated_at
  }
  warehouse_staff {
    uuid user_id PK,FK
    uuid warehouse_id PK,FK
    timestamptz created_at
  }
  suppliers {
    uuid id PK
    varchar name
    varchar contact_email
    varchar phone
    boolean is_active
    timestamptz created_at
    timestamptz updated_at
  }
  food_products {
    uuid id PK
    varchar sku
    varchar name
    varchar category
    varchar unit
    integer reorder_level
    boolean is_active
    timestamptz created_at
    timestamptz updated_at
  }
  batches {
    uuid id PK
    uuid product_id FK
    uuid warehouse_id FK
    uuid supplier_id FK
    varchar batch_code
    date expiry_date
    timestamptz received_at
    integer quantity_received
    integer quantity_on_hand
    integer quantity_reserved
    timestamptz updated_at
  }
  inventory_movements {
    uuid id PK
    uuid batch_id FK
    varchar movement_type
    integer quantity
    integer delta_on_hand
    integer delta_reserved
    uuid allocation_id FK
    uuid return_item_id FK
    varchar reason
    uuid actor_id FK
    varchar request_id
    timestamptz created_at
  }
  orders {
    uuid id PK
    uuid client_id FK
    uuid warehouse_id FK
    varchar status
    varchar destination_label
    numeric destination_latitude
    numeric destination_longitude
    uuid approved_by FK
    timestamptz approved_at
    varchar status_reason
    timestamptz created_at
    timestamptz updated_at
  }
  order_items {
    uuid id PK
    uuid order_id FK
    uuid product_id FK
    integer quantity
  }
  allocations {
    uuid id PK
    uuid order_item_id FK
    uuid batch_id FK
    integer quantity
    varchar status
    timestamptz created_at
  }
  vehicles {
    uuid id PK
    uuid warehouse_id FK
    varchar registration_number
    varchar description
    boolean is_active
    timestamptz created_at
  }
  delivery_routes {
    uuid id PK
    uuid order_id FK
    varchar status
    integer distance_meters
    integer duration_seconds
    varchar failure_reason
    uuid requested_by FK
    timestamptz created_at
  }
  deliveries {
    uuid id PK
    uuid order_id FK
    uuid route_id FK
    uuid driver_id FK
    uuid vehicle_id FK
    varchar status
    timestamptz scheduled_at
    timestamptz dispatched_at
    timestamptz completed_at
    varchar failure_reason
    smallint proof_attempts
    timestamptz created_at
    timestamptz updated_at
  }
  delivery_items {
    uuid id PK
    uuid delivery_id FK
    uuid allocation_id FK
    integer quantity_dispatched
    integer quantity_delivered
    integer quantity_rejected
  }
  delivery_events {
    uuid id PK
    uuid delivery_id FK
    varchar from_status
    varchar to_status
    uuid actor_id FK
    varchar note
    timestamptz created_at
  }
  proof_events {
    uuid id PK
    uuid delivery_id FK
    uuid driver_id FK
    varchar outcome
    varchar recipient_name
    varchar note
    timestamptz created_at
  }
  return_items {
    uuid id PK
    uuid delivery_item_id FK
    integer quantity
    varchar reason
    varchar inspection_status
    uuid inspected_by FK
    timestamptz inspected_at
    varchar inspection_note
    timestamptz created_at
  }
  ai_reports {
    uuid id PK
    uuid warehouse_id FK
    uuid requested_by FK
    varchar report_type
    date period_from
    date period_to
    jsonb facts
    jsonb output
    varchar source
    varchar fallback_reason
    varchar model
    integer input_tokens
    integer output_tokens
    timestamptz created_at
  }
```

The central chain is order → order item → allocation → batch, which gives batch-level traceability. Deliveries reference one order and add per-allocation outcomes.

## Relationships and cardinalities
| Parent | Child | Foreign key | Cardinality |
|---|---|---|---|
| users | warehouse_staff | user_id | 1 to 0..* |
| warehouses | warehouse_staff | warehouse_id | 1 to 0..* |
| food_products | batches | product_id | 1 to 0..* |
| warehouses | batches | warehouse_id | 1 to 0..* |
| suppliers | batches | supplier_id | 1 to 0..* |
| batches | inventory_movements | batch_id | 1 to 0..* |
| allocations | inventory_movements | allocation_id | 0..1 to 0..* |
| return_items | inventory_movements | return_item_id | 0..1 to 0..* |
| users | inventory_movements | actor_id | 1 to 0..* |
| users | orders | client_id | 1 to 0..* |
| warehouses | orders | warehouse_id | 1 to 0..* |
| users | orders | approved_by | 0..1 to 0..* |
| orders | order_items | order_id | 1 to 0..* |
| food_products | order_items | product_id | 1 to 0..* |
| order_items | allocations | order_item_id | 1 to 0..* |
| batches | allocations | batch_id | 1 to 0..* |
| warehouses | vehicles | warehouse_id | 1 to 0..* |
| orders | delivery_routes | order_id | 1 to 0..* |
| users | delivery_routes | requested_by | 1 to 0..* |
| orders | deliveries | order_id | 1 to 0..* |
| delivery_routes | deliveries | route_id | 0..1 to 0..* |
| users | deliveries | driver_id | 1 to 0..* |
| vehicles | deliveries | vehicle_id | 1 to 0..* |
| deliveries | delivery_items | delivery_id | 1 to 0..* |
| allocations | delivery_items | allocation_id | 1 to 0..* |
| deliveries | delivery_events | delivery_id | 1 to 0..* |
| users | delivery_events | actor_id | 1 to 0..* |
| deliveries | proof_events | delivery_id | 1 to 0..* |
| users | proof_events | driver_id | 1 to 0..* |
| delivery_items | return_items | delivery_item_id | 1 to 0..* |
| users | return_items | inspected_by | 0..1 to 0..* |
| warehouses | ai_reports | warehouse_id | 1 to 0..* |
| users | ai_reports | requested_by | 1 to 0..* |

Additional business cardinalities: at most one **active** delivery per order, driver and vehicle; at most one accepted proof per delivery.
