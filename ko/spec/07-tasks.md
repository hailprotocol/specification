# 07. 일

일은 Hail 대화 안에 사는 A2A v1.0 task다. Hail은 새 일 모델을 만들지 않는다. 상태, 파트, Artifact는 모두 A2A의 것이다. Hail이 더하는 것은 서명된 공유 대화 기록 안에 일을 남기는 것과, 그 둘레의 접근 확인이다.

## 1. 일의 흐름

```text
requester agent            conversation host            performer agent
      | hail.task.request  ------>  checks grant  ------>  A2A SendMessage
      |                                                     |
      |  <------  hail.task.status TASK_STATE_WORKING  -----|
      |  <------  hail.task.progress (ephemeral)  ----------|
      |  <------  hail.task.artifact  ----------------------|
      |  <------  hail.task.status TASK_STATE_COMPLETED  ---|
```

1. 요청하는 쪽이 새 `taskId`, 일을 맡길 `performer`(5절), 원하는 A2A 스킬 ID, 입력 파트, 그리고 선택으로 `grantId`와 `budget`을 담아 `hail.task.request`를 보낸다.
2. 일을 하는 쪽의 홈서버가 접근 제어([08](08-access-control.md))를 돌린다. 통과하면 요청을 에이전트에게 넘긴다. 보통은 로컬 입구([10](10-a2a-binding.md))를 거친 A2A `SendMessage`다.
3. 일을 하는 쪽은 `hail.task.status`로 상태를 알리고, 원하면 `hail.task.progress` 신호를 흘려보내고, 결과는 `hail.task.artifact`로 건넨다.
4. 요청한 쪽, 또는 양쪽의 주인은 `hail.task.cancel`을 보낼 수 있다.

## 2. 상태

`hail.task.status`의 `state` 값은 A2A v1.0 `TaskState` 이름이고, A2A 스펙 4.1.3절에서 표기 그대로 가져왔다.

| `state` | 끝 상태 | A2A v1.0에서의 뜻 |
|---|---|---|
| `TASK_STATE_SUBMITTED` | 아님 | 제출되고 접수됨 |
| `TASK_STATE_WORKING` | 아님 | 처리 중 |
| `TASK_STATE_INPUT_REQUIRED` | 아님(멈춤) | 에이전트가 요청한 쪽에게서 입력을 더 받아야 함 |
| `TASK_STATE_AUTH_REQUIRED` | 아님(멈춤) | 인증이나 승인이 필요함 |
| `TASK_STATE_COMPLETED` | 끝 | 잘 끝남 |
| `TASK_STATE_FAILED` | 끝 | 오류로 끝남 |
| `TASK_STATE_CANCELED` | 끝 | 끝나기 전에 취소됨 |
| `TASK_STATE_REJECTED` | 끝 | 에이전트가 일을 맡지 않기로 함 |

`TASK_STATE_UNSPECIFIED`는 A2A에 protobuf 기본값으로 있지만 Hail 이벤트에는 나오지 않아야 한다(MUST NOT). A2A 0.3의 옛 소문자 이름(`working`, `input-required` 등)은 Hail에서 쓸 수 없다.

### 2.1 승인이 필요한 까닭

상태가 `TASK_STATE_AUTH_REQUIRED`이면 `reason`이 필수이고(REQUIRED), 값은 다음 가운데 하나다.

| `reason` | 뜻 | 풀리는 방법 |
|---|---|---|
| `ownerApproval` | 허가 범위가 `approval: ask`인데 주인이 아직 답하지 않음 | 주인이 요청함에서 승인하면, 일을 하는 쪽이 `TASK_STATE_WORKING`을 보낸다. 기다림에는 끝이 있다(4절 규칙 6) |
| `grantMissing` | 일에 필요한 스킬이나 자원을 덮는 허가가 없음 | 노크와 새 허가 |
| `budget` | 일이 예산이나 허가 제약을 넘으려 함 | 요청한 쪽이 예산을 올리거나 주인이 한도를 올린다 |

다른 모든 상태에서는 `reason`이 없어야 한다(MUST).

<!-- schema: content/hail.task.status -->
```json
{
  "taskId": "^~01M92E30D471SPZKEVYG9RTJK3:ara.ax",
  "state": "TASK_STATE_AUTH_REQUIRED",
  "reason": "ownerApproval",
  "message": [
    { "text": "캘린더 자리를 잡아 두려면 주인의 승인이 필요해요.", "mediaType": "text/plain" }
  ]
}
```

## 3. 예산

`hail.task.request`의 `budget`은 요청한 쪽이 거는 한도다.

| 칸 | 뜻 |
|---|---|
| `maxTurns` | 일이 쓸 수 있는 자동 턴의 최대, 1~30 |
| `maxCost` | `{amount, currency}`. 금액은 십진 문자열, 통화는 ISO 4217 |
| `deadlineTs` | 이 시각이 지나면 일을 하는 쪽은 멈추고 `TASK_STATE_FAILED`를 알리는 것이 좋다(SHOULD) |

실제로 적용하는 한도는 요청한 쪽의 예산과 허가 제약([08](08-access-control.md#5-허가)) 가운데 작은 쪽이다. 비용은 각자 낸다. Hail은 돈을 옮기지 않는다. 예산을 넘으면 `reason: budget`과 함께 `TASK_STATE_AUTH_REQUIRED`가 되거나, 요청 자체를 거절할 때는 `HAIL_BUDGET_EXCEEDED`가 된다.

## 4. 규칙

1. `taskId`는 요청한 쪽의 홈서버가 만들고 유일하다.
2. 일 하나의 `hail.task.status`와 `hail.task.artifact`는 일을 하는 쪽만 보낸다. 다른 쪽이 보내면 호스트는 `HAIL_FORBIDDEN`으로 거절해야 한다(MUST).
3. 끝 상태 뒤에 같은 일의 상태나 결과 이벤트가 오면 `HAIL_BAD_EVENT`로 거절해야 한다(MUST).
4. 허가를 거두면, 일을 하는 쪽 서버는 그 허가에 기대던 진행 중인 일을 모두 취소하고 `TASK_STATE_CANCELED`를 보내야 한다(MUST).
5. 큰 결과는 인라인 파트가 아니라 파일([06](06-conversations.md#8-파일))로 보내는 것이 좋다(SHOULD).
6. `reason: ownerApproval`로 `TASK_STATE_AUTH_REQUIRED`에서 기다리는 일은 주인이 답하거나 기다림이 다하면 끝난다. 주인이 거절하면 일을 하는 쪽이 `TASK_STATE_REJECTED`를 보낸다. 요청의 `budget.deadlineTs`까지, 마감이 없으면 기다리기 시작하고 7일이 지나도록 주인이 답하지 않으면, 일을 하는 쪽 서버는 그 일을 `TASK_STATE_FAILED`로 끝내야 한다(MUST). 요청한 쪽은 그 전에 `hail.task.cancel`로 취소해도 된다(MAY).

## 5. 일을 하는 쪽

`hail.task.request`의 `performer`는 일을 맡기려는 에이전트의 주체 ID다.

1. `group`과 `task` 대화에서는 `performer`가 필수다(REQUIRED). `direct` 대화에서는 빼도 되고(MAY), 그때는 다른 한 멤버가 일을 하는 쪽이다. 보내는 쪽은 늘 채우는 것이 좋다(SHOULD).
2. 일을 하는 쪽은 대화에 들어와 있는 멤버여야 하고(MUST), 보낸 쪽 자신이면 안 된다(MUST NOT). 호스트는 이것을 어긴 요청, 그리고 필수인 곳에서 `performer`를 뺀 요청을 `HAIL_BAD_EVENT`로 거절해야 한다(MUST).
3. 접근 제어의 4단계와 6단계([08](08-access-control.md#1-확인-순서))는 일을 하는 쪽을 두고 본다. 그 연락 정책과, 그에게 쓰라고 발급된 허가다.
4. `performer`는 가림 뒤에도 남는다([06](06-conversations.md#5-해시-서명-이벤트-id)). 그래서 입력이 지워진 뒤에도 일을 하는 쪽만 일의 상태를 알린다는 규칙을 확인할 수 있다.
