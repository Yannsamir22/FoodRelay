# API Examples

All values are **fictional mock data**, not captured responses. UUIDs are reused for brevity. Schema names match `openapi.yaml`.

## API-001 — POST `/auth/login`
Request
```json
{
  "email": "manager@example.test",
  "password": "Demo-Passw0rd!"
}
```

Response 200
```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "expires_in": 1800
}
```

## API-002 — GET `/auth/me`
Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "email": "manager@example.test",
  "full_name": "Demo Manager",
  "role": "WAREHOUSE_MANAGER",
  "is_active": true,
  "warehouse_ids": [
    "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f"
  ]
}
```

## API-003 — GET `/users`
Response 200
```json
{
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "email": "manager@example.test",
      "full_name": "Demo Manager",
      "role": "WAREHOUSE_MANAGER",
      "is_active": true,
      "warehouse_ids": [
        "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f"
      ]
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## API-004 — POST `/users`
Request
```json
{
  "email": "driver1@example.test",
  "password": "Demo-Passw0rd!",
  "full_name": "Demo Driver",
  "role": "DRIVER",
  "warehouse_ids": [
    "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f"
  ]
}
```

Response 201
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "email": "manager@example.test",
  "full_name": "Demo Manager",
  "role": "WAREHOUSE_MANAGER",
  "is_active": true,
  "warehouse_ids": [
    "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f"
  ]
}
```

## API-005 — PATCH `/users/{id}`
Request
```json
{
  "role": "DRIVER",
  "is_active": false,
  "warehouse_ids": [
    "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f"
  ]
}
```

Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "email": "manager@example.test",
  "full_name": "Demo Manager",
  "role": "WAREHOUSE_MANAGER",
  "is_active": true,
  "warehouse_ids": [
    "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f"
  ]
}
```

## API-006 — GET `/suppliers`
Response 200
```json
{
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "name": "Demo Foods Cooperative",
      "contact_email": "sales@example.test",
      "phone": "+000 000 000",
      "is_active": true
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## API-007 — POST `/suppliers`
Request
```json
{
  "name": "Demo Foods Cooperative",
  "contact_email": "sales@example.test",
  "phone": "+000 000 000"
}
```

Response 201
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "name": "Demo Foods Cooperative",
  "contact_email": "sales@example.test",
  "phone": "+000 000 000",
  "is_active": true
}
```

## API-008 — PATCH `/suppliers/{id}`
Request
```json
{
  "name": "Demo Foods Cooperative",
  "contact_email": "info@example.test",
  "phone": "+000 000 001",
  "is_active": false
}
```

Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "name": "Demo Foods Cooperative",
  "contact_email": "sales@example.test",
  "phone": "+000 000 000",
  "is_active": true
}
```

## API-009 — GET `/products`
Response 200
```json
{
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "sku": "RICE-25KG",
      "name": "Rice, 25 kg bag",
      "category": "Grains",
      "unit": "bag",
      "reorder_level": 20,
      "is_active": true
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## API-010 — POST `/products`
Request
```json
{
  "sku": "RICE-25KG",
  "name": "Rice, 25 kg bag",
  "category": "Grains",
  "unit": "bag",
  "reorder_level": 20
}
```

Response 201
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "sku": "RICE-25KG",
  "name": "Rice, 25 kg bag",
  "category": "Grains",
  "unit": "bag",
  "reorder_level": 20,
  "is_active": true
}
```

## API-011 — PATCH `/products/{id}`
Request
```json
{
  "name": "Rice, 25 kg bag",
  "category": "Grains",
  "unit": "bag",
  "reorder_level": 25,
  "is_active": true
}
```

Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "sku": "RICE-25KG",
  "name": "Rice, 25 kg bag",
  "category": "Grains",
  "unit": "bag",
  "reorder_level": 20,
  "is_active": true
}
```

## API-012 — GET `/warehouses`
Response 200
```json
{
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "name": "Demo Central Warehouse",
      "latitude": 4.0511,
      "longitude": 9.7679,
      "is_active": true
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## API-013 — POST `/warehouses`
Request
```json
{
  "name": "Demo Central Warehouse",
  "latitude": 4.0511,
  "longitude": 9.7679
}
```

Response 201
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "name": "Demo Central Warehouse",
  "latitude": 4.0511,
  "longitude": 9.7679,
  "is_active": true
}
```

## API-014 — POST `/stock/batches`
Request
```json
{
  "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "supplier_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "batch_code": "LOT-001",
  "expiry_date": "2027-08-31",
  "quantity": 40
}
```

Response 201
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "supplier_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "batch_code": "LOT-001",
  "expiry_date": "2027-08-31",
  "received_at": "2027-01-15T09:00:00Z",
  "quantity_received": 40,
  "quantity_on_hand": 40,
  "quantity_reserved": 0
}
```

## API-015 — GET `/stock/batches`
Response 200
```json
{
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "supplier_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "batch_code": "LOT-001",
      "expiry_date": "2027-08-31",
      "received_at": "2027-01-15T09:00:00Z",
      "quantity_received": 40,
      "quantity_on_hand": 40,
      "quantity_reserved": 0
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## API-016 — GET `/inventory`
Response 200
```json
{
  "items": [
    {
      "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "product_name": "Rice, 25 kg bag",
      "unit": "bag",
      "on_hand": 24,
      "reserved": 5,
      "available": 15,
      "expired": 4,
      "reorder_level": 20
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## API-017 — GET `/inventory/movements`
Response 200
```json
{
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "batch_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "movement_type": "ADJUSTMENT",
      "quantity": 2,
      "delta_on_hand": -2,
      "delta_reserved": 0,
      "reason": "Damaged in storage",
      "actor_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "created_at": "2027-01-15T09:00:00Z"
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## API-018 — POST `/stock/adjustments`
Request
```json
{
  "batch_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "kind": "DISPOSAL",
  "delta": -2,
  "reason": "Damaged in storage"
}
```

Response 201
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "batch_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "movement_type": "ADJUSTMENT",
  "quantity": 2,
  "delta_on_hand": -2,
  "delta_reserved": 0,
  "reason": "Damaged in storage",
  "actor_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "created_at": "2027-01-15T09:00:00Z"
}
```

## API-019 — POST `/orders`
Request
```json
{
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "client_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "destination_label": "Synthetic Community Centre A",
  "destination_latitude": 4.0611,
  "destination_longitude": 9.7779,
  "items": [
    {
      "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12
    }
  ]
}
```

Response 201
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "client_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "status": "PENDING_APPROVAL",
  "destination_label": "Synthetic Community Centre A",
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12
    }
  ],
  "allocations": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "order_item_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "batch_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12,
      "expiry_date": "2027-08-31",
      "status": "RESERVED"
    }
  ],
  "created_at": "2027-01-15T09:00:00Z"
}
```

## API-020 — GET `/orders`
Response 200
```json
{
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "client_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "status": "PENDING_APPROVAL",
      "destination_label": "Synthetic Community Centre A",
      "items": [
        {
          "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
          "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
          "quantity": 12
        }
      ],
      "allocations": [
        {
          "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
          "order_item_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
          "batch_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
          "quantity": 12,
          "expiry_date": "2027-08-31",
          "status": "RESERVED"
        }
      ],
      "created_at": "2027-01-15T09:00:00Z"
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## API-021 — GET `/orders/{id}`
Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "client_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "status": "PENDING_APPROVAL",
  "destination_label": "Synthetic Community Centre A",
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12
    }
  ],
  "allocations": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "order_item_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "batch_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12,
      "expiry_date": "2027-08-31",
      "status": "RESERVED"
    }
  ],
  "created_at": "2027-01-15T09:00:00Z"
}
```

## API-022 — POST `/orders/{id}/approve`
Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "client_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "status": "PENDING_APPROVAL",
  "destination_label": "Synthetic Community Centre A",
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12
    }
  ],
  "allocations": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "order_item_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "batch_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12,
      "expiry_date": "2027-08-31",
      "status": "RESERVED"
    }
  ],
  "created_at": "2027-01-15T09:00:00Z"
}
```

## API-023 — POST `/orders/{id}/reject`
Request
```json
{
  "reason": "No longer required"
}
```

Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "client_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "status": "PENDING_APPROVAL",
  "destination_label": "Synthetic Community Centre A",
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12
    }
  ],
  "allocations": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "order_item_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "batch_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12,
      "expiry_date": "2027-08-31",
      "status": "RESERVED"
    }
  ],
  "created_at": "2027-01-15T09:00:00Z"
}
```

## API-024 — POST `/orders/{id}/allocate`
Response 200
```json
{
  "order_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "status": "ALLOCATED",
  "allocations": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "order_item_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "batch_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12,
      "expiry_date": "2027-08-31",
      "status": "RESERVED"
    }
  ]
}
```

## API-025 — POST `/orders/{id}/cancel`
Request
```json
{
  "reason": "No longer required"
}
```

Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "client_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "status": "PENDING_APPROVAL",
  "destination_label": "Synthetic Community Centre A",
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12
    }
  ],
  "allocations": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "order_item_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "batch_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 12,
      "expiry_date": "2027-08-31",
      "status": "RESERVED"
    }
  ],
  "created_at": "2027-01-15T09:00:00Z"
}
```

## API-026 — GET `/vehicles`
Response 200
```json
{
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "registration_number": "DEMO-001",
      "description": "Small van",
      "is_active": true
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## API-027 — POST `/vehicles`
Request
```json
{
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "registration_number": "DEMO-001",
  "description": "Small van"
}
```

Response 201
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "registration_number": "DEMO-001",
  "description": "Small van",
  "is_active": true
}
```

## API-028 — POST `/deliveries/routes/estimate`
Request
```json
{
  "order_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f"
}
```

Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "order_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "status": "ESTIMATED",
  "distance_meters": 5400,
  "duration_seconds": 960,
  "failure_reason": null,
  "created_at": "2027-01-15T09:00:00Z"
}
```

## API-029 — POST `/deliveries`
Request
```json
{
  "order_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "driver_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "vehicle_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "scheduled_at": "2027-01-15T09:00:00Z",
  "route_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f"
}
```

Response 201
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "order_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "driver_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "vehicle_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "route_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "status": "PLANNED",
  "scheduled_at": "2027-01-15T09:00:00Z",
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "allocation_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity_dispatched": 12,
      "quantity_delivered": 0,
      "quantity_rejected": 0
    }
  ],
  "events": [
    {
      "from_status": "PLANNED",
      "to_status": "DISPATCHED",
      "actor_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "note": "Loaded",
      "created_at": "2027-01-15T09:00:00Z"
    }
  ]
}
```

## API-030 — GET `/deliveries`
Response 200
```json
{
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "order_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "driver_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "vehicle_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "route_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "status": "PLANNED",
      "scheduled_at": "2027-01-15T09:00:00Z",
      "items": [
        {
          "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
          "allocation_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
          "quantity_dispatched": 12,
          "quantity_delivered": 0,
          "quantity_rejected": 0
        }
      ],
      "events": [
        {
          "from_status": "PLANNED",
          "to_status": "DISPATCHED",
          "actor_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
          "note": "Loaded",
          "created_at": "2027-01-15T09:00:00Z"
        }
      ]
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## API-031 — GET `/deliveries/{id}`
Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "order_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "driver_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "vehicle_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "route_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "status": "PLANNED",
  "scheduled_at": "2027-01-15T09:00:00Z",
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "allocation_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity_dispatched": 12,
      "quantity_delivered": 0,
      "quantity_rejected": 0
    }
  ],
  "events": [
    {
      "from_status": "PLANNED",
      "to_status": "DISPATCHED",
      "actor_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "note": "Loaded",
      "created_at": "2027-01-15T09:00:00Z"
    }
  ]
}
```

## API-032 — PATCH `/deliveries/{id}/status`
Request
```json
{
  "status": "DISPATCHED",
  "reason": "Recipient absent"
}
```

Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "order_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "driver_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "vehicle_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "route_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "status": "PLANNED",
  "scheduled_at": "2027-01-15T09:00:00Z",
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "allocation_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity_dispatched": 12,
      "quantity_delivered": 0,
      "quantity_rejected": 0
    }
  ],
  "events": [
    {
      "from_status": "PLANNED",
      "to_status": "DISPATCHED",
      "actor_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "note": "Loaded",
      "created_at": "2027-01-15T09:00:00Z"
    }
  ]
}
```

## API-033 — GET `/deliveries/{id}/handoff-code`
Response 200
```json
{
  "delivery_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "code": "000000"
}
```

## API-034 — POST `/deliveries/{id}/proof`
Request
```json
{
  "handoff_code": "000000",
  "recipient_name": "Demo Recipient",
  "lines": [
    {
      "delivery_item_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity_delivered": 10,
      "quantity_rejected": 2
    }
  ],
  "note": "Two bags torn"
}
```

Response 201
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "order_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "driver_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "vehicle_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "route_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "status": "PLANNED",
  "scheduled_at": "2027-01-15T09:00:00Z",
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "allocation_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity_dispatched": 12,
      "quantity_delivered": 0,
      "quantity_rejected": 0
    }
  ],
  "events": [
    {
      "from_status": "PLANNED",
      "to_status": "DISPATCHED",
      "actor_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "note": "Loaded",
      "created_at": "2027-01-15T09:00:00Z"
    }
  ]
}
```

## API-035 — POST `/deliveries/{id}/returns`
Request
```json
{
  "lines": [
    {
      "delivery_item_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 2,
      "reason": "REJECTED"
    }
  ]
}
```

Response 201
```json
{
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "delivery_item_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "quantity": 2,
      "reason": "REJECTED",
      "inspection_status": "PENDING"
    }
  ]
}
```

## API-036 — POST `/returns/{id}/inspection`
Request
```json
{
  "decision": "DISPOSE",
  "note": "Packaging damaged"
}
```

Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "delivery_item_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "quantity": 2,
  "reason": "REJECTED",
  "inspection_status": "PENDING"
}
```

## API-037 — GET `/drivers`
Response 200
```json
{
  "items": [
    {
      "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "full_name": "Demo Driver",
      "is_free": true
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## API-038 — POST `/insights/ai/summary`
Request
```json
{
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "report_type": "SHORTAGE",
  "period_from": "2027-01-01",
  "period_to": "2027-01-15"
}
```

Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "report_type": "SHORTAGE",
  "source": "AI",
  "fallback_reason": null,
  "facts": [
    {
      "id": "F1",
      "label": "Available quantity of Rice, 25 kg bag",
      "value": 15,
      "unit": "bag"
    }
  ],
  "output": {
    "headline": "Rice availability",
    "sections": [
      {
        "heading": "Stock position",
        "text": "Available quantity of Rice, 25 kg bag: 15 bag.",
        "fact_ids": [
          "F1"
        ]
      }
    ],
    "missing_data": [
      "No reorder level for one product"
    ]
  },
  "created_at": "2027-01-15T09:00:00Z"
}
```

## API-039 — GET `/insights/ai/reports/{id}`
Response 200
```json
{
  "id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "report_type": "SHORTAGE",
  "source": "AI",
  "fallback_reason": null,
  "facts": [
    {
      "id": "F1",
      "label": "Available quantity of Rice, 25 kg bag",
      "value": 15,
      "unit": "bag"
    }
  ],
  "output": {
    "headline": "Rice availability",
    "sections": [
      {
        "heading": "Stock position",
        "text": "Available quantity of Rice, 25 kg bag: 15 bag.",
        "fact_ids": [
          "F1"
        ]
      }
    ],
    "missing_data": [
      "No reorder level for one product"
    ]
  },
  "created_at": "2027-01-15T09:00:00Z"
}
```

## API-040 — GET `/reports/reconciliation`
Response 200
```json
{
  "warehouse_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
  "from": "2027-01-01",
  "to": "2027-01-15",
  "products": [
    {
      "product_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "opening": 0,
      "received": 40,
      "dispatched": 10,
      "restocked": 3,
      "adjusted": 0,
      "closing": 33,
      "ledger_matches": true
    }
  ],
  "deliveries": [
    {
      "delivery_id": "3f6c2a10-8d1e-4b7a-9c55-1a2b3c4d5e6f",
      "dispatched": 10,
      "delivered": 7,
      "rejected": 3,
      "returned": 3,
      "lost": 0,
      "outstanding": 0
    }
  ]
}
```
