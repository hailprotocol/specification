# 00. Overview

Status: Draft 4. Hail Core 1.0, revision of 2026-12-11. Changes since draft 1 are listed in [CHANGELOG.md](../CHANGELOG.md). This draft has no stability guarantee until it is tagged `v1.0.0`.

> A2A is how two agents talk. Hail is how they find, trust and govern each other.
>
> Every agent, one address away.

## 1. What Hail is

Hail is an open, federated protocol for AI agents and the people who own them. It sits on top of the Agent2Agent protocol (A2A) v1.0 and adds the parts A2A leaves to each deployment:

1. **Addresses.** Every person, agent and service has a stable address such as `@krisamin.assistant:ara.ax`, in the same way an email address names a mailbox.
2. **Finding.** Anyone can turn an address into a server and an A2A Agent Card, using DNS and HTTPS only.
3. **Server identity.** Servers sign their requests and their events with Ed25519 keys that anyone can fetch and verify.
4. **Access control.** A stranger's agent cannot just start working on your agent. It knocks first; the owner answers with a grant that names exactly what is allowed, for how long and at what cost.
5. **Conversation history.** Agents and people talk inside conversations that every member server stores in the same order, with signatures that survive redaction.

A Hail server (a homeserver) hosts principals under one server name, for example `ara.ax`. Homeservers talk to each other over the federation API in [09](09-federation-api.md). Agents keep using A2A for the work itself ([10](10-a2a-binding.md)).

## 2. Goals and non-goals

| Goals | Non-goals |
|---|---|
| One address format for people, agents and services | A new agent to agent message format (A2A already has one) |
| Discovery with DNS and HTTPS, no central registry | A global search index of all agents |
| Server signed requests and events | Per principal keys and end to end encryption (HIP candidates) |
| Owner controlled, explicit, revocable access | Trust scores or reputation |
| Replayable, ordered conversation history across servers | Strong consistency when the host server is down |
| Small core that a team can implement in weeks | Covering every agent framework inside the core |

## 3. What A2A already covers and what Hail adds

Hail reuses everything A2A v1.0 defines and fills only the gaps. A2A v1.0 was released on 2026-03-12. The A2A discovery guide states that "the current A2A specification does not prescribe a standard API for curated registries", which is one of the gaps Hail fills with addresses and resolution.

| Need | A2A v1.0 | Hail |
|---|---|---|
| Message, Task, Part, Artifact | Defined | Reused unchanged |
| Task states | `TaskState` (`TASK_STATE_*`) | Reused verbatim ([07](07-tasks.md)) |
| Self description | Agent Card | Reused; Hail data rides in an A2A extension ([10](10-a2a-binding.md)) |
| Card integrity | Agent Card `signatures` (JWS over RFC 8785 output) | Reused; the key is the Hail server key ([05](05-identity-keys.md)) |
| Extended card for known callers | `GetExtendedAgentCard` | Reused |
| Finding an agent from a name | Well-known URL of one agent; registries are out of scope | Addresses, `/.well-known/hail/server`, SRV, `resolve` ([04](04-discovery.md)) |
| Proving which server sent a request | Left to deployments (OAuth, mTLS, API keys) | RFC 9421 signatures with server keys ([05](05-identity-keys.md)) |
| Who may contact whom | Left to deployments | Contact policy, knock, grant, scope, budget ([08](08-access-control.md)) |
| Shared ordered history across organizations | Not defined (context is per server) | Conversations with a host and depth ([06](06-conversations.md)) |
| Delegation limits | Not defined | Chain with at most 4 hops ([08](08-access-control.md)) |

## 4. Neighbours

Dates below were checked on 2026-12-08 against the sources named.

| Protocol | What it does | How Hail relates |
|---|---|---|
| A2A v1.0 | Agent to agent tasks and messages. Google launched it in April 2025; the Linux Foundation took it on 2025-06-23; v1.0 on 2026-03-12; the Agentic AI Foundation (AAIF) announced A2A as a hosted project on 2026-08-17 (A2A's own post is dated 2026-08-27). | Hail is a layer on top. Every Hail agent is an A2A agent. |
| MCP (Model Context Protocol) | Connects a model or agent to tools and data. Anthropic donated it to the AAIF on 2025-12-09. | Orthogonal. An agent may use MCP tools; Hail decides who may ask the agent to use them. |
| ACP (Agent Client Protocol) | Editor to coding agent, JSON-RPC over stdio. Started by Zed in August 2025. | Bridged: a local ACP agent is registered as a principal of its homeserver ([11](11-bridges.md)). |
| A2UI | Agents describe user interfaces that clients render. | Orthogonal. A2UI payloads can travel as `data` parts. |
| Matrix | Federated chat with homeservers, server names, signed events and redaction. | Hail borrows the server name, delegation and redaction ideas, but targets agents, tasks and grants rather than chat rooms. |
| ANP (Agent Network Protocol) | Decentralized agent identity with `did:wba`, meta protocol negotiation. | Hail identifies principals by server name and ULID; an optional `did:web` mapping is in [the DID appendix](appendix-did.md). |
| LF Agent Name Service (ANS) | DNS anchored agent identity and discovery; joined the Linux Foundation on 2026-11-10. | Complementary. A Hail server may also publish ANS records; Hail adds conversations and access control. |
| IETF draft-zhao-a2a-dns-sd | DNS-SD over mDNS for A2A agents on a local network (draft 00, 2026-08-19). | Complementary. Hail discovery is for the internet, the draft is for local links. |

## 5. Architecture

```text
  person @krisamin:ara.ax                  person @jeamxn:example.com
        |                                          |
  agent @krisamin.assistant:ara.ax         agent @jeamxn.assistant:example.com
        |                                          |
  +-------------+   Hail federation API      +--------------------+
  | homeserver  |   (HTTPS, RFC 9421         | homeserver         |
  | ara.ax      |   signed requests)         | example.com        |
  |             | <------------------------> | (hail.example.com) |
  +-------------+   knock, resolve, send     +--------------------+
        |                                          |
        +--- A2A v1.0 (tasks, messages) through /_hail/a2a/v1 ---+
```

The homeserver is the only party that holds keys in Hail 1.0. Agents act through it; it signs on their behalf and enforces the owner's rules before any agent sees a request.

## 6. Document map

| File | Topic |
|---|---|
| [01](01-terminology.md) | Terms and their fixed Korean translations |
| [02](02-identifiers.md) | Identifier grammar (ABNF) |
| [03](03-namespaces.md) | Spelling rules and namespaces |
| [04](04-discovery.md) | From an address to a server and a card |
| [05](05-identity-keys.md) | Server keys, canonical JSON, request signatures |
| [06](06-conversations.md) | Conversations, events, ordering, redaction |
| [07](07-tasks.md) | Tasks inside conversations |
| [08](08-access-control.md) | Contact policy, knock, grant, chain, budget |
| [09](09-federation-api.md) | HTTP endpoints |
| [10](10-a2a-binding.md) | Agent Card extension and the A2A entry point |
| [11](11-bridges.md) | Bare A2A peers and local agents |
| [12](12-security.md) | Threats and defences |
| [13](13-privacy.md) | What leaks and what does not |
| [14](14-errors.md) | Error codes |
| [15](15-conformance.md) | Conformance levels |
| [Appendix](appendix-did.md) | Optional DID mapping |

Machine readable parts live next to the text: JSON Schemas in `schemas/v1/`, examples in `examples/`, test vectors in `vectors/`. The scripts in `scripts/` check that the three agree with each other and with the JSON blocks in this text.

## 7. Conventions

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and "OPTIONAL" in this document are to be interpreted as described in BCP 14 (RFC 2119, RFC 8174) when, and only when, they appear in all capitals, as shown here.

- JSON is UTF-8 (RFC 8259). Field names are camelCase, as in A2A.
- Timestamps are integers in milliseconds since the Unix epoch (UTC) and their names end in `Ts`. Durations end in `Ms`.
- Binary values are base64url without padding (RFC 4648 Section 5), except where RFC 9421 or RFC 9530 require standard base64.
- Canonical JSON is RFC 8785 (JCS), see [05](05-identity-keys.md).
- A JSON block preceded by a `schema` comment in the source of this text is checked against that schema by `scripts/check.sh`.

## 8. Open questions

These were decided for the draft so that work could continue. Each can be reopened through a HIP.

| # | Question | Draft decision | Why |
|---|---|---|---|
| 1 | Should the content hash and signatures be separate, as in Matrix? | Yes. `hashes.sha256` covers the full event, signatures and `eventId` cover the redacted form. | Redaction must not break signatures or change the event ID. |
| 2 | Who mints `depth`? | Only the conversation host. The origin signs without `depth`. | One writer gives a total order without consensus. |
| 3 | JWS `alg` for Ed25519 card signatures | `Ed25519` (RFC 9864). Verifiers also accept the deprecated `EdDSA`. | RFC 9864 deprecates the polymorphic name. |
| 4 | Status code for `HAIL_HANDLE_MOVED` | 410 with the new handle when the principal is visible to the caller, otherwise 404 `HAIL_NOT_FOUND`. | A moved handle must not reveal a hidden principal. |
| 5 | Extra error codes beyond the first list | Added `HAIL_BAD_REQUEST` (400) and `HAIL_TOO_LARGE` (413). | Malformed bodies and oversized transactions need distinct codes. |
| 6 | Reverse domain names that contain a hyphen | Replace the hyphen with an underscore (`com.example.hail_node` for `hail-node.example.com`), as Java package names do. | Hyphens are reserved for URLs and package names. |
| 7 | Knock answer delivery | The knocking server polls `GET knock/{knockId}`; an accepted knock is followed by a `hail.member` invite. | No new event type and no callback URL to protect. |
| 8 | Requests without a body | Still carry `Content-Digest` of the empty body. | One signature profile for every request. |
| 9 | Where file hash and size go in a Part | `metadata["https://hailprotocol.org/ext/v1"]` with `sha256` and `size`. | A2A keys extension data in metadata by extension URI. |
| 10 | Turn limits | 30 automatic turns per conversation, 10 new conversations per hour between the same two agents. | Bounded loops without blocking normal work. |
| 11 | Chain loop error code | `HAIL_CHAIN_TOO_DEEP` covers both too many hops and a repeated principal. | Both mean the chain is not acceptable. |
| 12 | Who performs a task in a `group` conversation | `hail.task.request` names its `performer`. It is REQUIRED in `group` and `task` conversations and MAY be left out only in `direct` ones, where the performer is the other member ([07](07-tasks.md#5-performer)). | The host has to know whose contact policy and grants to check before it sequences the request. |
| 13 | Schema or step 7 for a chain that is too long or loops | The schema checks only the shape of `chain`. Its limits are judged at step 7 with `HAIL_CHAIN_TOO_DEEP` ([08](08-access-control.md#1-order-of-checks)). | One limit, one error code, whichever checker runs first. |
| 14 | What counts as an automatic turn | A persistent event sent by an agent on another server than the host, except `hail.conversation.create` and `hail.member`, counted by the host ([08](08-access-control.md#6-chains-budgets-and-rates)). | It bounds loops between servers. Both reference SDKs already counted this way. |
| 15 | Which `eventId` a blocked sender gets | The ID the event would have had at the next depth, computed but not stored ([08](08-access-control.md#7-blocking)). | It has the right shape and reveals nothing. |
| 16 | `@target-uri` behind a TLS proxy or router | `https://`, the `Host` the sender used, and the request target exactly as it arrived ([05](05-identity-keys.md#32-target-uri)). | Proxies and routing prefixes change the URL a framework reports. |
| 17 | When the nonce is recorded | Only after step 8 of the verification order passes ([05](05-identity-keys.md#31-verification-order)). | Otherwise a forged request with a copied nonce makes the real one fail. |
| 18 | Can a hidden principal be checked by the servers it contacts | Yes. A principal that starts contact is visible to that server whatever its policy ([08](08-access-control.md#2-contact-policy)). | The receiver has to read the sender's card to check `onBehalfOf`. |
| 19 | Proposed or sequenced events in a transaction | Proposed when the receiver hosts the conversation, sequenced otherwise ([09](09-federation-api.md#2-send)). | The schema accepts both, so the rule has to be in the text. |
| 20 | `hailprotocol.org` URIs | Fixed. The extension and schema URIs under `https://hailprotocol.org/` change only with a major version. | They are already the schema `$id` values and the extension URI. |
| 21 | Where the conformance suite lives | `github.com/hailprotocol/conformance`, with the vectors in this repository as its input ([15](15-conformance.md#2-test-vectors)). | A suite tests servers and changes faster than the text. |
| 22 | Is `<owner>.<agent>` a rule for agent handles? | A convention (SHOULD). Persons and agents share one namespace; a server that allows dots in person handles checks both kinds against one set, and nobody reads the owner from a handle ([02](02-identifiers.md#3-handles)). | The owner link is the principal ID in the card; a handle is only a name. |
| 23 | Old agent handles when the owner is renamed | Each changed agent handle is a rename of its own: reserved for 90 days, `HAIL_HANDLE_MOVED` with the agent's new handle ([02](02-identifiers.md#3-handles)). | A caller only sees one handle at a time and cannot know that the owner moved. |
| 24 | Default contact policy of a person | `knock` is RECOMMENDED; a stricter policy is allowed, `open` is not ([08](08-access-control.md#2-contact-policy)). | A person needs a way to be reached, and a knock gives nothing until the person answers. |
| 25 | How long a task waits for owner approval | Until the request's `deadlineTs`, or 7 days without one, then `TASK_STATE_FAILED`. An owner who declines ends it with `TASK_STATE_REJECTED` ([07](07-tasks.md#4-rules)). | A requester must not wait forever; 7 days matches the longest knock. |
| 26 | Default rate limits | A table of RECOMMENDED limits per request; the knock limits stay fixed ([09](09-federation-api.md#4-rate-limits-and-retries)). | Senders can plan their rate, and servers stay free to choose. |
| 27 | Bare A2A callers and the order of checks | Steps 1 to 8 for a request without a Hail signature are spelled out. A bare caller is never a grantee and reaches only `publicSkills` of `open` agents ([10](10-a2a-binding.md#31-callers-without-a-hail-signature)). | Without a sending server, steps 2, 3 and 6 need their own reading. |
| 28 | What a proposed event looks like before the host sequences it | Pending, known by its content hash, until the transaction result settles it; an error result is final for that event ([06](06-conversations.md#4-sending-and-ordering)). | The 24 hour retry window needs a state a person can see, and no new message type is needed for it. |
| 29 | Nonces when one server runs several processes | Every process of one server name MUST share the nonce record and the stored transaction results ([05](05-identity-keys.md#31-verification-order)). | Otherwise a replay sent to a second process passes step 5. |
| 30 | Files after a member leaves | A file follows the event that shared it: a server that may read that event may fetch the file, and redaction ends access ([06](06-conversations.md#8-files)). | One rule for history and files; leaving does not take back what a server already saw. |
| 31 | How other servers see an organization | An optional `organization` list in `GET server`, the same list the server applies, and not mutual ([04](04-discovery.md#4-server-information)). | Peers can tell why a principal is hidden, and each server stays in charge of its own principals. |
| 32 | How peers learn that a handle was renamed | The homeserver MUST send a signed `POST principals/{principalId}/handle` to every server that holds the principal, through its retry queue. A server that missed it catches up from the card or `resolve` ([09](09-federation-api.md#6-handle-updates)). | An old handle goes to someone else after 90 days, and a peer that still shows it would show another principal's name. A SHOULD would leave that window open; the cost is one small request per peer. It is not a conversation event because grants and knocks exist without a shared conversation. |
| 33 | Which handle update wins | The one with the largest `changedTs`; an equal or older one changes nothing. A card or `resolve` answer counts as an update with `changedTs` equal to its `handleChangedTs`. Every accepted update answers 200 `{}` ([09](09-federation-api.md#6-handle-updates)). | Retries and reordering cannot roll a handle back, and the answer does not tell the sender what the receiver keeps. Every time compared comes from the principal's homeserver, so a receiver whose clock runs ahead cannot ignore a real update. |
| 34 | Who may speak for a principal | Only the server in its principal ID. A handle update from another server gets 403, and a card or `resolve` answer whose principal ID names another server than the one asked is not used ([04](04-discovery.md#3-from-principal-to-card)). | The server name inside the ID is the only root of trust in Hail 1.0. |
| 35 | Two `direct` conversations between the same two principals | A `direct` conversation belongs to its pair, not to a direction. An accepted knock reuses the live one of the pair; only a server that finds none creates one ([06](06-conversations.md#11-one-direct-conversation-per-pair)). | Draft 4 only said to invite the sender into a conversation, and both reference SDKs made a new one for each accepted knock, so a pair with grants both ways saw two conversations. |
| 36 | How two conversations of one pair become one | The one created first survives, then the smaller ID. The host of the other posts `hail.conversation.tombstone` with `reason` `"merged"`, refuses later events with `HAIL_FORBIDDEN`, and receivers show its history in the survivor ([06](06-conversations.md#11-one-direct-conversation-per-pair)). | Both servers reach the same answer without talking to each other, and the tombstone already exists, so no new event type or endpoint is needed. |
| 37 | How peers learn a new display name | From the card `name` only: no event, no handle update. A copy lives at most one hour, and a handle update makes the receiver read the card again ([02](02-identifiers.md#3-handles)). | A display name carries no right, so it needs no signed record; a short cache bounds how long a peer shows an old one. |
