# 15. Conformance and versions

## 1. Levels

| Level | A server at this level MUST | Typical use |
|---|---|---|
| Hail Core | Discovery and `resolve` ([04](04-discovery.md)); server keys and request signatures ([05](05-identity-keys.md)); `direct` and `task` conversations as host and as participant, with one `direct` conversation per pair and the merge tombstone ([06](06-conversations.md)); tasks ([07](07-tasks.md)); contact policy, knock, grants, chains, budgets ([08](08-access-control.md)); all endpoints in [09](09-federation-api.md); the card extension and A2A entry point ([10](10-a2a-binding.md)); all codes in [14](14-errors.md) | Any homeserver |
| Hail Group | Hail Core, plus `group` conversations with config, invite, remove, redaction by the creator, `historyVisibility` and tombstones | Team and community servers |
| Hail Bridge | Hail Core, plus bare A2A peers and local agents with badges ([11](11-bridges.md)) | Servers that front existing agents |

A client or library MAY claim a level for the parts it implements, for example "Hail Core verifier" for a library that checks signatures and events.

## 2. Test vectors

An implementation of Hail Core MUST reproduce every value in `vectors/`:

| File | What it checks |
|---|---|
| `keys.json` | Building Ed25519 test keys from their labels |
| `jcs.json` | RFC 8785 output, including the samples from RFC 8785 |
| `events.json` | Content hash, origin and host signing inputs, signatures, event ID, redaction |
| `request-signatures.json` | RFC 9421 signature base, `Content-Digest` and signature |
| `card-signature.json` | A2A Agent Card JWS with a Hail server key |
| `server-keys.json` | Self signed key document |
| `identifiers.json` | Valid and invalid identifiers of every kind |

The vectors are produced by a Node implementation and checked by an independent Python implementation in this repository. A fuller suite will live in `github.com/hailprotocol/conformance`.

## 3. Versions

| Thing | Rule |
|---|---|
| Specification | `major.minor`. Minor versions only add optional things. A major version may break. |
| HTTP API | Major version in the path (`/v1`). Servers MAY serve several majors side by side. |
| Conversation rules | `version` in `hail.conversation.create`, an integer string. Fixed for the life of a conversation. |
| Negotiation | Each side reads the other's `GET server` and uses the highest version both list. With no common version, requests fail with `HAIL_UNKNOWN_VERSION`. |
| Unknown fields | MUST be kept, stored and forwarded, and are included in hashes ([03](03-namespaces.md)). |

The extension URI `https://hailprotocol.org/ext/v1` and the schema URIs under `https://hailprotocol.org/schema/v1/` change only with a major version.
