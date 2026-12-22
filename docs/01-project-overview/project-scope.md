# Project Scope

## In scope (MVP)
- Accounts and RBAC for five roles.
- Suppliers, products, warehouses, vehicles.
- Batch reception, expiry-aware stock, append-only movements, adjustments.
- Orders, approval, FEFO all-or-nothing allocation, cancellation with release.
- Route estimation (Google Routes), manual scheduling fallback.
- Delivery planning, state machine, one-time-code proof, failed delivery, returns with inspection.
- Gemini summaries with deterministic fallback.
- Reconciliation report.
- OpenAPI contract, Swagger UI, automated tests, Docker Compose.

## Out of scope
Real-time GPS tracking and live ETAs; multi-stop route optimisation; payments and pricing; demand forecasting models (the word “insights” means summaries of recorded data only); a web or mobile front end; notifications by email or SMS; geocoding; multi-tenant hosting; split shipments and partial allocation; cold-chain sensors; barcode scanning; production hosting and monitoring.

## Stakeholders
| Stakeholder | Interest |
|---|---|
| Lecturer / assessors | Evidence of sound engineering |
| Team members | Clear division and a working product |
| Warehouse, dispatch, driver, beneficiary roles | Simulated users |
| Google, Google Cloud billing owner | Provider terms and cost |
