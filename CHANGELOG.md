# Changelog

Changes to the Hail Core 1.0 draft. The numbers in brackets point to the decisions in [spec/00-overview.md](spec/00-overview.md#8-open-questions).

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
