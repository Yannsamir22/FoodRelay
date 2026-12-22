# Phase 1–2: Analysis, Decisions and Assumptions Register

Status of everything in this package: **proposed or designed. Nothing is implemented or tested.**

## 1. Ambiguities and contradictions found in the brief
| # | Finding | Resolution |
|---|---|---|
| A1 | “Two students working as an individual academic development team” | Interpreted as **one team of two developers** |
| A2 | The brief names OpenAI as external API 2; the team has chosen **Google Gemini API** instead | Design change recorded here; **confirm with the lecturer** that a Gemini integration satisfies the “second external API” requirement. All requirements on grounding, structured output, limits and fallback are unchanged |
| A3 | “Customer/beneficiary” appears with different wording | One role: `CLIENT` (Client/Beneficiary) |
| A4 | “Approved allocations” does not say what is approved | Orders are approved first (BR-010); allocation then reserves stock |
| A5 | “FEFO where appropriate” | All stock is perishable-managed; FEFO applies to every allocation (BR-011) |
| A6 | “Dispatch planning and returns” has no stock semantics | Reservation ≠ dispatch; returns are held until inspection (database design §5) |
| A7 | “Delivered, rejected and returned” are not defined | BR-027 defines them |
| A8 | Both external services come from Google | Two separate API keys in two separate cloud projects, each restricted to one API |
| A9 | Course title says “API Design and Integration” but no front end is listed | Swagger UI is the only interface |

## 2. Design decisions
- D1 Modular monolith, one PostgreSQL database.
- D2 One warehouse per order; no split shipments; no partial allocation in the MVP (clear shortage error instead).
- D3 Provider failures never fail the business request: route estimates return `UNAVAILABLE`, summaries return `FALLBACK`.
- D4 Gemini text uses `{{F#}}` (value) and `{{P#}}` (product name) placeholders; the backend substitutes verified values.
- D5 Proof of handoff uses a one-time code shown to the client, not signatures or photos.
- D6 No delete endpoints; deactivation and cancellation only.
- D7 No refresh tokens; 30-minute access tokens.

## 3. Assumptions register
| ID | Assumption | Impact if false |
|---|---|---|
| AS-01 | Every product is counted in whole units (bag, box, litre pack) | Switch quantities to `numeric` |
| AS-02 | Business timezone is Africa/Douala; the expiry date is local | Change the business clock |
| AS-03 | Only one API instance runs, so the login-attempt counter may be in memory | Move the counter to PostgreSQL |
| AS-04 | A free or low-cost Gemini tier and a Google Maps Platform billing account with free usage are available; prices and limits **must be checked at project start** | Fallback mode alone still passes acceptance |
| AS-05 | Clients can read a code to a driver face to face | Use a different proof method |
| AS-06 | Coordinates are entered by the client/staff (synthetic in the demo); geocoding is out of scope | Add a geocoding adapter |
| AS-07 | Course deadline is unknown, so the schedule uses relative weeks | Re-baseline the roadmap |
| AS-08 | Model names change often; the model is configuration (`GEMINI_MODEL`) | None |

## 4. Verification status of external facts
Each external statement in the integration documents is labelled **Verified** (found in official Google documentation during this work, reviewed December 2026), **Recommended** (our design choice) or **To verify** (must be checked against current documentation before coding).
