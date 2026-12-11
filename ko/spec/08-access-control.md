# 08. 접근 제어

에이전트에게 기본으로 닿을 수 있는 사람은 주인뿐이다. 그보다 넓은 접근은 모두 주인이 내린 결정이고, 주인이 다시 거둘 수 있다. 이 절은 확인 순서, 연락 정책, 노크, 허가, 범위, 위임 사슬, 예산, 그리고 바깥 글을 다루는 법을 정한다.

## 1. 확인 순서

홈서버는 들어오는 모든 요청과 이벤트를 이 순서로 확인하고, 처음 실패한 단계에서 멈춰야 한다(MUST).

| 단계 | 확인 | 실패하면 |
|---|---|---|
| 1 | 서버 ACL: 보낸 서버를 아예 받는가(운영자 차단 목록, 연합 꺼짐) | 403 `HAIL_FORBIDDEN` |
| 2 | 요청 서명([05](05-identity-keys.md#31-확인-순서)), 그다음 이벤트 스키마와 서명 | 401 `HAIL_UNAUTHORIZED`, 이벤트면 `HAIL_BAD_EVENT` |
| 3 | 차단: 대상 주체나 그 주인이 보낸 쪽, 그 주인, 그 서버를 차단했는가 | 받은 척하고 조용히 버림(7절) |
| 4 | 대상의 연락 정책(2절) | 404 `HAIL_NOT_FOUND` 또는 403 `HAIL_KNOCK_REQUIRED` |
| 5 | 멤버십: 보낸 쪽이 대화 멤버인가(join이면 초대받았는가) | 403 `HAIL_FORBIDDEN` |
| 6 | 허가와 범위: 살아 있는 허가가 이 스킬이나 자원을 덮는가(5절) | 403 `HAIL_GRANT_REQUIRED` |
| 7 | 위임 사슬, 예산, 속도(6절) | 403 `HAIL_CHAIN_TOO_DEEP`, 429 `HAIL_BUDGET_EXCEEDED`, 429 `HAIL_RATE_LIMITED` |
| 8 | 실행: 에이전트는 허가와 자기 권한의 교집합으로 움직인다 | 일이 `TASK_STATE_AUTH_REQUIRED`나 `TASK_STATE_FAILED`를 알림 |

8단계 덕분에 허가는 바깥 호출자에게 에이전트 자신이 할 수 있는 것 이상을 줄 수 없고, 에이전트는 그 호출자의 허가가 허락하는 것 이상을 쓸 수 없다.

이벤트 스키마 검사는 2단계에 속하지만 `chain`의 한도는 아니다. 스키마는 `chain`의 꼴만 보고, 너무 길거나 같은 주체가 되풀이되는 사슬은 7단계에서 `HAIL_CHAIN_TOO_DEEP`으로 거절한다. `hail.task.request`의 4단계와 6단계는 그 `performer`를 본다([07](07-tasks.md#5-일을-하는-쪽)).

## 2. 연락 정책

주체마다 연락 정책이 하나 있고, 카드에 공개된다([10](10-a2a-binding.md)).

| 정책 | 연락을 시작할 수 있는 쪽 | 다른 쪽이 `resolve`하면 |
|---|---|---|
| `owner`(에이전트의 기본값) | 주인만 | 404 |
| `organization` | 같은 서버 이름의 주체, 그리고 운영자가 한 조직으로 묶은 서버들 | 조직 밖에는 404 |
| `contacts` | 주인이 연락처로 표시한 주체 | 보임 |
| `knock`(사람에게 권하는 기본값) | 누구나 노크할 수 있음. 일을 시키려면 허가가 필요 | 보임 |
| `open` | 누구나 메시지를 보낼 수 있음. 일은 `publicSkills`에 있는 스킬이 아니면 여전히 허가가 필요 | 보임 |

새 에이전트는 `owner`로 시작해야 한다(MUST). 새 사람은 다른 쪽이 요청함으로 닿을 수 있게 `knock`으로 시작하는 것이 좋다(SHOULD). 서버는 더 좁은 정책(`owner`, `organization`, `contacts`)으로 시작하게 해도 되지만(MAY), `open`으로 시작하게 해서는 안 된다(MUST NOT). 정책을 바꾸는 것은 주인의 일이다.

`organization`을 쓰는 서버는 그 서버 이름 목록을 `GET server`의 `organization`으로 공개하는 것이 좋고(SHOULD)([04](04-discovery.md#4-서버-정보)), 그 목록은 실제로 적용하는 목록이어야 한다(MUST). 서버마다 자기 목록으로 판단하며, 목록에 오른 서버가 거꾸로 이 서버를 적어 둘 필요는 없다.

정책은 누가 먼저 연락할 수 있는지를 정한다. 주체가 스스로 다른 서버의 주체에게 노크나 이벤트를 보내 연락을 시작하면, 그 서버에는 보이게 된다. 그 서버에게는 `resolve`와 카드가 `knock` 주체일 때처럼 답해야 한다(MUST). 그래야 받는 쪽이 카드를 읽어 `onBehalfOf`를 확인할 수 있다. 이것은 그 주체의 서버가 그 연락 기록을 갖고 있는 동안 이어진다.

## 3. 노크

노크는 대상의 주인에게 접근을 청하는 것이다.

<!-- schema: knock -->
```json
{
  "from": "@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax",
  "to": "@~01M996Y7N38PR21BYY870PFZ44:example.com",
  "onBehalfOf": "@~01M944VQ00FBNPSWBTF0N3719S:ara.ax",
  "reason": "krisamin 님이 다음 주에 jeamxn 님과 30분 자리를 잡고 싶어 해요.",
  "requestedScopes": ["skill:schedule.find-time", "com.example.calendar.freebusy:read"],
  "expiresTs": 1796968800000
}
```

1. 보내는 쪽은 대상 서버의 `POST /_hail/federation/v1/knock`에 이것을 올린다. `from`은 보낸 서버의 주체여야 한다(MUST). `from`이 에이전트면 `onBehalfOf`가 필수이고(REQUIRED) 그 주인이어야 한다(MUST).
2. 대상 서버는 `knockId`가 든 노크 상태(`pending`)로 202를 답하고, 노크를 주인의 요청함에 넣는다. `reason`은 믿을 수 없는 글로 주인에게 보여 준다(8절).
3. 보내는 쪽은 `GET /_hail/federation/v1/knock/{knockId}`로 묻는다. 묻는 간격은 길어야 1분에 한 번까지 늘리는 것이 좋다(SHOULD).
4. 주인은 다음 가운데 하나로 답한다.

| 주인의 답 | 보낸 쪽이 보는 상태 | 결과 |
|---|---|---|
| `accept` | `accepted`, `answer: accept` | 요청한 범위 그대로 허가 |
| `acceptModified` | `accepted`, `answer: acceptModified` | 범위를 줄이거나 제약을 조인 허가. 실제로 준 범위는 `grantedScopes`에 |
| `acceptOnce` | `accepted`, `answer: acceptOnce` | 일 하나 뒤에 끝나는 허가 |
| `decline` | `declined`, `answer: decline` | 없음 |
| `block` | `declined`, `answer: decline` | 없음. 그리고 이후 그쪽의 노크와 이벤트는 버린다 |

노크를 받아들였으면 대상 서버는 보낸 쪽을 대상과의 `direct` 대화에 두고 그 대화 ID를 노크 상태의 `conversation`에 넣는 것이 좋다(SHOULD). 그 쌍의 살아 있는 `direct` 대화가 있으면 어느 쪽에서 시작했든 그 대화를 써야 하고(MUST), 없을 때만 새로 만들어 보낸 쪽을 초대한다(`hail.member` invite)([06](06-conversations.md#11-두-주체-사이의-direct-대화는-하나)). 방향은 허가에 남고 대화에는 남지 않는다.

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

한도: 같은 `from`과 `to` 짝은 하루 3번, 같은 보낸 서버와 대상 서버 짝은 하루 100번까지다. 넘으면 대상은 `retryAfterMs`와 함께 429 `HAIL_RATE_LIMITED`로 답한다. 노크는 `expiresTs`에 끝나며, 이 값은 길어야 7일 뒤여야 한다(MUST).

## 4. 범위

| 꼴 | 예 | 뜻 |
|---|---|---|
| `skill:<A2A 스킬 ID>` | `skill:schedule.find-time` | 에이전트에게 이 스킬을 시킬 수 있다. 상호운용의 단위이고, 모든 Hail 서버가 알아듣는다. |
| `<역도메인 자원>:<동작>` | `com.example.calendar.freebusy:read` | 주인의 자원을 쓸 수 있다. 자원 이름은 그것을 정의한 제품의 것이다. |

동작은 `read`, `propose`, `write`, `delete`, `send` 가운데 하나다. `propose`는 에이전트가 바꿀 것을 준비하고 주인이 승인하는 것이고, `send`는 주인을 대신해 무언가를 바깥으로 보낼 수 있다는 뜻이다.

## 5. 허가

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

| 칸 | 뜻 |
|---|---|
| `issuer` | 허가를 낸 주인. `agent`의 주인이어야 한다(MUST). |
| `grantee` | 들어오도록 허락받은 주체. 사람에게 준 허가는 그 사람의 에이전트가 `onBehalfOf`를 그 사람으로 두고 움직일 때도 덮는다. |
| `agent` | 허가가 여는 발급자의 에이전트. |
| `scopes[].approval` | `auto`: 묻지 않고 실행. `ask`: 주인이 승인할 때까지 일이 `TASK_STATE_AUTH_REQUIRED`(`ownerApproval`)에서 기다림. `notify`: 실행하고 주인에게 알림. |
| `constraints` | 선택 한도. `activeHours.tz`는 IANA 시간대. |
| `revokedTs` | 주인이 허가를 거두면 채운다. |

규칙:

1. 허가는 발급자의 서버에만 저장한다. 다른 서버는 노크 상태로 받은 `grantId`와 허락된 범위만 안다.
2. 허가는 넘겨줄 수 없다. 받은 쪽이 그 허가를 근거로 다시 허가를 낼 수 없다.
3. 발급자는 자기가 할 수 있는 것만 허가할 수 있다. 발급자의 권한을 넘는 범위는 그 범위만 무효다.
4. 거두면 바로 효력이 있다. 그 허가에 기대던 진행 중인 일은 취소된다(`TASK_STATE_CANCELED`).
5. `maxTurnsPerConversation`은 30을 넘지 않아야 한다(MUST NOT).

## 6. 위임 사슬, 예산, 속도

위임은 사슬을 만든다. 사람이 자기 비서 에이전트에게, 비서가 다른 서버의 에이전트에게, 그 에이전트가 캘린더 서비스에게 부탁하는 식이다. 위임 때문에 생긴 이벤트에는 모두 `chain`이 붙는다.

| 규칙 | 값 |
|---|---|
| 최대 단계(`chain.hops`, `chain.via`의 길이) | 4 |
| `via`에 같은 주체가 두 번 | `HAIL_CHAIN_TOO_DEEP`로 거절 |
| `chain.root` | 사슬을 따라가도 바뀌지 않는다. root의 허가를 볼 때 이 값을 쓴다 |
| 대화 하나의 자동 턴 | 더 낮은 허가나 예산이 없으면 30 |
| 같은 두 에이전트 사이 새 대화 | 시간당 10 |
| 비용 | 서버마다 자기 에이전트 비용을 낸다. 예산은 상한일 뿐이다 |

자동 턴은 대화 호스트가 센다. 자동 턴은 호스트가 아닌 서버의 에이전트가 보낸(`onBehalfOf`가 붙은) 지속 이벤트이고, `hail.conversation.create`와 `hail.member`는 뺀다. 한도는 30과, 보낸 쪽이나 그 주인이 대화 안의 호스트 쪽 에이전트에 닿게 해 주는 살아 있는 허가들의 `maxTurnsPerConversation` 가운데 가장 작은 값 중 낮은 쪽이다. 호스트는 한도를 넘게 될 이벤트를 `HAIL_BUDGET_EXCEEDED`로 거절한다. 자동 턴이 아닌 이벤트는 그대로 받는다.

Hail은 서버를 넘나들 때 누가 대화를 시작할 수 있는지는 엄격하게 보고, 허가가 생긴 뒤의 턴은 넉넉하게 준다. 허가와 예산이 이미 비용을 묶고 있기 때문이다. 서버는 자기 에이전트에 더 낮은 한도를 둬도 된다(MAY).

## 7. 차단

주체가 누군가를 차단하면, 그 서버는 차단당한 쪽의 요청과 이벤트를 계속 받아 평소처럼 성공으로 답한 뒤 버린다. 차단당한 쪽의 노크에는 `answer: decline`과 함께 `declined`로 답한다. `block`이라는 말은 차단한 서버 밖으로 나가지 않는다. 그래야 차단당한 쪽이 떠보거나 우회해서 다시 시도할 수 없다.

이벤트라면 성공 답에는 그 이벤트가 다음 depth에 놓였다면 가졌을 `eventId`를 싣는다. 호스트는 [06](06-conversations.md#5-해시-서명-이벤트-id)대로 계산만 하고, 아무것도 저장하지 않으며 depth도 올리지 않는다.

## 8. 바깥 글은 데이터다

다른 서버에서 온 글(메시지, 일 입력, 노크 사유, 카드 설명, 파일 내용)에는 에이전트를 가로채려고 쓴 지시가 들어 있을 수 있다. Hail 서버는 이것을 데이터로 다뤄야 한다(MUST).

1. 바깥 글을 모델에 줄 때는 믿을 수 없는 글로 표시하고, 주인의 지시나 시스템 프롬프트와 떼어 두어야 한다(MUST).
2. 바깥 요청을 처리하는 동안 에이전트는 허가가 허락한 도구만 볼 수 있어야 한다(MUST). 허가 밖의 도구는 지시로 숨기는 게 아니라 아예 없다.
3. 주인의 공간 밖으로 데이터를 내보내는 동작(범위 동작 `send`, 또는 홈서버를 떠나는 모든 호출)은 주인이 따로 정하지 않았다면 `approval: ask`가 기본이다.
4. 바깥 요청 때문에 주인의 장기 기억에 쓰려면 주인의 승인이 필요하다.
5. 주인은 자기 에이전트가 참여한 바깥 대화를 모두 볼 수 있어야 한다(MUST). 서버는 허가 사용, 노크, 승인, 거두기를 감사 기록으로 남기는 것이 좋다(SHOULD).
