# 14. Errors

Every error answer carries this body, with the HTTP status from the table below:

<!-- schema: error -->
```json
{
  "code": "HAIL_RATE_LIMITED",
  "message": "Too many knocks from ara.ax today",
  "retryAfterMs": 3600000
}
```

| Field | Meaning |
|---|---|
| `code` | Stable machine readable code. Clients act on this, never on `message`. |
| `message` | Human readable text for logs. MUST NOT reveal hidden principals or blocks. |
| `retryAfterMs` | When to retry, for 429 and some 5xx answers. |

Errors for single events inside a transaction use the same object under `results[].error` ([09](09-federation-api.md#2-send)).

## Codes

| Code | HTTP | When |
|---|---|---|
| `HAIL_BAD_REQUEST` | 400 | The body is not valid JSON or does not match the schema |
| `HAIL_BAD_EVENT` | 400 | An event fails validation: schema, signature, hash, `onBehalfOf`, `performer`, state machine, wrong sender |
| `HAIL_UNKNOWN_VERSION` | 400 | Unsupported API, spec or conversation version |
| `HAIL_UNAUTHORIZED` | 401 | Missing or invalid request signature |
| `HAIL_FORBIDDEN` | 403 | Server ACL, not a member, not allowed to send this event type |
| `HAIL_KNOCK_REQUIRED` | 403 | The target accepts contact only after a knock |
| `HAIL_GRANT_REQUIRED` | 403 | No live grant covers the skill or resource |
| `HAIL_CHAIN_TOO_DEEP` | 403 | More than 4 hops, or a principal appears twice in the chain |
| `HAIL_NOT_FOUND` | 404 | Missing, or hidden from this caller (the two are not told apart) |
| `HAIL_HANDLE_MOVED` | 410 | The handle was renamed within 90 days; the body adds `handle` with the new one |
| `HAIL_TOO_LARGE` | 413 | Transaction over 50 events, 50 signals or 1 MiB |
| `HAIL_BUDGET_EXCEEDED` | 429 | The task or grant budget is used up |
| `HAIL_RATE_LIMITED` | 429 | Too many requests or knocks; see `retryAfterMs` |

Other codes:

- A HIP under discussion uses `HAIL_HIP<N>_<NAME>`.
- Extensions use their reverse domain in upper case with underscores, for example `AX_ARA_QUOTA`. Codes starting with `HAIL_` are reserved.
- A client that receives an unknown code MUST treat it according to its HTTP status.

## Silent outcomes

Some outcomes are deliberately not errors. A blocked sender gets normal success answers and its events are dropped ([08](08-access-control.md#7-blocking)). A hidden principal looks exactly like a missing one.
