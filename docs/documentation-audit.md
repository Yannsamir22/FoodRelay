# Documentation Audit Report

Produced by running automated checks over the generated files (script run at generation time) plus manual review notes. Date: 2026-12-22. **This audits documents, not software: nothing is implemented or tested.**

## 1. Automated checks
| Result | Check | Detail |
|---|---|---|
| PASS | Mermaid checker detects a deliberately broken diagram (negative control) |  |
| PASS | All Mermaid diagrams parse | mermaid blocks 12 failed 0 |
| PASS | All planned files exist and are non-trivial | [] |
| PASS | openapi.yaml is valid OpenAPI 3.1 |  |
| PASS | OpenAPI has exactly the catalogue endpoints | 40 operations |
| PASS | Every endpoint ID appears in the API specification |  |
| PASS | x-api-id in YAML matches catalogue |  |
| PASS | Every endpoint is covered by at least one FR | [] |
| PASS | Every FR has UC, BR, endpoint and test |  |
| PASS | All test references exist |  |
| PASS | Every test case traces to a requirement | [] |
| PASS | All BR references exist |  |
| PASS | All UC references exist |  |
| PASS | Every use case supports an FR |  |
| PASS | All foreign keys point to defined tables |  |
| PASS | ERD lists all 18 tables |  |
| PASS | Database design documents every table |  |
| PASS | Order and delivery states appear in the workflow diagrams |  |
| PASS | Role names used consistently |  |
| PASS | No leftover OpenAI references outside the change notes | ['README.md', 'documentation-audit.md', 'analysis-and-assumptions.md', 'gemini-integration-specification.md', 'risk-register.md'] |
| PASS | No document claims implementation (no "has been implemented"/"tests passed") |  |
| PASS | All relative links resolve | [] |

Summary: 22 of 22 checks passed.

## 2. Counts
40 endpoints, 23 functional and 13 non-functional requirements, 27 business rules, 17 use cases, 39 test cases, 18 tables, 41 listed constraints and indexes.

## 3. Review against the brief
| Item | Finding |
|---|---|
| 12 documents exist | Yes (mapped in README) |
| Required sections populated | Yes, by manual reading against section lists in the brief |
| Actors and roles consistent | Five roles used identically in SRS, use cases, matrix, endpoints |
| Entities and relationships | ERD and table specifications are generated from the same definitions; 14 proposed tables covered, 4 additions justified |
| Endpoints vs workflows | Each workflow step maps to a catalogued endpoint; automated coverage check above |
| External provider contracts | Request and response shapes marked Verified / Recommended / To verify; see §4 |
| Sequence diagrams vs architecture | Same participants, same endpoint paths |
| Business rules vs database | Constraints exist for BR-005, 007, 012, 017, 019, 020, 027 (CHECK, partial unique, ledger invariant) |
| Acceptance tests vs requirements | TC-001 to TC-010 cover the ten mandatory scenarios; matrix maps all |
| Two members with defined work | Yes, including shared duties and mutual review |
| Level appropriate for BTECH CSE 3 | Judged appropriate; depth is deliberately beyond a minimum |

## 4. Unresolved decisions and limits (not hidden)
1. **Provider change** from OpenAI to Gemini needs lecturer confirmation (assumption A2).
2. **Gemini model name, pricing, free-tier data-use terms, error status mapping and whether thinking tokens count against `maxOutputTokens`** are marked To verify; they were not confirmed in an official page during this work.
3. **Google Routes**: exact error statuses for invalid keys, TRAFFIC_UNAWARE billing tier and zero-distance serialization are To verify.
4. Timeline has no calendar dates (deadline unknown).
5. Member names are not filled in.
6. No document was checked by a second human reviewer; the team should review the audit findings and the generated tables.
7. Latency targets (NFR-002/003) are proposals to be measured, not measured values.
8. Mermaid syntax was machine-parsed; visual rendering was not inspected.

## 5. Readiness verdict
The package is **internally consistent according to the automated checks above and suitable as a design baseline**. It should **not yet be called fully implementation-ready**: items 1–3 above are open decisions that should be closed in week 1 of the roadmap.
