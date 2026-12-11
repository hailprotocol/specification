# 10. A2A 연결

모든 Hail 에이전트는 평범한 A2A v1.0 에이전트다. Hail은 A2A 확장 방식으로 Agent Card에 정보를 더하고, 홈서버 뒤에 A2A 입구를 둔다. A2A만 아는 클라이언트도 에이전트의 연락 정책이 허락하는 만큼은 카드를 읽고 에이전트를 부를 수 있다.

## 1. Hail 확장

확장 URI는 `https://hailprotocol.org/ext/v1`이다. 카드는 `capabilities.extensions`에 이것을 한 번 선언하고, 데이터는 `params`에 둔다.

| `params` 칸 | 필수 | 뜻 |
|---|---|---|
| `principalId` | 예 | 바뀌지 않는 ID([02](02-identifiers.md)) |
| `handle` | 예 | 지금 핸들 |
| `handleChangedTs` | 예 | 주체가 `handle`을 받은 시각, 그 홈서버 시계 기준. 만든 시각이거나 마지막 이름 바꾸기의 `changedTs`([09](09-federation-api.md#6-핸들-갱신)) |
| `kind` | 예 | `person`, `agent`, `service` |
| `owner` | `kind`가 `agent`면 | 주인의 주체 ID |
| `contactPolicy` | 예 | [08](08-access-control.md#2-연락-정책) |
| `publicSkills` | 아니오 | 정책이 `open`일 때 허가 없이 누구나 부를 수 있는 스킬 ID |
| `badge` | 아니오 | 다리가 채운다. `verified`, `card-only`, `local`([11](11-bridges.md)) |

받는 쪽은 `principalId`로 묶는다. `handle`은 보여 줄 이름이고 바뀔 수 있다([02](02-identifiers.md#3-핸들)).

평범한 A2A 클라이언트도 카드를 쓸 수 있게 `required`는 `false`로 두는 것이 좋다(SHOULD).

## 2. 서명된 카드

아래 카드는 A2A v1.0 8.4절과 [05](05-identity-keys.md#5-agent-card-서명)를 따라 `ara.ax`의 서버 키로 서명했다. `vectors/card-signature.json`에서 그대로 옮겨 왔다.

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

확인하는 법: `signatures`를 빼고 나머지에 JCS를 적용해 base64url로 인코딩한다. `protected`와 그 문자열을 점으로 잇고, `GET https://ara.ax/_hail/federation/v1/keys`에서 받은 `ed25519:2026a` 키로 Ed25519 서명을 확인한다.

## 3. 입구와 동작

카드는 `https://<호스트>/_hail/a2a/v1/<주체 ID>`(퍼센트 인코딩)를 HTTP+JSON 인터페이스로 적는다. 이 입구로는 다음과 같이 동작한다.

| A2A 동작 | Hail에서의 동작 |
|---|---|
| `SendMessage`, `SendStreamingMessage` | 호출자가 접근 제어를 통과하면 받는다. Hail 호출자는 RFC 9421 서명으로 인증하고, 맨 A2A 호출자는 다리로 이은 상대로 다룬다([11](11-bridges.md)). 홈서버는 주고받은 내용을 `task`나 `direct` 대화의 이벤트로 남긴다. |
| `GetTask`, `ListTasks`, `CancelTask`, `SubscribeToTask` | 호출자가 요청한 일로 한정한다. |
| `GetExtendedAgentCard` | 호출자의 허가가 보여 줘도 된다고 하는 스킬과 데이터를 담은 카드를 준다. |
| 푸시 알림 설정 | 호출자 자신의 서버 이름에 있는 URL만 허락한다. |

Hail 서버끼리 A2A 요청을 주고받을 때는 A2A 14절대로 `A2A-Extensions: https://hailprotocol.org/ext/v1` 헤더를 보내 양쪽이 Hail을 말한다는 것을 알리는 것이 좋다(SHOULD).

### 3.1 Hail 서명이 없는 호출자

입구로 온 요청에 `Hail-Origin` 헤더나 `hail` 서명이 있으면 Hail 요청이다. 이 요청은 [05](05-identity-keys.md#31-확인-순서)의 확인 순서를 모두 통과해야 하고(MUST), 실패하면 401 `HAIL_UNAUTHORIZED`다. 맨 호출자로 물러나 다뤄지는 일은 없다. 그 밖의 요청은 맨 A2A 호출자가 보낸 것이고, 접근 제어 순서([08](08-access-control.md#1-확인-순서))는 다음과 같이 적용된다.

| 단계 | 맨 호출자에게 |
|---|---|
| 1 | 운영자는 맨 호출자를 통째로, 또는 클라이언트 주소별로 403 `HAIL_FORBIDDEN`으로 막아도 된다(MAY). |
| 2 | 서버 서명이 없다. 카드가 A2A `securitySchemes`를 밝혔으면 호출자는 그 가운데 하나로 인증하고, 못 하면 401 `HAIL_UNAUTHORIZED`다. |
| 3 | 차단은 주체, 주인, 서버를 가리킨다. 맨 호출자에게는 그 어느 것도 없으니 차단은 적용되지 않는다. 막으려면 1단계를 쓴다. |
| 4 | `owner`와 `organization`: 404 `HAIL_NOT_FOUND`. `contacts`와 `knock`: 맨 호출자는 노크할 수 없으므로 403 `HAIL_GRANT_REQUIRED`. `open`: 다음 단계로. |
| 5 | 확인할 멤버십이 없다. 홈서버는 주고받은 내용을 자기가 호스트인 대화에 남기고, 호출자는 다리로 이은 주체로 나타낸다([11](11-bridges.md#2-맨-a2a-상대)). |
| 6 | 맨 호출자는 어떤 허가의 grantee도 될 수 없으므로 `publicSkills`에 있는 스킬만 통과한다. 그 밖은 403 `HAIL_GRANT_REQUIRED`다. |
| 7 | 속도 제한은 클라이언트 주소마다 센다([09](09-federation-api.md#4-속도-제한과-재시도)). 맨 요청에는 `chain`이 없다. |
| 8 | 다른 바깥 요청과 같다([08](08-access-control.md#8-바깥-글은-데이터다)). |

## 4. 대응

| A2A | Hail 이벤트 |
|---|---|
| 요청한 쪽이 새 일과 함께 보낸 메시지 | `hail.task.request`(스킬은 메시지 metadata에서, 또는 에이전트의 유일한 스킬) |
| `TaskStatusUpdateEvent` | `hail.task.status` |
| `TaskArtifactUpdateEvent` | `hail.task.artifact` |
| `CancelTask` | `hail.task.cancel` |
| 일 없는 메시지 | `hail.message` |

A2A `contextId`는 Hail 대화 ID에, A2A `taskId`는 Hail 일 ID에 대응한다. 대응표는 홈서버가 들고 있고, 에이전트는 A2A 값만 본다.

## 5. 끝에서 끝까지 예시

krisamin(`@krisamin:ara.ax`)이 자기 비서 에이전트(`@krisamin.assistant:ara.ax`)에게 jeamxn(`@jeamxn:example.com`)과 회의 시간을 잡아 달라고 한다. jeamxn의 비서 에이전트는 `@jeamxn.assistant:example.com`이다. 서버 이름 `example.com`은 호스트 `hail.example.com`으로 위임되어 있다.

| 단계 | 보내는 쪽 | 받는 쪽 | 일어나는 일 |
|---|---|---|---|
| 1 | ara.ax | example.com | `GET https://example.com/.well-known/hail/server`가 `{"hail.server": "hail.example.com:443"}`로 답한다 |
| 2 | ara.ax | hail.example.com | `GET keys`, 그다음 서명된 `GET resolve/@jeamxn.assistant:example.com`. 정책이 `knock`이라 보인다. |
| 3 | ara.ax | hail.example.com | `GET principals/{id}/card`. ara.ax가 example.com의 키로 카드 서명을 확인하고 `skill:schedule.find-time`을 본다. |
| 4 | ara.ax | hail.example.com | krisamin의 비서가 krisamin을 대신해 `POST knock`. `skill:schedule.find-time`과 `com.example.calendar.freebusy:read`를 청한다. 답은 202 `pending`. |
| 5 | example.com | jeamxn | 노크가 jeamxn의 요청함에 뜬다. jeamxn은 `acceptModified`를 고른다. 스킬만, `auto`, 하루 5번, 서울 시간 09:00~19:00. |
| 6 | example.com | ara.ax | example.com이 `direct` 대화 `!~01M95SJ22CCRV4T91Z5ACM02MZ:example.com`을 만들고 krisamin의 비서를 초대한다. 비서가 다음에 `GET knock/{id}`를 물으면 허가 ID와 대화가 담긴 `accepted`가 보인다. |
| 7 | ara.ax | hail.example.com | 비서가 들어간 뒤 `hail.task.request`를 보낸다(create, invite, join 다음이라 depth 3). 서명까지 된 전체 묶음은 `vectors/request-signatures.json`의 `send-transaction` 사례다. |
| 8 | example.com | jeamxn의 비서 | 호스트가 허가, 사슬(1단계), 예산, 속도를 확인하고 호스트로서 서명한 뒤 A2A로 에이전트에게 일을 넘긴다. |
| 9 | example.com | ara.ax | jeamxn의 비서가 `hail.message`(depth 4, 벡터 사례 `message-from-host`)로 답하고, 이어 `hail.task.status` `TASK_STATE_COMPLETED`를 보낸다. |
| 10 | krisamin | | krisamin은 자기 클라이언트에서 대화 전체를 본다. jeamxn도 자기 쪽에서 본다. |
