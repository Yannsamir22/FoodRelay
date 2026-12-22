# Risk Register (Document 11, part 3)

| ID | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| RISK-001 | Concurrent allocation bug leaves stock over-reserved | Low | High | Row locks, CHECK constraint, repeated PostgreSQL concurrency tests from week 5 | Member 1 |
| RISK-002 | Provider free quota or billing unavailable | Medium | Medium | Mock mode by default; fallbacks are acceptance-tested; budget alerts | Member 2 |
| RISK-003 | Gemini model name or behaviour changes | Medium | Medium | Model in configuration; strict validation; fallback; pin SDK-free HTTP calls | Member 2 |
| RISK-004 | Gemini returns plausible but wrongly attributed numbers | Medium | Medium | Placeholder substitution; labelled facts; show fact table; documented residual risk | Member 2 |
| RISK-005 | API key leaked in repository or logs | Low | High | `.env` ignored, secret scan in CI, log redaction test (TC-035), key restrictions | Both |
| RISK-006 | Scope creep (front end, optimisation) | High | Medium | Scope document; change needs both members and lecturer agreement | Both |
| RISK-007 | Unequal workload or one member blocked | Medium | High | Weekly review, pair on concurrency and integration, shared reviews | Both |
| RISK-008 | Schema changes break the other member’s code | Medium | Medium | Contract-first PRs, Alembic migrations reviewed by both | Member 1 |
| RISK-009 | Provider substitution (OpenAI → Gemini) not accepted by the course | Low | High | Raise with lecturer in week 1 (assumption A2) | Both |
| RISK-010 | Time shortage near deadline | High | High | Must/Should priorities; cut Should items first; freeze in week 11 | Both |
| RISK-011 | Test data accidentally includes real personal data | Low | High | Synthetic seed script only; review of fixtures | Both |
| RISK-012 | Docker or PostgreSQL environment differs between machines | Medium | Low | Pinned versions in Compose; CI uses the same image | Member 2 |
