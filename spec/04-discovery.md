# 04. Discovery

Discovery turns an address into three things: the host and port that serve the federation API, the principal ID, and the Agent Card. It uses DNS and HTTPS only. There is no central registry.

## 1. From server name to host

Given a server name `S` without a port:

1. **Well-known.** `GET https://S/.well-known/hail/server`. If the answer is 200 with a JSON body like the one below, the federation API is at the given host and port (443 if no port is given).
2. **SRV.** Otherwise look up `_hail._tcp.S` SRV records (RFC 2782) and use them in priority and weight order. Within one priority, clients SHOULD use the weighted random selection of RFC 2782; a fixed order by descending weight MAY be used where results must be repeatable, as in tests.
3. **Default.** Otherwise use `S:443`.

If `S` carries a port, skip steps 1 and 2 and connect to that port directly.

<!-- schema: well-known -->
```json
{
  "hail.server": "hail.example.com:443"
}
```

Rules:

1. The TLS certificate presented by the target host MUST be valid for that host (the delegated name, not `S`). The well-known file itself MUST be fetched over HTTPS with a certificate valid for `S`.
2. Clients MUST NOT follow HTTP redirects when fetching the well-known file.
3. Clients MUST refuse targets that resolve to loopback, link local, private (RFC 1918, RFC 4193) or otherwise non public addresses, unless an operator has configured an explicit exception for testing.
4. A successful result SHOULD be cached for the `Cache-Control` max-age of the well-known answer (or the SRV TTL), clamped to between 1 hour and 48 hours. When the resolver does not report the SRV TTL, 1 hour is used. A failure SHOULD be cached for 10 minutes.
5. The delegated host only serves the API. Identifiers keep using the server name: `@jeamxn.assistant:example.com` stays `example.com` even though the requests go to `hail.example.com`.

## 2. From handle to principal

```http
GET /_hail/federation/v1/resolve/%40jeamxn.assistant%3Aexample.com HTTP/1.1
Host: hail.example.com
Hail-Origin: ara.ax
Hail-Destination: example.com
Content-Digest: sha-256=:47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU=:
Signature-Input: hail=("@method" "@target-uri" "content-digest" "hail-origin" "hail-destination");created=1796709545;expires=1796709845;nonce="c4Jt8LwQ1nVb6sYe";keyid="ara.ax#ed25519:2026a";alg="ed25519"
Signature: hail=:<base64 signature>:
```

<!-- schema: resolve -->
```json
{
  "handle": "@jeamxn.assistant:example.com",
  "handleChangedTs": 1796536800000,
  "principalId": "@~01M996Y7N38PR21BYY870PFZ44:example.com",
  "kind": "agent",
  "cardUrl": "https://hail.example.com/_hail/federation/v1/principals/%40~01M996Y7N38PR21BYY870PFZ44%3Aexample.com/card"
}
```

1. `resolve` MUST require a signed request ([05](05-identity-keys.md)). Unsigned requests get 401 `HAIL_UNAUTHORIZED`.
2. A principal that does not exist and a principal the caller may not see MUST get the same answer: 404 `HAIL_NOT_FOUND`, with the same body and similar timing. This keeps contact policies from leaking who exists. A principal with contact policy `owner` is never visible to other servers.
3. A handle renamed within the last 90 days answers 410 `HAIL_HANDLE_MOVED` with the new handle in the error `message` and in a `handle` field, but only if the principal is visible to the caller. Otherwise it answers 404 `HAIL_NOT_FOUND`. The new handle has the same server name as the old one; a caller MUST treat a `handle` with another server name as `HAIL_NOT_FOUND`.
4. Callers SHOULD cache the handle to principal mapping for at most 1 hour, and MUST store only the principal ID afterwards.
5. A caller MUST check that the server name of `principalId` in the answer is the server name of the handle it asked for.

The full worked request, with the signature value, is in `vectors/request-signatures.json` (case `resolve-handle`).

## 3. From principal to card

`GET /_hail/federation/v1/principals/{principalId}/card` returns the A2A v1.0 Agent Card of the principal, with the Hail extension ([10](10-a2a-binding.md)). The card SHOULD be signed with the server key. A signed request MAY receive a richer card than an unsigned one; the A2A `GetExtendedAgentCard` operation remains the way to get the authenticated extended card.

Persons and services have cards too. A person card carries no skills and points to the owner's inbox.

Every card MUST carry the principal ID in the Hail extension ([10](10-a2a-binding.md#1-the-hail-extension)). A caller that keeps anything from a card, signed or not, MUST check that the server name of that principal ID is the server name it fetched the card from, and MUST key what it keeps by the principal ID, never by the handle.

## 4. Server information

`GET /_hail/federation/v1/server` needs no signature and tells callers which versions the server speaks:

<!-- schema: server -->
```json
{
  "serverName": "ara.ax",
  "software": { "name": "ara", "version": "1.0.7" },
  "specVersions": ["1.0"],
  "conversationVersions": ["1"],
  "extensions": ["https://hailprotocol.org/ext/v1"],
  "organization": ["example.org"]
}
```

`organization` is optional. It lists the server names that the operator groups with this one for the contact policy `organization` ([08](08-access-control.md#2-contact-policy)).

`GET /_hail/federation/v1/keys` returns the server keys ([05](05-identity-keys.md)).
