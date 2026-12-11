# 06. 대화와 이벤트

대화는 멤버들이 함께 쓰는 순서 있는 이벤트 기록이다. 대화마다 대화 호스트가 정확히 하나 있고, 대화 ID에 적힌 서버가 호스트다. 호스트는 이벤트마다 위치(`depth`)를 매기고 두 번째 서명을 한다. 참여 서버는 모두 전체 사본을 가진다.

## 1. 종류

| 종류 | 멤버 | 주로 쓰는 곳 |
|---|---|---|
| `direct` | 주체 둘 | 사람이나 에이전트가 다른 주체 하나와 이야기할 때 |
| `group` | 둘 이상 | 여러 사람과 에이전트가 함께 일할 때 |
| `task` | 요청한 쪽과 하는 쪽, 그리고 양쪽 주인이 관찰자로 | 예산이 따로 있는 위임된 일 하나 |

종류는 `hail.conversation.create`에서 정하고 바꿀 수 없다.

### 1.1 두 주체 사이의 `direct` 대화는 하나

두 주체 사이에 살아 있는 `direct` 대화는 많아야 하나다. 누가 먼저 연락했는지, 어느 서버가 호스트인지와 상관없다. 허가에는 방향이 있지만(issuer, grantee, agent) `direct` 대화에는 방향이 없다. 그래서 같은 두 주체 사이의 두 방향 허가는 같은 대화로 이어진다.

1. `direct` 대화는 `hail.conversation.tombstone`이 올라오기 전까지 살아 있다. 그 대화의 쌍은 만든 주체와 그 주체가 초대한 다른 주체 하나이고, 초대받은 주체가 아직 들어오지 않았거나 나갔어도 같다.
2. 서버는 `direct` 대화를 만들기 전에, 자기가 호스트인 대화와 사본을 가진 대화 가운데 같은 쌍의 살아 있는 `direct` 대화가 있는지 찾아야 한다(MUST). 있으면 새로 만들지 않고 그 대화를 쓴다. 받아들인 노크는 노크 상태의 `conversation`에 그 대화를 적고([08](08-access-control.md#3-노크)), 쌍 가운데 나간 주체가 있으면 다시 초대한다.
3. 서버가 같은 쌍의 살아 있는 `direct` 대화를 둘 이상 가지게 되면 하나로 합친다. 두 서버가 같은 때에 노크를 받아들였거나 초안 5 전에 만들어진 대화가 그런 경우다. 남는 대화는 `hail.conversation.create`의 `originTs`가 가장 작은 대화이고, 시각이 같으면 대화 ID를 바이트로 비교해 작은 쪽이다.
4. 남지 않는 대화의 호스트는 둘을 다 가지게 되는 대로 남는 대화를 `successor`로, `reason`을 `"merged"`로 한 `hail.conversation.tombstone`을 그 대화를 만든 주체 이름으로 올려야 한다(MUST). 그 대화에 끝 상태가 아닌 일이 있으면 그 일이 끝날 때까지 기다린다.
5. 합쳐진 대화에는 더 이상 이벤트가 들어가지 않는다. 호스트는 합침 tombstone 뒤의 모든 이벤트를 `HAIL_FORBIDDEN`으로 거절하고, 보낸 쪽은 `successor`에서 이어 간다. 호스트는 그 대화의 `GET conversations/{id}/events`와 `state`는 계속 답한다.
6. 합침 tombstone을 받은 서버는 서명된 이벤트를 그대로 둔다. 이벤트는 원래 대화 ID를 그대로 가지고 다시 순서가 매겨지지 않는다. 그 기록은 남는 대화의 일부로 보여 주는 것이 좋고(SHOULD), 거기서 보여 주게 되면 자기 사본은 지워도 된다(MAY). 합쳐진 대화를 적었던 노크의 `GET knock/{knockId}`에는 `conversation`에 남는 대화를 적어 답해야 한다(MUST).

## 2. 봉투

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

위 블록은 `scripts/sync-docs.mjs`가 `vectors/events.json`에서 채워 넣으므로 값이 모두 진짜다.

| 칸 | 필수 | 뜻 |
|---|---|---|
| `type` | 예 | 이벤트 종류([03](03-namespaces.md)). |
| `conversation` | 예 | 대화 ID. |
| `sender` | 예 | 보낸 주체의 주체 ID. 그 서버 이름은 보낸 서버와 같아야 한다(MUST). |
| `onBehalfOf` | 보낸 쪽이 에이전트면 | 에이전트가 대신 움직이는 사람의 주체 ID. 보낸 에이전트의 주인이어야 한다(MUST). 에이전트 이벤트에 이 칸이 없거나 다른 주체가 들어 있으면 서버는 `HAIL_BAD_EVENT`로 거절해야 한다(MUST). |
| `originTs` | 예 | 보낸 쪽에서 만든 시각, 밀리초. |
| `depth` | 순번을 매긴 뒤 | 대화 안의 위치. 호스트가 매긴다. `hail.conversation.create`가 0이고, 그 뒤로 1, 2, 3을 빈틈없이 매긴다. |
| `content` | 예 | 종류별 내용. 4절을 본다. |
| `chain` | 위임 때문에 생긴 이벤트면 | `root`는 일을 시작한 주체, `via`는 거쳐 온 에이전트를 차례대로, `hops`는 `via`의 길이와 같다([08](08-access-control.md#6-위임-사슬-예산-속도)). |
| `hashes.sha256` | 예 | 내용 해시. 5절을 본다. |
| `signatures` | 예 | `origin`과, 순번을 매긴 뒤의 `host`. 각각 `{server, keyId, sig}`. |
| `eventId` | 순번을 매긴 뒤 | 5절을 본다. |
| `unsigned` | 아니오 | 전달 중에 붙은 데이터(예: `ageMs`). 해시도 서명도 하지 않으며, 받는 쪽은 믿지 않아야 한다(MUST NOT). |

모르는 최상위 칸은 지우지 않고 남겨야 한다(MUST). 내용 해시에는 들어가지만 가림 때는 지워진다.

## 3. 이벤트 종류

### 3.1 지속 이벤트

| 종류 | 내용 | 보낼 수 있는 쪽 |
|---|---|---|
| `hail.conversation.create` | `version`("1"), `kind`, `creator`, 선택 `predecessor` `{conversation, eventId}` | 만든 주체, depth 0에서 |
| `hail.conversation.config` | `name`, `topic`, `joinRule`(`invite`, `knock`, `open`), `historyVisibility`(`joined`, `shared`) 가운데 하나 이상 | 만든 주체와 그가 올려 준 주체 |
| `hail.conversation.tombstone` | 이어 갈 대화 ID `successor`, 선택 `reason` | 만든 주체, 또는 호스트 운영자 |
| `hail.member` | `membership`(`invite`, `join`, `leave`, `remove`), `principal`, 선택 `reason` | `invite`와 `remove`는 설정이 허락한 멤버, `join`은 초대받은 주체, `leave`는 본인 |
| `hail.message` | `parts`(A2A 파트), 선택 `replyTo` 이벤트 ID, 선택 `taskId` | 멤버 |
| `hail.task.request` | `taskId`, `skill`, `input`(파트), `performer`(`direct` 대화에서만 생략 가능), 선택 `grantId`, 선택 `budget` | 멤버([07](07-tasks.md)) |
| `hail.task.status` | `taskId`, `state`, `reason`(auth required일 때만), 선택 `message` | 일을 하는 쪽 |
| `hail.task.artifact` | `taskId`, `artifact`(A2A Artifact), 선택 `append`, `lastChunk` | 일을 하는 쪽 |
| `hail.task.cancel` | `taskId`, 선택 `reason` | 요청한 쪽, 또는 양쪽의 주인 |
| `hail.redaction` | 가릴 이벤트 ID `redacts`, 선택 `reason` | 가릴 이벤트를 보낸 주체, 또는 만든 주체 |

내용 종류마다 JSON Schema가 `schemas/v1/content/`에 있다.

### 3.2 임시 신호

| 종류 | 내용 |
|---|---|
| `hail.receipt` | 읽은 `eventId`와 `ts` |
| `hail.typing` | `typing` 불리언, 길어야 30000인 `timeoutMs` |
| `hail.task.progress` | `taskId`, 선택 `text`와 `percent` |

임시 신호에는 `type`, `conversation`, `sender`, `content`만 있다. 저장하지 않고, 순번도 따로 하는 서명도 없다. 싣고 온 서명된 묶음이 이들을 인증한다. 부하가 크면 서버가 버려도 된다(MAY).

## 4. 보내기와 순서

1. 참여 서버가 이벤트를 만들고 `hashes.sha256`을 계산하고 `signatures.origin`을 붙여서 `PUT send/{txnId}`로 호스트에 보낸다. 다른 참여 서버로 직접 보내지 않고 호스트로만 보낸다.
2. 호스트는 접근 제어([08](08-access-control.md))를 돌리고, 다음 `depth`를 매기고, 호스트로서 서명하고, `eventId`를 계산하고, 이벤트를 저장한 뒤, 이벤트마다 `eventId`(또는 오류)로 답한다.
3. 호스트는 순번이 매겨진 이벤트를 보낸 서버를 포함한 모든 참여 서버에 자기 `send` 묶음으로 보낸다.
4. 참여 서버는 두 서명이 모두 맞고 depth가 기다리던 다음 번호일 때만 이벤트를 받는다. 빈 번호가 보이면 뒤 이벤트를 적용하기 전에 `GET conversations/{id}/events?from=<처음 빈 depth>`로 채운다.

전달은 최소 한 번이다.

- `txnId`는 보내는 쪽이 고르고, 보내는 쪽과 받는 쪽 짝마다 유일하다. 같은 `txnId`를 다시 받은 쪽은 본문을 다시 처리하지 않고 저장해 둔 결과를 돌려줘야 한다(MUST).
- 받는 쪽은 이미 가진 `eventId`의 이벤트를 버려야 한다(MUST).
- 보내는 쪽은 실패한 묶음을 지수 백오프(예: 1, 2, 4, 8초 하는 식으로, 지터를 섞어)로 길어야 24시간 다시 보낸다. 그 뒤에는 실패로 표시하고 주인에게 알린다.

호스트가 답하기 전까지 보낸 서버는 제안한 이벤트를 보내는 중으로 보이고, 순번을 매겨도 바뀌지 않는 `hashes.sha256`으로 그 이벤트를 알아본다. 묶음 결과가 이벤트마다 결말을 낸다. `eventId`가 오면 호스트가 순번을 매긴 것이고, 순번이 매겨진 사본이 그 ID로 도착한다. `error`가 오면 호스트가 거절한 것이다. 보낸 서버는 그 이벤트를 그 오류 코드와 함께 실패로 보이고, 그대로 다시 보내지 않아야 한다(MUST NOT). 묶음 전체가 일시적인 오류로 실패하는 동안에는 그 안의 이벤트가 보내는 중으로 남고, 24시간이 지나면 이것도 실패가 된다. 제안한 이벤트에 대해 호스트가 알려 주는 것은 묶음 결과뿐이다.

호스트에 닿지 않으면 다른 모두에게 대화는 읽기 전용이 된다. 참여 서버는 자기 사본을 그대로 둔다. 이어 가려면 멤버 하나가 새 대화를 만들고, 그 `hail.conversation.create`에 옛 대화를 `predecessor`로 적는다. 옛 호스트가 돌아오면 옛 대화를 만든 주체가 `successor`를 담은 `hail.conversation.tombstone`을 올리는 것이 좋다(SHOULD). 클라이언트는 tombstone을 따라 다음 대화로 간다.

## 5. 해시, 서명, 이벤트 ID

세 값은 서로 다른 것을 지킨다. 그래서 가림으로 내용을 지워도 아무것도 깨지지 않는다.

| 값 | 입력 | 하는 일 |
|---|---|---|
| `hashes.sha256` | `signatures`, `unsigned`, `eventId`, `hashes`, `depth`를 뺀 이벤트 전체의 JCS | 가린 이벤트가 원래 어떤 내용이었는지 증명한다 |
| `signatures.origin.sig` | `signatures`, `eventId`, `depth`를 뺀 가린 이벤트의 JCS | 보낸 서버가 보증한다 |
| `signatures.host.sig` | `signatures`, `eventId`를 뺀(`depth`는 넣은) 가린 이벤트의 JCS | 호스트가 자리를 보증한다 |
| `eventId` | `"$"` + base64url(SHA-256(호스트 서명 입력)) | 이벤트의 안정된 이름 |

가린 이벤트는 최상위 칸 가운데 `type`, `conversation`, `sender`, `onBehalfOf`, `originTs`, `depth`, `chain`, `hashes`, `eventId`, `signatures`, `content`만 남긴다. `content` 안에서는 다음만 남긴다.

| 종류 | 남기는 내용 |
|---|---|
| `hail.conversation.create` | `version`, `kind`, `creator` |
| `hail.conversation.config` | `joinRule`, `historyVisibility` |
| `hail.conversation.tombstone` | `successor` |
| `hail.member` | `membership`, `principal` |
| `hail.task.request` | `taskId`, `skill`, `performer` |
| `hail.task.status` | `taskId`, `state` |
| `hail.task.artifact`, `hail.task.cancel` | `taskId` |
| `hail.redaction` | `redacts` |
| 그 밖의 종류 | 없음 |

두 서명과 이벤트 ID를 모두 가린 꼴에 대해 계산하므로, 가린 이벤트도 서명이 맞고 ID도 그대로다. 중간 문자열이 하나하나 `vectors/events.json`에 있다.

## 6. 가림

`hail.redaction`은 모든 서버에게 대상 이벤트의 내용을 가린 꼴로 바꾸라고 요청한다. 서버는 저장한 사본에 이를 적용해야 하고(MUST), 그 뒤로는 가린 꼴만 내줘야 한다(MUST). 가림은 되돌릴 수 없다. 내용 해시는 남으므로 원래 내용을 가진 쪽은 그것이 무엇이었는지 증명할 수 있지만, 서버는 가림을 적용한 뒤 원래 내용을 가지고 있지 않아야 한다(MUST NOT).

## 7. 대화의 버전

`hail.conversation.create`에는 `version`이 있다. 버전 `"1"`은 이 문서의 규칙을 뜻한다. 서버는 모르는 버전의 대화에 들어가지 않아야 하며(MUST NOT) `HAIL_UNKNOWN_VERSION`으로 답한다. 새 규칙 묶음은 HIP를 거쳐 새 버전을 받는다.

## 8. 파일

파일은 이벤트 안에 넣어 보내지 않는다. 보낸 서버가 파일을 저장하고, 파트가 그것을 가리킨다.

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

`sha256`(base64url)과 `size`(바이트)는 필수다(REQUIRED). 받는 쪽은 서명된 요청으로 `GET media/{server}/{mediaId}`를 불러 파일을 받고, 해시나 크기가 다르면 버려야 한다(MUST). 미디어 서버는 그 파일을 공유한 이벤트를 읽을 수 있는 서버에만 파일을 내줘야 한다(MUST). 기준은 `GET conversations/{id}/events`의 규칙([09](09-federation-api.md#3-이벤트와-상태))이다. 그 서버에 그 대화의 멤버가 있거나 있었고, `historyVisibility`가 그 이벤트를 보게 해 주어야 한다. 멤버가 모두 나간 서버도 이벤트 사본을 그대로 갖듯이, 전에 볼 수 있던 파일에는 계속 접근한다. 공유한 이벤트가 가려지면 미디어 서버는 그 파일을 다른 서버에 더 내주지 않아야 한다(MUST).
