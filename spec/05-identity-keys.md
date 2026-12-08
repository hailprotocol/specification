# 05. Identity and keys

In Hail 1.0 the homeserver is the unit of trust. Each homeserver has Ed25519 signing keys. It signs every federation request it sends, every event it creates or sequences, its key document and the Agent Cards of its principals. Principals have no keys of their own in 1.0; per principal keys are a HIP candidate.

## 1. Canonical JSON

Anything signed or hashed is first serialized with the JSON Canonicalization Scheme, RFC 8785 (JCS): members sorted by UTF-16 code units, no whitespace, ECMAScript number and string serialization. Implementations MUST pass `vectors/jcs.json`.

Because JCS serializes numbers as IEEE 754 doubles, integers in signed objects MUST stay within plus or minus 2^53. Amounts of money are strings for this reason.

## 2. Server keys

| Item | Rule |
|---|---|
| Algorithm | Ed25519 (RFC 8032). Public keys are the raw 32 bytes, base64url without padding. |
| Key ID | `ed25519:` followed by 1 to 32 characters of `[A-Za-z0-9_]`, for example `ed25519:2026a`. |
| Full key reference | `<server name>#<key ID>`, for example `ara.ax#ed25519:2026a`. Used as RFC 9421 `keyid` and JWS `kid`. |
| `validUntilTs` | At most 7 days after the document was produced. Fetchers MUST refetch after it. |
| Rotation | A new key MUST be published in `verifyKeys` at least 7 days before the old key stops signing. The old key then moves to `oldVerifyKeys` with `expiredTs`. |
| Old keys | Objects signed before `expiredTs` stay valid. Objects signed after it MUST be rejected. |
| Revocation | A compromised key moves to `oldVerifyKeys` with `revokedTs`. Everything signed with it, at any time, MUST be treated as unverified, and servers SHOULD refetch affected conversation history from the host. |

The key document is served at `GET /_hail/federation/v1/keys` and is signed by every key in `verifyKeys`. The signature covers JCS of the document without `signatures`.

<!-- schema: keys; vector: server-keys.json/document -->
```json
{
  "serverName": "ara.ax",
  "verifyKeys": {
    "ed25519:2026a": {
      "key": "trxBGOXoi5Wt7tlTpT9Um27t1BnqvbxLFxKBHfxOwVo"
    }
  },
  "oldVerifyKeys": {
    "ed25519:2025a": {
      "key": "YJDeqjVkpkg0T8_8xDOpxJhbYuZ7e2LWV_SiqWw0mV4",
      "expiredTs": 1796450400000
    }
  },
  "validUntilTs": 1797314400000,
  "signatures": {
    "ed25519:2026a": "BmDfr9YnKpJCo9Z5_aIuDEYTy-CYsparmW3nKAuUU_pLmrDSEP6WOftbMiQ8GlNiVYjAVDBlh-69HpulHB3oAg"
  }
}
```

This document is copied from `vectors/server-keys.json`, so the signature is real.

A server learns another server's keys by fetching them directly over HTTPS. It SHOULD cache them until `validUntilTs` and MUST NOT accept a key document whose `serverName` differs from the host it asked.

## 3. Request signatures

Every federation request except `GET server`, `GET keys` and `GET /.well-known/hail/server` MUST be signed with HTTP Message Signatures (RFC 9421), using the signature label `hail`.

| Element | Value |
|---|---|
| Covered components, in this order | `"@method" "@target-uri" "content-digest" "hail-origin" "hail-destination"` |
| `Content-Digest` | RFC 9530, `sha-256`, over the body. A request without a body uses the digest of the empty body. |
| `Hail-Origin` | Server name of the sender. |
| `Hail-Destination` | Server name of the receiver (not the delegated host). |
| `created` | Unix seconds. |
| `expires` | Unix seconds, at most 300 seconds after `created`. |
| `nonce` | At least 16 characters of `[A-Za-z0-9_-]`, unique per request. |
| `keyid` | `<origin server>#<key ID>` |
| `alg` | `ed25519` |

The signature base is built as RFC 9421 Section 2.5 describes. For a send request it looks like this (the body digest and the full signature are in `vectors/request-signatures.json`):

```text
"@method": PUT
"@target-uri": https://hail.example.com/_hail/federation/v1/send/01M99GCBBK2GYKAJXT4ZEM1H3Z
"content-digest": sha-256=:fRAJEt1sDIUS50EwwoZLhPJY6IaZPYxDYv/fKuPVLK4=:
"hail-origin": ara.ax
"hail-destination": example.com
"@signature-params": ("@method" "@target-uri" "content-digest" "hail-origin" "hail-destination");created=1796709605;expires=1796709905;nonce="Mq9Z3vR0tX5yB8wK";keyid="ara.ax#ed25519:2026a";alg="ed25519"
```

### 3.1 Verification order

A receiver MUST check, in this order, and answer 401 `HAIL_UNAUTHORIZED` at the first failure:

1. `Signature-Input` has a `hail` entry with exactly the covered components above.
2. `alg` is `ed25519` and `keyid` names the server in `Hail-Origin`.
3. `Hail-Destination` is this server's name.
4. Now is not before `created` minus 60 seconds and not after `expires`; `expires` minus `created` is at most 300.
5. The nonce has not been seen from this origin within the last 10 minutes. This step only looks; it does not record the nonce.
6. `Content-Digest` matches the received body.
7. The key is current, or old with `expiredTs` after `created`, and not revoked.
8. The signature verifies over the reconstructed signature base.

Only after all eight checks does the request reach access control ([08](08-access-control.md)).

The receiver MUST record the nonce only after step 8 has passed. Recording it earlier would let a forged request that copies a real nonce make the real request fail.

Every process that answers for one server name MUST share the nonce record, so that a request replayed to another process of the same server fails step 5. The same holds for the stored results of transactions ([06](06-conversations.md#4-sending-and-ordering)): a repeated `txnId` gets the stored answer whichever process receives it.

### 3.2 Target URI

`@target-uri` is the absolute URI the sender requested: `https://`, the authority, then the path and query exactly as sent.

1. The authority is the federation host found by discovery ([04](04-discovery.md)), in lower case, with the port only when it is not 443. When the server name is delegated, it is the delegated host (`hail.example.com`), not the server name.
2. The sender puts the same authority in the `Host` header.
3. The receiver rebuilds the URI from the `Host` header and the request target as it arrived, before any percent decoding, removal of a routing prefix or other rewriting. The query string is part of it, so `GET conversations/{id}/events?from=4` is signed with its query.
4. A receiver behind a TLS proxy uses the scheme `https` and the `Host` the sender used. If the proxy changes the `Host` header or the path, the receiver MUST be configured with its public authority and path prefix and use those instead.

## 4. Event signatures

Each event carries two signatures, explained in [06](06-conversations.md#5-hashes-signatures-and-the-event-id):

- `signatures.origin`: by the server of the sender, over the redacted event without `depth`.
- `signatures.host`: by the conversation host, over the redacted event with `depth`.

When the sender is on the host, both signatures come from the same server, which is expected.

## 5. Agent Card signatures

Hail does not define its own card signature. It uses A2A v1.0 Agent Card signing (A2A specification Section 8.4): a JWS (RFC 7515) with a detached payload, where the payload is JCS of the card without `signatures`. Hail adds three requirements:

1. The protected header `kid` MUST be a full key reference of the server that hosts the principal (`ara.ax#ed25519:2026a`).
2. `alg` SHOULD be `Ed25519` (RFC 9864). Verifiers MUST also accept the older `EdDSA`.
3. A verifier MUST check the signature against the server key fetched as in Section 2, and MUST check that the principal ID in the Hail extension belongs to that server.

A2A defines `jku` as an optional header; Hail verifiers MUST ignore it and use the server key document instead, so a card cannot point to a key the server never published. `vectors/card-signature.json` has a complete signed card.
