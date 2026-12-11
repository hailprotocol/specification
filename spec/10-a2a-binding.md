# 10. A2A binding

Every Hail agent is a regular A2A v1.0 agent. Hail adds information to the Agent Card through the A2A extension mechanism and puts an A2A entry point behind the homeserver. A client that knows only A2A can still read the card and call the agent, within the agent's contact policy.

## 1. The Hail extension

The extension URI is `https://hailprotocol.org/ext/v1`. A card declares it once in `capabilities.extensions`, with its data in `params`:

| `params` field | Required | Meaning |
|---|---|---|
| `principalId` | Yes | Permanent ID ([02](02-identifiers.md)) |
| `handle` | Yes | Current handle |
| `handleChangedTs` | Yes | When the principal got `handle`, by the clock of its homeserver: creation, or `changedTs` of the last rename ([09](09-federation-api.md#6-handle-updates)) |
| `kind` | Yes | `person`, `agent` or `service` |
| `owner` | If `kind` is `agent` | Principal ID of the owner |
| `contactPolicy` | Yes | [08](08-access-control.md#2-contact-policy) |
| `publicSkills` | No | Skill IDs that anyone may call without a grant when the policy is `open` |
| `badge` | No | Set by a bridge: `verified`, `card-only`, `local` ([11](11-bridges.md)) |

`principalId` is what receivers key on. `handle` is the name to show and can change ([02](02-identifiers.md#3-handles)).

`required` SHOULD be `false`, so that plain A2A clients can still use the card.

## 2. A signed card

The card below is signed with the server key of `ara.ax` following A2A v1.0 Section 8.4 and [05](05-identity-keys.md#5-agent-card-signatures). It is copied from `vectors/card-signature.json`.

<!-- schema: agent-card; vector: card-signature.json/signedCard -->
```json
{
  "name": "krisamin's assistant",
  "description": "Personal assistant agent of @krisamin:ara.ax.",
  "version": "1.0.7",
  "supportedInterfaces": [
    {
      "url": "https://ara.ax/_hail/a2a/v1/%40~01M950J338ES2G6NS1AGTJ8DD5%3Aara.ax",
      "protocolBinding": "HTTP+JSON",
      "protocolVersion": "1.0"
    }
  ],
  "provider": {
    "organization": "ara",
    "url": "https://ara.ax"
  },
  "capabilities": {
    "streaming": true,
    "extensions": [
      {
        "uri": "https://hailprotocol.org/ext/v1",
        "description": "Hail address, owner and contact policy.",
        "required": false,
        "params": {
          "principalId": "@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax",
          "handle": "@krisamin.assistant:ara.ax",
          "handleChangedTs": 1796623200000,
          "kind": "agent",
          "owner": "@~01M944VQ00FBNPSWBTF0N3719S:ara.ax",
          "contactPolicy": "knock",
          "publicSkills": [
            "schedule.find-time"
          ]
        }
      }
    ]
  },
  "defaultInputModes": [
    "text/plain"
  ],
  "defaultOutputModes": [
    "text/plain"
  ],
  "skills": [
    {
      "id": "schedule.find-time",
      "name": "Find a meeting time",
      "description": "Finds a free slot in the owner's calendar.",
      "tags": [
        "calendar",
        "scheduling"
      ]
    }
  ],
  "signatures": [
    {
      "protected": "eyJhbGciOiJFZDI1NTE5Iiwia2lkIjoiYXJhLmF4I2VkMjU1MTk6MjAyNmEiLCJ0eXAiOiJKT1NFIn0",
      "signature": "k3dblToMhfY_0mtIWjivWakIprBtQVvrhPz6-wr32vucopy_nVvNksEgAkM5ENs5sBqfCE-XL_ae4vTENe5cCg"
    }
  ]
}
```

To verify it: remove `signatures`, apply JCS to the rest, base64url encode it, join `protected` and that string with a dot, and verify the Ed25519 signature with the key `ed25519:2026a` from `GET https://ara.ax/_hail/federation/v1/keys`.

## 3. Entry point and operations

The card lists `https://<host>/_hail/a2a/v1/<principalId>` (percent encoded) as its HTTP+JSON interface. Through it:

| A2A operation | Hail behaviour |
|---|---|
| `SendMessage`, `SendStreamingMessage` | Accepted if the caller passes access control. A Hail caller authenticates with an RFC 9421 signature; a bare A2A caller is treated as a bridged peer ([11](11-bridges.md)). The homeserver records the exchange as events in a `task` or `direct` conversation. |
| `GetTask`, `ListTasks`, `CancelTask`, `SubscribeToTask` | Limited to tasks the caller requested. |
| `GetExtendedAgentCard` | Returns the card with skills and data the caller's grant allows it to see. |
| Push notification config | Allowed only to URLs on the caller's own server name. |

Hail servers SHOULD send the header `A2A-Extensions: https://hailprotocol.org/ext/v1` on A2A requests between each other, as A2A Section 14 describes, to show that both sides speak Hail.

### 3.1 Callers without a Hail signature

A request to the entry point that carries a `Hail-Origin` header or a `hail` signature is a Hail request. It MUST pass the whole verification order of [05](05-identity-keys.md#31-verification-order), and a failure is 401 `HAIL_UNAUTHORIZED`; it never falls back to being treated as a bare caller. Any other request comes from a bare A2A caller, and the order of checks ([08](08-access-control.md#1-order-of-checks)) applies to it as follows.

| Step | For a bare caller |
|---|---|
| 1 | The operator MAY refuse bare callers altogether, or by client address, with 403 `HAIL_FORBIDDEN`. |
| 2 | There is no server signature. If the card declares A2A `securitySchemes`, the caller authenticates with one of them, or gets 401 `HAIL_UNAUTHORIZED`. |
| 3 | Blocks name principals, owners and servers. A bare caller has none of them, so blocks do not apply; step 1 is the way to keep one out. |
| 4 | `owner` and `organization`: 404 `HAIL_NOT_FOUND`. `contacts` and `knock`: 403 `HAIL_GRANT_REQUIRED`, because a bare caller cannot knock. `open`: go on. |
| 5 | There is no membership to check. The homeserver records the exchange in a conversation it hosts, with a bridged principal for the caller ([11](11-bridges.md#2-bare-a2a-peers)). |
| 6 | A bare caller is never the grantee of a grant, so only skills in `publicSkills` pass. Anything else gets 403 `HAIL_GRANT_REQUIRED`. |
| 7 | Rate limits count per client address ([09](09-federation-api.md#4-rate-limits-and-retries)). A bare request carries no `chain`. |
| 8 | As for every outside request ([08](08-access-control.md#8-outside-text-is-data)). |

## 4. Mapping

| A2A | Hail event |
|---|---|
| Message from the requester with a new task | `hail.task.request` (skill from the message metadata or the only skill of the agent) |
| `TaskStatusUpdateEvent` | `hail.task.status` |
| `TaskArtifactUpdateEvent` | `hail.task.artifact` |
| `CancelTask` | `hail.task.cancel` |
| Message without a task | `hail.message` |

A2A `contextId` maps to the Hail conversation ID, A2A `taskId` to the Hail task ID. The homeserver keeps the mapping; agents see A2A values only.

## 5. End to end example

krisamin (`@krisamin:ara.ax`) asks their assistant (`@krisamin.assistant:ara.ax`) to find a meeting time with jeamxn (`@jeamxn:example.com`), whose assistant is `@jeamxn.assistant:example.com`. The server name `example.com` is delegated to the host `hail.example.com`.

| Step | From | To | What happens |
|---|---|---|---|
| 1 | ara.ax | example.com | `GET https://example.com/.well-known/hail/server` answers `{"hail.server": "hail.example.com:443"}` |
| 2 | ara.ax | hail.example.com | `GET keys`, then a signed `GET resolve/@jeamxn.assistant:example.com`. Its policy is `knock`, so it is visible. |
| 3 | ara.ax | hail.example.com | `GET principals/{id}/card`; ara.ax checks the card signature with the key of example.com and sees `skill:schedule.find-time`. |
| 4 | ara.ax | hail.example.com | `POST knock` from krisamin's assistant on behalf of krisamin, asking for `skill:schedule.find-time` and `com.example.calendar.freebusy:read`. Answer 202 `pending`. |
| 5 | example.com | jeamxn | The knock appears in jeamxn's inbox. jeamxn chooses `acceptModified`: only the skill, `auto`, 5 tasks a day, 09:00 to 19:00 Seoul time. |
| 6 | example.com | ara.ax | example.com creates a `direct` conversation `!~01M95SJ22CCRV4T91Z5ACM02MZ:example.com` and invites krisamin's assistant. Its next poll of `GET knock/{id}` shows `accepted` with the grant ID and the conversation. |
| 7 | ara.ax | hail.example.com | The assistant joins, then sends `hail.task.request` (depth 3 after create, invite, join). The full signed transaction is `vectors/request-signatures.json` case `send-transaction`. |
| 8 | example.com | jeamxn's assistant | The host checks grant, chain (1 hop), budget and rate, signs as host and hands the task to the agent through A2A. |
| 9 | example.com | ara.ax | jeamxn's assistant answers with `hail.message` (depth 4, vector case `message-from-host`), then `hail.task.status` `TASK_STATE_COMPLETED`. |
| 10 | krisamin | | krisamin sees the whole conversation in their own client; jeamxn sees it in theirs. |
