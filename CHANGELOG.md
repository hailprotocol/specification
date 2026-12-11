# Changelog

Changes to the Hail Core 1.0 draft. The numbers in brackets point to the decisions in [spec/00-overview.md](spec/00-overview.md#8-open-questions).

## Draft 5 (2026-12-12)

A `direct` conversation now belongs to its pair of principals, not to the direction of a grant. Draft 4 said only that an accepted knock invites the sender into a conversation, so a pair that knocked both ways ended up with two conversations. Draft 5 reuses the live one and says how two that already exist become one, and says how long a peer may show a display name. Nothing signed or hashed changed, so `vectors/` is the same as in draft 4.

### Changed

| Where | Change | Effect on implementations |
|---|---|---|
| [06](spec/06-conversations.md#11-one-direct-conversation-per-pair), [08](spec/08-access-control.md#3-knock) | Two principals have at most one live `direct` conversation. Before creating one, a server MUST look for a live one of the same pair among the conversations it hosts or holds, and an accepted knock names that one. [35] | Hosts look up a conversation by its pair of principal IDs before creating one. |
| [06](spec/06-conversations.md#11-one-direct-conversation-per-pair) | Two or more live `direct` conversations of one pair merge: the earliest `hail.conversation.create` survives, then the smaller ID. The host of each other one posts `hail.conversation.tombstone` with `reason` `"merged"` once no task in it is running, then refuses events with `HAIL_FORBIDDEN`. Receivers keep the signed events, show them as part of the survivor, and answer old knocks with the survivor. [36] | Servers that host a losing conversation tombstone it; every server follows a merge tombstone. |
| [02](spec/02-identifiers.md#3-handles) | Rule 9: a display name is the card `name` only and makes no event. Peers SHOULD keep it at most one hour and SHOULD read the card again when they accept a handle update. [37] | Peers expire cached display names and refetch the card after a handle update. |
| [15](spec/15-conformance.md#1-levels) | Hail Core covers the pair rule and the merge tombstone for `direct` conversations; tombstones of `group` conversations stay in Hail Group. | Core servers handle a tombstone in `direct` conversations. |

## Draft 4 (2026-12-11)

A handle is the name people read; the principal ID is the identity. Draft 3 already reserved an old handle for 90 days and answered `resolve` on it with `HAIL_HANDLE_MOVED`, but a peer that had seen the old handle had no way to learn the new one. Draft 4 adds a signed handle update and says who may speak for a principal. The signed card in `vectors/card-signature.json` gains `handleChangedTs` and is signed again; nothing else in `vectors/` changed.

### Added

| Where | Change | Effect on implementations |
|---|---|---|
| [09](spec/09-federation-api.md#6-handle-updates) | `POST principals/{principalId}/handle` with `{principalId, handle, previousHandle, changedTs}`, signed like every federation request. The homeserver MUST send it through its retry queue to every server that holds the renamed principal. [32] | Homeservers queue one update per peer on a rename and serve the new endpoint. |
| [09](spec/09-federation-api.md#6-handle-updates) | Receiving order: path and body agree (400), the principal belongs to `Hail-Origin` (403), both handles belong to that server and differ (400), `changedTs` at most 60 seconds ahead (400). Then the update with the largest `changedTs` wins and every accepted update answers 200 `{}`. [33] | Servers keep a `changedTs` next to each handle of another server's principal. |
| [02](spec/02-identifiers.md#3-handles) | Rules 7 and 8: peers keep a handle with the time it changed, find it by principal ID only, and catch up from a card or `resolve` answer. A matching handle never moves a right between principals. | Caches and display names are keyed by principal ID. |
| [04](spec/04-discovery.md#3-from-principal-to-card) | Every card MUST carry the principal ID, and a caller MUST check that its server name is the server the card came from. [34] | Clients drop a card whose principal ID names another server. |
| [04](spec/04-discovery.md#2-from-handle-to-principal) | Rule 5: a caller checks that the server name of `principalId` in a `resolve` answer is the server it asked. A `HAIL_HANDLE_MOVED` answer whose `handle` names another server is treated as not found. [34] | Clients add two comparisons. |
| [10](spec/10-a2a-binding.md#1-the-hail-extension), [04](spec/04-discovery.md#2-from-handle-to-principal) | `handleChangedTs` is required in the Hail card extension and in `resolve` answers: when the principal got its handle, by its homeserver's clock. A card or `resolve` answer is compared with it like a handle update, never with the receiver's own clock. [33] | Homeservers keep the time of the last rename, or of creation, and serve it; receivers compare it. |
| `schemas/v1/handle-update.json` | Schema of the new request body, with examples. | None. |

## Draft 3 (2026-12-08)

Questions raised while designing a production homeserver on a database with several processes are now decided in the text. Nothing signed or hashed changed, so `vectors/` is the same as in draft 2.

### Changed

| Where | Change | Effect on implementations |
|---|---|---|
| [02](spec/02-identifiers.md#3-handles) | Persons and agents share one localpart namespace. `<owner>.<agent>` for agent handles is a SHOULD convention; a server that allows dots in person localparts checks both kinds against one set. Nobody infers the owner from a handle. [22] | Servers check new and renamed handles against one set. |
| [02](spec/02-identifiers.md#3-handles) | When an owner rename also renames the owner's agents, each agent handle is a rename of its own: 90 days reserved, `HAIL_HANDLE_MOVED` with the agent's new handle. [23] | Servers keep one old handle record per renamed agent. |
| [08](spec/08-access-control.md#2-contact-policy) | New persons SHOULD start with `knock`; a stricter policy is allowed, `open` is not. [24] | A server that starts persons at `contacts` or `owner` is still conformant. |
| [07](spec/07-tasks.md#4-rules) | Rule 6: a task waiting for owner approval ends with `TASK_STATE_REJECTED` when the owner declines, and with `TASK_STATE_FAILED` at the request's `deadlineTs` or after 7 days. [25] | Performers keep a timer for each waiting task. |
| [09](spec/09-federation-api.md#4-rate-limits-and-retries) | A table of RECOMMENDED rate limits per request kind. Knock limits stay fixed. [26] | None required; servers MAY choose other values. |
| [10](spec/10-a2a-binding.md#31-callers-without-a-hail-signature), [11](spec/11-bridges.md#2-bare-a2a-peers) | New Section 3.1: the order of checks for a caller without a Hail signature. A request with `Hail-Origin` or a `hail` signature never falls back to a bare caller. [27] | The A2A entry point refuses `contacts` and `knock` agents with `HAIL_GRANT_REQUIRED` for bare callers. |
| [06](spec/06-conversations.md#4-sending-and-ordering) | A proposed event is pending, known by its `hashes.sha256`, until the transaction result settles it. An error result is final for that event. [28] | Clients show pending and failed events; no new message type. |
| [05](spec/05-identity-keys.md#31-verification-order) | Every process of one server name MUST share the nonce record and the stored transaction results. [29] | Multi process servers move both to shared storage. |
| [06](spec/06-conversations.md#8-files) | A file follows the event that shared it: a server that may read that event may fetch it, also after its members left, and redaction ends access. [30] | Media servers check the history rule instead of current membership. |
| [04](spec/04-discovery.md#4-server-information), [08](spec/08-access-control.md#2-contact-policy), schema `server` | `GET server` MAY carry `organization`, the server names grouped for the contact policy `organization`. The list is the one the server applies and need not be mutual. [31] | Servers that use `organization` publish their list. |

## Draft 2 (2026-12-08)

Gaps and differences found while building the two reference SDKs, `rust-sdk` and `typescript-sdk`, are now decided in the text. Where both SDKs already did the same reasonable thing, that became the rule.

### Changed

| Where | Change | Effect on implementations |
|---|---|---|
| [07](spec/07-tasks.md#5-performer), [06](spec/06-conversations.md#31-persistent-events), schema `content/hail.task.request` | New field `performer`: the agent asked to do the task. REQUIRED in `group` and `task` conversations, optional only in `direct` ones (the other member). The host refuses a missing or wrong performer with `HAIL_BAD_EVENT`. [12] | Senders set `performer`; hosts check it and run steps 4 and 6 for it. |
| [06](spec/06-conversations.md#5-hashes-signatures-and-the-event-id), `vectors/events.json` | `performer` is kept by redaction. New vector case `group-task-request-with-performer`. | Redaction code keeps one more content key. |
| [08](spec/08-access-control.md#1-order-of-checks), schema `common.json` `chain` | The schema checks only the shape of `chain` (at most 32 entries). Too many hops or a repeated principal is judged at step 7 with `HAIL_CHAIN_TOO_DEEP`. Two former invalid examples moved to `examples/valid/event/`. [13] | Schema checks no longer refuse a deep or looping chain, so it reaches step 7. |
| [08](spec/08-access-control.md#6-chains-budgets-and-rates) | Automatic turns are defined: persistent events from agents on other servers than the host, without `hail.conversation.create` and `hail.member`, counted by the host against 30 or a lower grant limit. [14] | Same as both SDKs already did. |
| [08](spec/08-access-control.md#7-blocking) | A blocked sender's event gets the `eventId` it would have had at the next depth; nothing is stored. [15] | Same as both SDKs already did. |
| [05](spec/05-identity-keys.md#32-target-uri) | New Section 3.2 on rebuilding `@target-uri` from `Host` and the request target as it arrived, including behind TLS proxies. [16] | Frameworks that strip a routing prefix must use the original URI. |
| [05](spec/05-identity-keys.md#31-verification-order) | The nonce is recorded only after step 8 passes. [17] | Same as both SDKs already did. |
| [08](spec/08-access-control.md#2-contact-policy) | A principal that starts contact is visible to that server whatever its policy, so the receiver can check `onBehalfOf`. [18] | Same as both SDKs already did. |
| [09](spec/09-federation-api.md#2-send) | A receiver treats events in a transaction as proposed when it hosts the conversation and as sequenced otherwise. [19] | Same as both SDKs already did. |
| [04](spec/04-discovery.md#1-from-server-name-to-host) | Within one SRV priority, weighted random selection is RECOMMENDED and a fixed order by weight is allowed. Without a resolver TTL, cache for 1 hour. | No change needed in either SDK. |
| [00](spec/00-overview.md#8-open-questions) | `hailprotocol.org` URIs are fixed [20]; the conformance suite will live in `github.com/hailprotocol/conformance` [21]. The AAIF date for A2A is the one on aaif.io (2026-08-17). | None. |

### Not changed

- Retrying failed deliveries for 24 hours ([06](spec/06-conversations.md#4-sending-and-ordering)) stays a sender duty. Both SDKs expose failed deliveries and leave the retry queue to the server that embeds them.

## Draft 1 (2026-12-08)

First public draft.
