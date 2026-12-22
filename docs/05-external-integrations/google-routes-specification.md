# Google Routes API Integration Specification (Document 09A)
Status: designed, not implemented. Labels: **Verified** = seen in official Google documentation (December 2026), **Recommended** = our design, **To verify** = check before coding.

## 1. Objective
Give a dispatcher road distance and duration between an order’s warehouse and destination, to support planning. It is an estimate, not a promised arrival time and not live tracking. If no estimate can be obtained, nothing is invented and the dispatcher schedules manually.

## 2. Endpoint and authentication
- `POST https://routes.googleapis.com/directions/v2:computeRoutes` — **Verified**.
- API key in header `X-Goog-Api-Key`; field mask in header `X-Goog-FieldMask` — **Verified**.
- Prerequisites (**Recommended**): a Google Cloud project with billing enabled, Routes API enabled, an API key **restricted to the Routes API** and, where possible, to the server’s IP address, with a quota and budget alert. The key is read from `GOOGLE_MAPS_API_KEY` and is separate from the Gemini key.

## 3. Request
| Element | Value | Status |
|---|---|---|
| origin / destination | `location.latLng.latitude/longitude` | Verified |
| `travelMode` | `DRIVE` | Verified |
| `routingPreference` | `TRAFFIC_UNAWARE` (Recommended: cheapest, no traffic claim). `TRAFFIC_AWARE` and `TRAFFIC_AWARE_OPTIMAL` exist but are not needed | Value list partly verified; billing tier **To verify** |
| `units` | `METRIC` (`distanceMeters` is always metric) | Verified |
| field mask | `routes.distanceMeters,routes.duration` — explicit, never `*` | Verified |
| alternatives, polyline | not requested | Recommended |

## 4. Response and mapping
Verified: the response contains `routes[]` with `distanceMeters` (integer) and `duration` as a string such as `"165s"`.

| Google field | Internal field | Rule |
|---|---|---|
| `routes[0].distanceMeters` | `delivery_routes.distance_meters` | integer ≥ 0 |
| `routes[0].duration` | `delivery_routes.duration_seconds` | regex `^\d+(\.\d+)?s$`, rounded to integer seconds |
| — | `status` | `ESTIMATED` only when both fields parsed |

Because JSON for proto3 may omit zero-valued fields, a missing `distanceMeters` is treated as `BAD_RESPONSE`, not as zero (**To verify** whether Google omits it). Duration is shown as “estimated driving time”. No arrival time is computed; dispatchers set `scheduled_at` themselves.

## 5. Failure handling
| Situation | Detection | `failure_reason` | Retry |
|---|---|---|---|
| No route | HTTP 200 with empty `routes` or `{}` | `NO_ROUTE` | no |
| Timeout | connect 2 s, read 5 s | `TIMEOUT` | once |
| Invalid, restricted or unauthorised key, API not enabled, billing off | HTTP 400/401/403 with an auth-type error (exact statuses **To verify**) | `PROVIDER_AUTH` | no |
| Quota or rate limit | HTTP 429 | `QUOTA` | no |
| Provider fault | HTTP 500, 503 | `PROVIDER_ERROR` | once |
| Unusable body | parse failure | `BAD_RESPONSE` | no |

Retry policy (**Recommended**): at most one retry after 0.5 s, only for timeout, 500 and 503. The total stays under 12 s (NFR-003). `PROVIDER_AUTH` and `QUOTA` are logged at ERROR for the operator but the user only sees the reason code, never provider text or the key.

## 6. Manual scheduling fallback
The endpoint still answers 200 with `status: UNAVAILABLE`, null `distance_meters` and `duration_seconds`, and a reason. `POST /deliveries` accepts a delivery with no `route_id`; the dispatcher chooses `scheduled_at`. The UI-less API simply exposes both paths (TC-004).

## 7. Cost and quota
Each estimate is one billable request. Controls: only dispatchers and administrators may call it, only for ALLOCATED orders, and a stored estimate for the same order younger than 10 minutes is reused (**Recommended**). Pricing and free usage **must be checked** on the current Google Maps Platform pricing page.

## 8. Logging
Structured log fields: request ID, order ID, status, latency, HTTP status. Never the key; coordinates are logged only at DEBUG in development.

## 9. Example (MOCK — fictional coordinates and made-up numbers, not a real response)
Request body:
```json
{
  "origin": {
    "location": {
      "latLng": {
        "latitude": 4.0511,
        "longitude": 9.7679
      }
    }
  },
  "destination": {
    "location": {
      "latLng": {
        "latitude": 4.0611,
        "longitude": 9.7779
      }
    }
  },
  "travelMode": "DRIVE",
  "routingPreference": "TRAFFIC_UNAWARE",
  "units": "METRIC"
}
```
Headers: `Content-Type: application/json`, `X-Goog-Api-Key: <redacted>`, `X-Goog-FieldMask: routes.distanceMeters,routes.duration`.

Mock response and internal result:
```json
{
  "routes": [
    {
      "distanceMeters": 5400,
      "duration": "960s"
    }
  ]
}
```
```json
{
  "status": "ESTIMATED",
  "distance_meters": 5400,
  "duration_seconds": 960,
  "failure_reason": null
}
```
Mock failure result: `{"status":"UNAVAILABLE","distance_meters":null,"duration_seconds":null,"failure_reason":"TIMEOUT"}`.
