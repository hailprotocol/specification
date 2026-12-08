# 09. Federation API

All endpoints are HTTPS on the host found by discovery ([04](04-discovery.md)), under `/_hail/federation/v1`. Bodies are JSON (`application/json`, UTF-8). Every request except the three public ones MUST be signed ([05](05-identity-keys.md#3-request-signatures)). Every error has the body in [14](14-errors.md).

## 1. Endpoints

| Method and path | Signed | Body and answer | Schema |
|---|---|---|---|
| `GET /.well-known/hail/server` | No | Delegation of the server name | `well-known` |
| `GET server` | No | Name, software, spec and conversation versions | `server` |
| `GET keys` | No (the document is self signed) | Server keys | `keys` |
| `GET resolve/{handle}` | Yes | Principal ID, kind, card URL; 404 if missing or hidden | `resolve` |
| `GET principals/{principalId}/card` | Optional | A2A Agent Card with the Hail extension | `agent-card` |
| `POST knock` | Yes | Knock request, answer 202 with knock status | `knock`, `knock-status` |
| `GET knock/{knockId}` | Yes | Knock status; only the server that sent the knock may read it | `knock-status` |
| `PUT send/{txnId}` | Yes | Transaction of events and ephemeral signals, answer one result per event | `transaction`, `transaction-result` |
| `GET conversations/{conversationId}/events?from=&limit=` | Yes | Events by depth, from `from` inclusive, `limit` at most 500 (default 100) | `conversation-events` |
| `GET conversations/{conversationId}/state` | Yes | Current depth and the latest create, config, tombstone and member events | `conversation-state` |
| `GET media/{serverName}/{mediaId}` | Yes | File bytes, with `Content-Type` and `Content-Length` | none |

Identifiers in paths are percent encoded (RFC 3986), so `@` becomes `%40` and `:` becomes `%3A`. Servers MUST decode exactly once.

## 2. Send

`PUT /_hail/federation/v1/send/{txnId}`:

- `txnId` is 1 to 64 characters of `[A-Za-z0-9._~-]`, unique per origin and destination. A ULID is RECOMMENDED.
- At most 50 events and 50 ephemeral signals per transaction, and at most 1 MiB (1,048,576 bytes) of body. Larger requests get 413 `HAIL_TOO_LARGE`.
- The answer is 200 with one result per event, in request order, even if some events failed. A repeated `txnId` returns the stored answer.
- A participant sends unsequenced events (schema `proposed-event`) to the host. The host sends sequenced events (schema `event`) to participants. A receiver tells them apart by the conversation ID: for a conversation it hosts, every event MUST be a proposed event; for any other conversation, every event MUST be a sequenced event from its host. Anything else is refused with `HAIL_BAD_EVENT`.

<!-- schema: transaction-result -->
```json
{
  "results": [
    { "eventId": "$qaWQsZO5cFR_t1SmYjhH7u4EnqlpfwB5aoHI3OY-JSs" },
    { "error": { "code": "HAIL_GRANT_REQUIRED", "message": "No grant covers skill:schedule.book" } }
  ]
}
```

## 3. Events and state

`GET conversations/{id}/events` answers only if the caller's server has, or had, a member in the conversation, and only with events that the conversation's `historyVisibility` allows it to see (`joined`: from the member's join onward; `shared`: everything). `next` is the depth to ask for next, or `null` at the end.

`GET conversations/{id}/state` is how a new participant learns the current members and configuration before it fetches history.

## 4. Rate limits and retries

Servers SHOULD limit each origin server and answer 429 `HAIL_RATE_LIMITED` with `retryAfterMs` and an HTTP `Retry-After` header. Clients MUST wait at least that long. Transient errors (5xx, timeouts, 429) are retried with exponential backoff for at most 24 hours. Errors in the 4xx range other than 429 MUST NOT be retried unchanged.

The limits below are RECOMMENDED defaults, so that senders can plan their rate. A server MAY choose others; the knock limits in [08](08-access-control.md#3-knock) are fixed.

| Requests | Counted per | Recommended limit |
|---|---|---|
| `PUT send` | Origin server | 600 per minute |
| `GET resolve/{handle}`, `GET principals/{principalId}/card` | Origin server, or client address when unsigned | 120 per minute |
| `GET conversations/{conversationId}/events`, `GET conversations/{conversationId}/state`, `GET media/{serverName}/{mediaId}` | Origin server | 120 per minute |
| `GET server`, `GET keys`, `GET /.well-known/hail/server` | Client address | 60 per minute |
| A2A entry point | The calling principal, or the client address of a bare caller | 60 per minute |

## 5. The A2A entry point

`/_hail/a2a/v1/{principalId}` is an A2A v1.0 HTTP+JSON endpoint for one principal. It is listed in that principal's Agent Card under `supportedInterfaces` ([10](10-a2a-binding.md)). Federation endpoints and the A2A entry point are kept apart so that plain A2A clients never need to know about Hail transactions.
