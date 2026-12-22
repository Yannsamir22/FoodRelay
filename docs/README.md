# Food Distribution, Delivery Routing and Demand Insights API — Documentation Package
Project 16 — Group 4 · IUC SEAS · API Design and Integration Project · BTECH CSE 3 · 2026–2027

**Status: design documentation only. No code, API, database or test exists yet.** The AI provider is **Google Gemini** (the brief named OpenAI; see the change note in the analysis document).

## Recommended reading order
1. [Guide en français](guide-application-fr.md) — what the application is and how it works, with examples
2. [00 Analysis and assumptions](00-analysis/analysis-and-assumptions.md)
3. [01 Proposal](01-project-overview/project-proposal.md) and [scope](01-project-overview/project-scope.md)
4. 02 Requirements: [SRS](02-requirements-analysis/requirements-specification.md), [actors](02-requirements-analysis/actor-analysis.md), [use cases](02-requirements-analysis/use-case-diagram.md), [permissions](02-requirements-analysis/role-permission-matrix.md)
5. 03 Design: [architecture](03-system-design/architecture-design.md), [diagrams](03-system-design/architecture-diagram.md), [database](03-system-design/database-design.md), [ERD](03-system-design/erd.md), [workflows](03-system-design/business-workflows.md)
6. 04 API: [specification](04-api-design/api-specification.md), [examples](04-api-design/api-examples.md), [openapi.yaml](04-api-design/openapi.yaml)
7. 05 Integrations: [Google Routes](05-external-integrations/google-routes-specification.md), [Gemini](05-external-integrations/gemini-integration-specification.md), [orchestration](05-external-integrations/orchestration-design.md)
8. 06 Management: [team](06-project-management/team-responsibilities.md), [roadmap](06-project-management/development-roadmap.md), [risks](06-project-management/risk-register.md)
9. 07 Testing: [test plan](07-testing/test-plan.md), [traceability matrix](07-testing/traceability-matrix.md)
10. [Documentation audit report](documentation-audit.md)

## Document map
| Brief document | File |
|---|---|
| 01 Proposal and charter | 01-project-overview/project-proposal.md |
| 02 SRS | 02-requirements-analysis/requirements-specification.md |
| 03 Actors and use cases | actor-analysis.md, use-case-diagram.md |
| 04 Role and permission matrix | role-permission-matrix.md |
| 05 Architecture | architecture-design.md, architecture-diagram.md |
| 06 Database | database-design.md, erd.md |
| 07 Workflows | business-workflows.md |
| 08 API | api-specification.md, api-examples.md, openapi.yaml |
| 09 Integrations | google-routes-specification.md, gemini-integration-specification.md |
| 10 Orchestration | orchestration-design.md |
| 11 Project management | team-responsibilities.md, development-roadmap.md, risk-register.md |
| 12 Test plan | test-plan.md |

## Identifier scheme
FR (functional), NFR, UC, BR, API, DB, TC, RISK, AS (assumption). Requirement-to-test links: see the traceability matrix. Tables of requirements, endpoints, database constraints and tests are generated from one shared model to avoid contradictions.

## Added beyond the brief
`00-analysis`, `07-testing/traceability-matrix.md`, `documentation-audit.md`, `guide-application-fr.md`, four extra tables (`warehouse_staff`, `delivery_items`, `delivery_events`, `return_items`) and a few endpoints (users, drivers, adjustments, order approval).
