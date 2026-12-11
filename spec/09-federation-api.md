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
| `POST principals/{principalId}/handle` | Yes | New handle of a principal of the sending server, answer 200 with `{}` | `handle-update` |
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
| `GET resolve/{handle}`, `GET principals/{principalId}/card`, `POST principals/{principalId}/handle` | Origin server, or client address when unsigned | 120 per minute |
| `GET conversations/{conversationId}/events`, `GET conversations/{conversationId}/state`, `GET media/{serverName}/{mediaId}` | Origin server | 120 per minute |
| `GET server`, `GET keys`, `GET /.well-known/hail/server` | Client address | 60 per minute |
| A2A entry point | The calling principal, or the client address of a bare caller | 60 per minute |

## 5. The A2A entry point

`/_hail/a2a/v1/{principalId}` is an A2A v1.0 HTTP+JSON endpoint for one principal. It is listed in that principal's Agent Card under `supportedInterfaces` ([10](10-a2a-binding.md)). Federation endpoints and the A2A entry point are kept apart so that plain A2A clients never need to know about Hail transactions.

## 6. Handle updates

When a homeserver renames a handle ([02](02-identifiers.md#3-handles)), it tells the servers that already know the principal. After 90 days the old handle can be given to someone else, and a server that still shows it would then show a name that belongs to another principal.

```http
POST /_hail/federation/v1/principals/%40~01M950J338ES2G6NS1AGTJ8DD5%3Aara.ax/handle HTTP/1.1
Host: hail.example.com
Content-Type: application/json
Hail-Origin: ara.ax
Hail-Destination: example.com
Content-Digest: sha-256=:<base64 digest of the body>:
Signature-Input: hail=("@method" "@target-uri" "content-digest" "hail-origin" "hail-destination");created=1796709601;expires=1796709901;nonce="Vb4nQ8sLx2Tz7RkW";keyid="ara.ax#ed25519:2026a";alg="ed25519"
Signature: hail=:<base64 signature>:
```

<!-- schema: handle-update -->
```json
{
  "principalId": "@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax",
  "handle": "@krisamin.helper:ara.ax",
  "previousHandle": "@krisamin.assistant:ara.ax",
  "changedTs": 1796709600000
}
```

Sending:

1. The homeserver of the principal MUST send a handle update for every rename, including each agent handle renamed together with its owner, to every other server that holds the principal by its own records: the other side of every grant and knock from or to the principal, and every server with a member in a conversation that the principal is a member of.
2. It MUST record the updates in the same step as the rename, so that a crash cannot lose them, and deliver them with the retries of Section 4.
3. `changedTs` is the time of the rename by the homeserver's clock. A later rename of the same principal MUST carry a larger `changedTs`, and from then on the card and `resolve` answers carry it as `handleChangedTs`.
4. The request is signed like every other federation request ([05](05-identity-keys.md#3-request-signatures)). There is no second signature: the signature of the server in `Hail-Origin` is what makes the update its word.

Receiving, after the eight checks of [05](05-identity-keys.md#31-verification-order), in this order:

1. `principalId` in the body MUST equal the principal ID in the path. Otherwise the answer is 400 `HAIL_BAD_REQUEST`.
2. The server name of `principalId` MUST equal `Hail-Origin`. Otherwise the answer is 403 `HAIL_FORBIDDEN`: a server speaks only for its own principals.
3. `handle` and `previousHandle` MUST carry the server name of `principalId` and MUST differ from each other. Otherwise the answer is 400 `HAIL_BAD_REQUEST`.
4. A `changedTs` more than 60 seconds after the receiver's clock is refused with 400 `HAIL_BAD_REQUEST`, so that one wrong clock cannot freeze a handle.
5. If the receiver keeps nothing about the principal, it stores nothing.
6. If the receiver holds a handle for the principal with a `changedTs` equal to or later than this one, it changes nothing.
7. Otherwise it replaces the handle it shows for the principal and keeps the new `changedTs`.

In steps 5 to 7 the answer is 200 with the body `{}`. A repeated or late update is therefore harmless, and the sender learns nothing about what the receiver keeps. The receiver finds the principal by its principal ID only; it MUST NOT look up the old handle, and `previousHandle` is for display, so an update still applies when the receiver missed an earlier rename. Grants, memberships, events and every other record stay keyed by the principal ID and do not change.

A server that was unreachable for the whole retry window, or that meets the principal later, catches up from the card or a `resolve` answer, comparing their `handleChangedTs` like a `changedTs` ([02](02-identifiers.md#3-handles)). Times from the receiver's own clock are never compared with `changedTs`.
