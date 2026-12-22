# Actor Analysis (Document 03, part 1)

| Actor | Description | Responsibilities | Interaction with the system |
|---|---|---|---|
| Administrator (`ADMIN`) | Accountable system owner | Accounts, roles, warehouses, vehicles, configuration | All management endpoints; cannot submit proof |
| Warehouse Manager (`WAREHOUSE_MANAGER`) | Runs assigned warehouse(s) | Suppliers, products, batches, approval, allocation, returns, reconciliation | Stock, order and report endpoints in warehouse scope |
| Dispatcher (`DISPATCHER`) | Plans transport | Route estimates, assignment, dispatch | Delivery endpoints in warehouse scope |
| Driver (`DRIVER`) | Carries one delivery at a time | Milestones, failures, proof | Assigned deliveries only |
| Client/Beneficiary (`CLIENT`) | Receives food | Place and cancel orders; confirm handoff with code | Own orders and deliveries only |
| Google Routes API | External system | Returns distance and duration | Called only by the route adapter |
| Google Gemini API | External system | Words a summary of supplied facts | Called only by the AI adapter |

Suppliers are recorded data, not system users.
