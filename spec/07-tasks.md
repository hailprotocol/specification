# 07. Tasks

A task is an A2A v1.0 task that lives inside a Hail conversation. Hail does not invent a new task model: the states, Parts and Artifacts are A2A's. What Hail adds is the record of the task in the shared, signed conversation history, and the access checks around it.

## 1. Life of a task

```text
requester agent            conversation host            performer agent
      | hail.task.request  ------>  checks grant  ------>  A2A SendMessage
      |                                                     |
      |  <------  hail.task.status TASK_STATE_WORKING  -----|
      |  <------  hail.task.progress (ephemeral)  ----------|
      |  <------  hail.task.artifact  ----------------------|
      |  <------  hail.task.status TASK_STATE_COMPLETED  ---|
```

1. The requester sends `hail.task.request` with a new `taskId`, the `performer` it asks (Section 5), the A2A skill ID it wants, the input Parts and optionally a `grantId` and a `budget`.
2. The performer's homeserver runs access control ([08](08-access-control.md)). If it passes, it hands the request to the agent, usually as an A2A `SendMessage` through the local entry point ([10](10-a2a-binding.md)).
3. The performer reports progress with `hail.task.status`, streams optional `hail.task.progress` signals and delivers results with `hail.task.artifact`.
4. The requester, or the owner of either side, may send `hail.task.cancel`.

## 2. States

The value of `state` in `hail.task.status` is an A2A v1.0 `TaskState` name, copied verbatim from the A2A specification Section 4.1.3:

| `state` | Terminal | Meaning in A2A v1.0 |
|---|---|---|
| `TASK_STATE_SUBMITTED` | No | Submitted and acknowledged |
| `TASK_STATE_WORKING` | No | Being processed |
| `TASK_STATE_INPUT_REQUIRED` | No (interrupted) | The agent needs more input from the requester |
| `TASK_STATE_AUTH_REQUIRED` | No (interrupted) | Authentication or approval is needed |
| `TASK_STATE_COMPLETED` | Yes | Finished successfully |
| `TASK_STATE_FAILED` | Yes | Finished with an error |
| `TASK_STATE_CANCELED` | Yes | Canceled before completion |
| `TASK_STATE_REJECTED` | Yes | The agent declined to perform the task |

`TASK_STATE_UNSPECIFIED` exists in A2A as a protobuf default and MUST NOT appear in Hail events. Older lower case names from A2A 0.3 (`working`, `input-required` and so on) are not valid in Hail.

### 2.1 Why authorization is required

When the state is `TASK_STATE_AUTH_REQUIRED`, `reason` is REQUIRED and is one of:

| `reason` | Meaning | What unblocks it |
|---|---|---|
| `ownerApproval` | The grant scope has `approval: ask`, and the owner has not answered yet | The owner approves in the inbox; the performer then sends `TASK_STATE_WORKING`. The wait is bounded (Section 4, rule 6) |
| `grantMissing` | No grant covers the skill or resource the task needs | A knock and a new grant |
| `budget` | The task would go past its budget or the grant constraints | The requester raises the budget or the owner raises the limit |

For every other state `reason` MUST be absent.

<!-- schema: content/hail.task.status -->
```json
{
  "taskId": "^~01M92E30D471SPZKEVYG9RTJK3:ara.ax",
  "state": "TASK_STATE_AUTH_REQUIRED",
  "reason": "ownerApproval",
  "message": [
    { "text": "The owner needs to approve holding a calendar slot.", "mediaType": "text/plain" }
  ]
}
```

## 3. Budget

`budget` in `hail.task.request` is the requester's limit:

| Field | Meaning |
|---|---|
| `maxTurns` | Most automatic turns the task may take, 1 to 30 |
| `maxCost` | `{amount, currency}`, amount as a decimal string, currency as ISO 4217 |
| `deadlineTs` | After this time the performer SHOULD stop and report `TASK_STATE_FAILED` |

The effective limit is the smaller of the requester's budget and the grant constraints ([08](08-access-control.md#5-grants)). Each side pays its own costs; Hail does not transfer money. Exceeding the budget results in `TASK_STATE_AUTH_REQUIRED` with `reason: budget`, or in `HAIL_BUDGET_EXCEEDED` if the request is refused outright.

## 4. Rules

1. The `taskId` is minted by the requester's homeserver and is unique.
2. Only the performer sends `hail.task.status` and `hail.task.artifact` for a task. The host MUST reject them from anyone else with `HAIL_FORBIDDEN`.
3. After a terminal state, further status or artifact events for the same task MUST be rejected with `HAIL_BAD_EVENT`.
4. When a grant is revoked, the performer's server MUST cancel every running task that relied on it and send `TASK_STATE_CANCELED`.
5. Large results SHOULD be files ([06](06-conversations.md#8-files)), not inline Parts.
6. A task that waits in `TASK_STATE_AUTH_REQUIRED` with `reason: ownerApproval` ends when the owner answers or when the wait runs out. If the owner declines, the performer sends `TASK_STATE_REJECTED`. If the owner has not answered by the request's `budget.deadlineTs`, or 7 days after the task started waiting when the request sets no deadline, the performer's server MUST end the task with `TASK_STATE_FAILED`. The requester MAY cancel earlier with `hail.task.cancel`.

## 5. Performer

`performer` in `hail.task.request` is the principal ID of the agent asked to do the task.

1. In `group` and `task` conversations `performer` is REQUIRED. In a `direct` conversation it MAY be left out, and the performer is then the other member. Senders SHOULD always set it.
2. The performer MUST be a joined member of the conversation and MUST NOT be the sender. The host MUST reject a request that breaks this, or that leaves `performer` out where it is required, with `HAIL_BAD_EVENT`.
3. Steps 4 and 6 of access control ([08](08-access-control.md#1-order-of-checks)) are checked for the performer: its contact policy, and the grants issued for it.
4. `performer` survives redaction ([06](06-conversations.md#5-hashes-signatures-and-the-event-id)), so the rule that only the performer reports on a task can still be checked after the input is gone.
