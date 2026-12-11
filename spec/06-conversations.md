# 06. Conversations and events

A conversation is an ordered log of events shared by its members. Each conversation has exactly one conversation host: the server named in its ID. The host gives every event its position (`depth`) and a second signature. Every participant server keeps a full copy.

## 1. Kinds

| Kind | Members | Typical use |
|---|---|---|
| `direct` | Two principals | A person or agent talking to one other principal |
| `group` | Two or more | Several people and agents working together |
| `task` | Requester and performer, plus their owners as observers | One delegated task with its own budget |

The kind is fixed in `hail.conversation.create` and cannot change.

### 1.1 One `direct` conversation per pair

Two principals have at most one live `direct` conversation, whoever started contact and whichever server hosts it. A grant has a direction (issuer, grantee, agent); a `direct` conversation does not, so the grants in both directions between the same two principals lead into the same conversation.

1. A `direct` conversation is live until it has a `hail.conversation.tombstone`. Its pair is its creator and the other principal it invited, whether or not that principal has joined yet or has left.
2. Before a server creates a `direct` conversation, it MUST look for a live `direct` conversation with the same pair among the conversations it hosts and those it holds a copy of. If there is one, the server uses it instead: an accepted knock names it as `conversation` in the knock status ([08](08-access-control.md#3-knock)), and a member of the pair that left is invited again.
3. When a server holds two or more live `direct` conversations with the same pair, for example because both servers accepted a knock at the same time or because they were made before draft 5, they merge into one. The survivor is the one whose `hail.conversation.create` has the smallest `originTs`; on equal times, the smaller conversation ID compared as bytes.
4. The host of each other conversation MUST post `hail.conversation.tombstone` with the survivor as `successor` and `reason` set to `"merged"` as soon as it holds both, sent by the creator of the conversation. While a task in that conversation is not in a terminal state, the host waits until it is.
5. A merged conversation takes no more events: its host refuses every event after the merge tombstone with `HAIL_FORBIDDEN`, and the sender continues in `successor`. The host keeps serving `GET conversations/{id}/events` and `state` for it.
6. A server that receives a merge tombstone keeps the signed events as they are: they keep their conversation ID and are not sequenced again. It SHOULD show their history as part of the survivor, MAY drop its own copy once that history is shown there, and MUST answer `GET knock/{knockId}` for a knock that named the merged conversation with the survivor as `conversation`.

## 2. Envelope

<!-- schema: event; vector: events.json/cases/0/finalEvent -->
```json
{
  "type": "hail.task.request",
  "conversation": "!~01M95SJ22CCRV4T91Z5ACM02MZ:example.com",
  "sender": "@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax",
  "onBehalfOf": "@~01M944VQ00FBNPSWBTF0N3719S:ara.ax",
  "originTs": 1796709605000,
  "chain": {
    "hops": 1,
    "root": "@~01M944VQ00FBNPSWBTF0N3719S:ara.ax",
    "via": [
      "@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax"
    ]
  },
  "content": {
    "taskId": "^~01M92E30D471SPZKEVYG9RTJK3:ara.ax",
    "skill": "schedule.find-time",
    "input": [
      {
        "text": "다음 주에 30분 회의를 잡고 싶어요. 화요일이나 수요일 오후가 좋아요.",
        "mediaType": "text/plain"
      }
    ],
    "budget": {
      "maxTurns": 10,
      "maxCost": {
        "amount": "0.50",
        "currency": "USD"
      },
      "deadlineTs": 1796796000000
    }
  },
  "unsigned": {
    "ageMs": 120
  },
  "hashes": {
    "sha256": "OiRjfKF0DCFyEStB2q_sN7YuR1qje1Rn66CwkDFhY2I"
  },
  "signatures": {
    "origin": {
      "server": "ara.ax",
      "keyId": "ed25519:2026a",
      "sig": "Z2rNc40n6r-dDRkPShJb4YKXOK_5sayhhUgPFCSSmuQGR9vFe0127QvqqB9q34lGhv8RVtIARdRpTjgs8XULCQ"
    },
    "host": {
      "server": "example.com",
      "keyId": "ed25519:2026a",
      "sig": "vn0GnTUjpMRdDK3h3IjTUaZgf7CTnBQizRsbFfJ7iDsRY_JWNLKrPfmg4lKeavo1m4c_v8Lf2Bv--aw6LWe8BQ"
    }
  },
  "depth": 3,
  "eventId": "$qaWQsZO5cFR_t1SmYjhH7u4EnqlpfwB5aoHI3OY-JSs"
}
```

The block above is replaced from `vectors/events.json` by `scripts/sync-docs.mjs`, so the values are real.

| Field | Required | Meaning |
|---|---|---|
| `type` | Yes | Event type ([03](03-namespaces.md)). |
| `conversation` | Yes | Conversation ID. |
| `sender` | Yes | Principal ID of the sender. Its server name MUST equal the origin server. |
| `onBehalfOf` | If the sender is an agent | Principal ID of the person the agent acts for. It MUST be the sender's owner. Servers MUST reject an agent event without it, or with any other principal, with `HAIL_BAD_EVENT`. |
| `originTs` | Yes | Time of creation at the origin, milliseconds. |
| `depth` | After sequencing | Position in the conversation, assigned by the host: 0 for `hail.conversation.create`, then 1, 2, 3 with no gaps. |
| `content` | Yes | Type specific content, see Section 4. |
| `chain` | If the event was caused by delegation | `root` is the principal who started the work, `via` lists the agents it passed through in order, `hops` equals the length of `via` ([08](08-access-control.md#6-chains-budgets-and-rates)). |
| `hashes.sha256` | Yes | Content hash, Section 5. |
| `signatures` | Yes | `origin` and, after sequencing, `host`. Each is `{server, keyId, sig}`. |
| `eventId` | After sequencing | Section 5. |
| `unsigned` | No | Data added in transit (for example `ageMs`). Not hashed, not signed, and receivers MUST NOT trust it. |

Unknown top level fields MUST be kept and are covered by the content hash, but are removed by redaction.

## 3. Event types

### 3.1 Persistent events

| Type | Content | Who may send |
|---|---|---|
| `hail.conversation.create` | `version` ("1"), `kind`, `creator`, optional `predecessor` `{conversation, eventId}` | Creator, at depth 0 |
| `hail.conversation.config` | Any of `name`, `topic`, `joinRule` (`invite`, `knock`, `open`), `historyVisibility` (`joined`, `shared`) | Creator and principals it promoted |
| `hail.conversation.tombstone` | `successor` conversation ID, optional `reason` | Creator, or the host operator |
| `hail.member` | `membership` (`invite`, `join`, `leave`, `remove`), `principal`, optional `reason` | `invite` and `remove`: members allowed by config; `join`: the invited principal; `leave`: the principal itself |
| `hail.message` | `parts` (A2A Parts), optional `replyTo` event ID, optional `taskId` | Members |
| `hail.task.request` | `taskId`, `skill`, `input` (Parts), `performer` (optional only in `direct` conversations), optional `grantId`, optional `budget` | Members ([07](07-tasks.md)) |
| `hail.task.status` | `taskId`, `state`, `reason` (only for auth required), optional `message` | Performer of the task |
| `hail.task.artifact` | `taskId`, `artifact` (A2A Artifact), optional `append`, `lastChunk` | Performer |
| `hail.task.cancel` | `taskId`, optional `reason` | Requester, or the owner of either side |
| `hail.redaction` | `redacts` event ID, optional `reason` | Sender of the redacted event, or the creator |

The JSON Schema for each content type is in `schemas/v1/content/`.

### 3.2 Ephemeral signals

| Type | Content |
|---|---|
| `hail.receipt` | `eventId` read and `ts` |
| `hail.typing` | `typing` boolean, `timeoutMs` at most 30000 |
| `hail.task.progress` | `taskId`, optional `text` and `percent` |

Ephemeral signals have `type`, `conversation`, `sender` and `content` only. They are not stored, have no depth and no signatures of their own: the signed transaction that carries them authenticates them. Servers MAY drop them under load.

## 4. Sending and ordering

1. A participant server builds the event, computes `hashes.sha256`, adds `signatures.origin` and sends it to the host with `PUT send/{txnId}`. It sends to the host only, never directly to other participants.
2. The host runs access control ([08](08-access-control.md)), assigns the next `depth`, signs as host, computes `eventId`, stores the event and answers with the `eventId` (or an error) per event.
3. The host sends the sequenced event to every participant server, including the origin, with its own `send` transactions.
4. Participants accept an event only if both signatures verify and its depth is the next one they expect. If they see a gap, they fill it with `GET conversations/{id}/events?from=<first missing depth>` before applying later events.

Delivery is at least once:

- `txnId` is chosen by the sender and is unique per sender and destination. A receiver that sees the same `txnId` again MUST return the stored result without processing the body again.
- Receivers MUST drop events whose `eventId` they already have.
- A sender retries failed transactions with exponential backoff (for example 1, 2, 4, 8 seconds and so on, with jitter) for at most 24 hours. After that the events are marked failed and the owner is told.

Until the host answers, the origin shows a proposed event as pending and knows it by its `hashes.sha256`, which sequencing does not change. The transaction result settles each event. An `eventId` means the host sequenced it, and the sequenced copy will arrive under that ID. An `error` means the host refused it: the origin shows the event as failed with that error code and MUST NOT send it again unchanged. While the transaction as a whole fails with transient errors, its events stay pending; when the 24 hours run out they are failed as well. The transaction result is the only report the host gives on a proposed event.

If the host is unreachable, the conversation is read only for everyone else. Participants keep their copy. To move on, a member creates a new conversation whose `hail.conversation.create` names the old one as `predecessor`, and when the old host returns, the creator of the old conversation SHOULD post `hail.conversation.tombstone` with the `successor`. Clients follow tombstones to the successor.

## 5. Hashes, signatures and the event ID

The three values protect different things so that redaction can remove content without breaking anything.

| Value | Input | Purpose |
|---|---|---|
| `hashes.sha256` | JCS of the full event without `signatures`, `unsigned`, `eventId`, `hashes` and `depth` | Proves the content a redacted event used to have |
| `signatures.origin.sig` | JCS of the redacted event without `signatures`, `eventId` and `depth` | Origin server vouches for it |
| `signatures.host.sig` | JCS of the redacted event without `signatures` and `eventId` (with `depth`) | Host vouches for its place |
| `eventId` | `"$"` + base64url(SHA-256(the host signing input)) | Stable name of the event |

The redacted event keeps these top level fields: `type`, `conversation`, `sender`, `onBehalfOf`, `originTs`, `depth`, `chain`, `hashes`, `eventId`, `signatures`, `content`. Inside `content` it keeps only:

| Type | Content kept |
|---|---|
| `hail.conversation.create` | `version`, `kind`, `creator` |
| `hail.conversation.config` | `joinRule`, `historyVisibility` |
| `hail.conversation.tombstone` | `successor` |
| `hail.member` | `membership`, `principal` |
| `hail.task.request` | `taskId`, `skill`, `performer` |
| `hail.task.status` | `taskId`, `state` |
| `hail.task.artifact`, `hail.task.cancel` | `taskId` |
| `hail.redaction` | `redacts` |
| Any other type | Nothing |

Because both signatures and the event ID are computed over the redacted form, a redacted event still verifies and keeps its ID. The test vectors in `vectors/events.json` show every intermediate string.

## 6. Redaction

`hail.redaction` asks every server to replace the target event's content with its redacted form. Servers MUST apply it to their stored copy and MUST serve only the redacted form afterwards. A redaction cannot be undone. The content hash stays, so a holder of the original content can still prove what it was, but servers MUST NOT keep the original content once the redaction is applied.

## 7. Version of a conversation

`hail.conversation.create` carries `version`. Version `"1"` means the rules in this document. A server MUST NOT join a conversation whose version it does not know and answers `HAIL_UNKNOWN_VERSION`. New rule sets get a new version through a HIP.

## 8. Files

Files are not sent inside events. The origin stores the file, and a Part points to it:

```json
{
  "url": "hail://example.com/media/~01M99JB59QX3PGS193SRMVA0WR",
  "mediaType": "text/calendar",
  "filename": "slots.ics",
  "metadata": {
    "https://hailprotocol.org/ext/v1": {
      "sha256": "n4bQgYhMfWWaL-qgxVrQFaO_TxsrC4Is0V1sFbDwCgg",
      "size": 812
    }
  }
}
```

`sha256` (base64url) and `size` (bytes) are REQUIRED. A receiver fetches the file with `GET media/{server}/{mediaId}` using a signed request, and MUST discard it if the hash or size differ. The media server MUST only serve a file to a server that may read the event that shared it, by the rule of `GET conversations/{id}/events` ([09](09-federation-api.md#3-events-and-state)): the server has, or had, a member in that conversation, and `historyVisibility` lets it see that event. A server whose members have all left keeps access to the files it could see before, just as it keeps its copy of the events. Once the sharing event is redacted, the media server MUST stop serving the file to other servers.
