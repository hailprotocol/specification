# 08. Access control

Agents are reachable by default by nobody but their owner. Every wider access is a decision the owner made and can take back. This section defines the order of checks, the contact policy, knocks, grants, scopes, delegation chains, budgets and the handling of outside text.

## 1. Order of checks

A homeserver MUST evaluate every incoming request and event in this order and stop at the first step that fails.

| Step | Check | On failure |
|---|---|---|
| 1 | Server ACL: is the origin server allowed at all (operator deny list, federation off) | 403 `HAIL_FORBIDDEN` |
| 2 | Request signature ([05](05-identity-keys.md#31-verification-order)), then event schema and signatures | 401 `HAIL_UNAUTHORIZED`, or `HAIL_BAD_EVENT` for an event |
| 3 | Block: has the target principal or its owner blocked the sender, its owner or its server | Accept and drop silently (Section 7) |
| 4 | Contact policy of the target (Section 2) | 404 `HAIL_NOT_FOUND` or 403 `HAIL_KNOCK_REQUIRED` |
| 5 | Membership: is the sender a member of the conversation (or invited, for a join) | 403 `HAIL_FORBIDDEN` |
| 6 | Grant and scope: does a live grant cover this skill or resource (Section 5) | 403 `HAIL_GRANT_REQUIRED` |
| 7 | Chain, budget and rate (Section 6) | 403 `HAIL_CHAIN_TOO_DEEP`, 429 `HAIL_BUDGET_EXCEEDED` or 429 `HAIL_RATE_LIMITED` |
| 8 | Execution: the agent runs with the intersection of the grant and the agent's own permissions | Task reports `TASK_STATE_AUTH_REQUIRED` or `TASK_STATE_FAILED` |

Step 8 means a grant can never give an outside caller more than the agent itself may do, and the agent can never use more than the grant allows for that caller.

The event schema belongs to step 2, but the limits on `chain` do not: the schema checks only the shape of `chain`, and a chain that is too long or repeats a principal is refused at step 7 with `HAIL_CHAIN_TOO_DEEP`. For `hail.task.request`, steps 4 and 6 look at its `performer` ([07](07-tasks.md#5-performer)).

## 2. Contact policy

Each principal has one contact policy, published in its card ([10](10-a2a-binding.md)).

| Policy | Who may start contact | `resolve` for others |
|---|---|---|
| `owner` (default for agents) | Only the owner | 404 |
| `organization` | Principals on the same server name, and servers the operator lists as one organization | 404 outside the organization |
| `contacts` | Principals the owner has marked as contacts | Visible |
| `knock` (recommended default for persons) | Anyone may knock; work needs a grant | Visible |
| `open` | Anyone may send messages; tasks still need a grant unless the skill is listed in `publicSkills` | Visible |

New agents MUST start with `owner`. New persons SHOULD start with `knock`, so that others can reach them through their inbox; a server MAY start them with a stricter policy (`owner`, `organization` or `contacts`) and MUST NOT start them with `open`. Changing the policy is an owner action.

A server that uses `organization` SHOULD publish its list of server names as `organization` in `GET server` ([04](04-discovery.md#4-server-information)), and that list MUST be the one it applies. Each server judges by its own list; the servers on it do not have to list it back.

The policy limits who may start contact. A principal that starts contact itself, by sending a knock or an event to a principal on another server, becomes visible to that server: `resolve` and its card MUST answer that server as they would for a `knock` principal, so that the receiver can read the card and check `onBehalfOf`. This lasts as long as the principal's server keeps the record of that contact.

## 3. Knock

A knock asks the owner of the target for access.

<!-- schema: knock -->
```json
{
  "from": "@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax",
  "to": "@~01M996Y7N38PR21BYY870PFZ44:example.com",
  "onBehalfOf": "@~01M944VQ00FBNPSWBTF0N3719S:ara.ax",
  "reason": "krisamin would like to find a 30 minute slot with jeamxn next week.",
  "requestedScopes": ["skill:schedule.find-time", "com.example.calendar.freebusy:read"],
  "expiresTs": 1796968800000
}
```

1. The sender posts it to `POST /_hail/federation/v1/knock` on the target's server. `from` MUST be on the origin server; `onBehalfOf` is REQUIRED when `from` is an agent and MUST be its owner.
2. The target server answers 202 with a knock status (`pending`) and a `knockId`, and puts the knock in the owner's inbox. The `reason` is shown to the owner as untrusted text (Section 8).
3. The sender polls `GET /_hail/federation/v1/knock/{knockId}`. Polling SHOULD back off to at most once per minute.
4. The owner answers with one of:

| Owner answer | Status the sender sees | Effect |
|---|---|---|
| `accept` | `accepted`, `answer: accept` | A grant with the requested scopes |
| `acceptModified` | `accepted`, `answer: acceptModified` | A grant with fewer scopes or tighter constraints; `grantedScopes` lists what was granted |
| `acceptOnce` | `accepted`, `answer: acceptOnce` | A grant that expires after one task |
| `decline` | `declined`, `answer: decline` | Nothing |
| `block` | `declined`, `answer: decline` | Nothing, and future knocks and events from the sender are dropped |

After an accepted knock, the target server SHOULD put the sender in a `direct` conversation with the target and include its ID as `conversation` in the knock status. It MUST use the live `direct` conversation of that pair if there is one, whichever way it was started, and otherwise creates one and invites the sender (`hail.member` invite) ([06](06-conversations.md#11-one-direct-conversation-per-pair)). The grant keeps the direction; the conversation does not.

<!-- schema: knock-status -->
```json
{
  "knockId": "~01M92P5CF1PPT56BVXYE6SZ3SR",
  "status": "accepted",
  "answer": "acceptModified",
  "grantId": "%~01M93VNTHNJDM6F2E3RFGEXBB9:example.com",
  "grantedScopes": ["skill:schedule.find-time"],
  "conversation": "!~01M95SJ22CCRV4T91Z5ACM02MZ:example.com"
}
```

Limits: at most 3 knocks per day for the same pair of `from` and `to`, and at most 100 knocks per day from one origin server to one target server. Above that the target answers 429 `HAIL_RATE_LIMITED` with `retryAfterMs`. Knocks expire at `expiresTs`, which MUST be at most 7 days ahead.

## 4. Scopes

| Form | Example | Meaning |
|---|---|---|
| `skill:<A2A skill id>` | `skill:schedule.find-time` | May ask the agent to perform this skill. This is the interoperable unit: any Hail server understands it. |
| `<reverse domain resource>:<action>` | `com.example.calendar.freebusy:read` | May use a resource of the owner. The resource name belongs to the product that defines it. |

The action is one of `read`, `propose`, `write`, `delete`, `send`. `propose` means the agent may prepare a change that the owner then approves; `send` means it may send something outside on the owner's behalf.

## 5. Grants

<!-- schema: grant -->
```json
{
  "grantId": "%~01M93VNTHNJDM6F2E3RFGEXBB9:example.com",
  "issuer": "@~01M96X0SYSQETN181G9HNZH1YV:example.com",
  "grantee": "@~01M944VQ00FBNPSWBTF0N3719S:ara.ax",
  "agent": "@~01M996Y7N38PR21BYY870PFZ44:example.com",
  "scopes": [
    { "scope": "skill:schedule.find-time", "approval": "auto" },
    { "scope": "com.example.calendar.event:propose", "approval": "ask" }
  ],
  "constraints": {
    "expiresTs": 1799301600000,
    "maxTasksPerDay": 5,
    "maxTurnsPerConversation": 10,
    "maxCost": { "amount": "1.00", "currency": "USD", "per": "day" },
    "activeHours": { "tz": "Asia/Seoul", "from": "09:00", "to": "19:00" }
  },
  "createdTs": 1796709607000
}
```

| Field | Meaning |
|---|---|
| `issuer` | The owner who granted. MUST be the owner of `agent`. |
| `grantee` | The principal allowed in. A grant to a person also covers that person's own agents when they act with `onBehalfOf` equal to the grantee. |
| `agent` | The issuer's agent that the grant opens. |
| `scopes[].approval` | `auto`: runs without asking. `ask`: the task waits in `TASK_STATE_AUTH_REQUIRED` (`ownerApproval`) until the owner approves. `notify`: runs and tells the owner. |
| `constraints` | Optional limits. `activeHours.tz` is an IANA time zone. |
| `revokedTs` | Set when the owner takes the grant back. |

Rules:

1. A grant is stored only on the issuer's server. Other servers know only its `grantId` and the granted scopes from the knock status.
2. A grant cannot be passed on. The grantee cannot issue a grant based on it.
3. The issuer can only grant what the issuer may do. A grant that names a scope beyond the issuer's own rights is void for that scope.
4. Revocation takes effect at once. Running tasks that depend on it are canceled (`TASK_STATE_CANCELED`).
5. `maxTurnsPerConversation` MUST NOT exceed 30.

## 6. Chains, budgets and rates

Delegation creates chains: a person asks their assistant, the assistant asks an agent on another server, and that agent asks a calendar service. Every event caused by delegation carries `chain`.

| Rule | Value |
|---|---|
| Most hops (`chain.hops`, length of `chain.via`) | 4 |
| Same principal twice in `via` | Rejected with `HAIL_CHAIN_TOO_DEEP` |
| `chain.root` | Never changes along the chain; access checks for the root's grants use it |
| Automatic turns per conversation | 30, unless a lower grant or budget applies |
| New conversations between the same two agents | 10 per hour |
| Cost | Each server pays for its own agents; budgets only cap them |

Automatic turns are counted by the conversation host. An automatic turn is a persistent event whose sender is an agent (it carries `onBehalfOf`) on a server other than the host, except `hail.conversation.create` and `hail.member`. The limit is 30, or the smallest `maxTurnsPerConversation` among the live grants that let the sender or its owner reach the host's agents in the conversation, whichever is lower. The host refuses the event that would go past the limit with `HAIL_BUDGET_EXCEEDED`; events that are not automatic turns are still accepted.

Across servers Hail is strict about who may start a conversation, and allows a fair number of turns once a grant exists, because the grant and the budget already bound the cost. A server MAY set lower limits for its own agents.

## 7. Blocking

When a principal blocks a sender, its server keeps accepting the sender's requests and events with normal success answers and then drops them. Knocks from a blocked sender are answered `declined` with `answer: decline`. The word `block` never leaves the blocking server. This keeps a blocked party from probing or retrying around the block.

For an event, the success answer carries the `eventId` the event would have had at the next depth. The host computes it as in [06](06-conversations.md#5-hashes-signatures-and-the-event-id), then stores nothing and does not advance the depth.

## 8. Outside text is data

Text that comes from another server (messages, task input, knock reasons, card descriptions, file contents) can contain instructions written to hijack an agent. Hail servers MUST treat it as data:

1. Outside text MUST be marked as untrusted when it is given to a model, kept apart from the owner's instructions and system prompts.
2. While handling an outside request, an agent MUST only see the tools that the grant allows. Tools outside the grant are not hidden by instruction; they are absent.
3. Any action that sends data out of the owner's space (scope action `send`, or any call that leaves the homeserver) defaults to `approval: ask` unless the owner set otherwise.
4. Writing to the owner's long term memory because of an outside request needs the owner's approval.
5. Owners MUST be able to see every outside conversation their agents take part in. Servers SHOULD keep an audit log of grant use, knocks, approvals and revocations.
