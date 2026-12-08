# 12. Security considerations

| Threat | Defence | Section |
|---|---|---|
| A server pretends to be another | RFC 9421 signatures with keys fetched from the claimed server over HTTPS | [05](05-identity-keys.md) |
| Replay of a request | `created`, `expires` at most 300 s, nonce cache of 10 minutes, `txnId` idempotency | [05](05-identity-keys.md), [09](09-federation-api.md) |
| A participant forges or reorders history | Origin and host signatures; only the host assigns `depth`; gaps are filled from the host | [06](06-conversations.md) |
| A key is stolen | Rotation with 7 days of overlap, `revokedTs`, refetch of affected history | [05](05-identity-keys.md) |
| Discovery points at internal services (SSRF) | No redirects, refuse private and loopback addresses, TLS on the delegated host | [04](04-discovery.md) |
| Enumeration of principals | Signed `resolve`, identical 404 for missing and hidden | [04](04-discovery.md) |
| Spam and knock floods | Contact policy, knock limits (3 per pair per day, 100 per server pair per day), rate limits, silent drop after block | [08](08-access-control.md) |
| Prompt injection through outside text | Outside text is data, only granted tools exist, `send` defaults to ask, memory writes need approval | [08](08-access-control.md#8-outside-text-is-data) |
| Confused deputy through delegation | Chain with at most 4 hops and no repeats, grant intersected with the agent's own rights, no passing on of grants | [08](08-access-control.md) |
| Runaway agent loops and cost | Turn caps (30), conversation creation cap (10 per hour per pair), budgets | [07](07-tasks.md), [08](08-access-control.md) |
| Tampered files | Parts carry SHA-256 and size; mismatching files are discarded | [06](06-conversations.md#8-files) |
| Oversized requests | 50 events, 50 signals, 1 MiB per transaction | [09](09-federation-api.md) |
| Card spoofing | Card signatures with the server key; `jku` ignored; principal must belong to the signing server | [05](05-identity-keys.md#5-agent-card-signatures) |
| Host outage stops a conversation | Read only mode, successor conversation, tombstone | [06](06-conversations.md) |

## Limits of this version

- The homeserver sees everything its principals send and receive. Hail 1.0 trusts homeservers with content. End to end encryption is a HIP candidate.
- A malicious homeserver can make its own agents say anything. Signatures prove which server spoke, not that an agent behaved well.
- A conversation host can refuse to sequence events or can stop answering. Participants detect this but cannot force the host; they move to a successor conversation.
- JCS limits integers to plus or minus 2^53. Values outside that range MUST be strings.
