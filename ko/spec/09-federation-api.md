# 09. 연합 API

모든 엔드포인트는 찾기([04](04-discovery.md))로 알아낸 호스트의 HTTPS, `/_hail/federation/v1` 아래에 있다. 본문은 JSON(`application/json`, UTF-8)이다. 공개된 셋을 뺀 모든 요청은 서명해야 한다(MUST)([05](05-identity-keys.md#3-요청-서명)). 모든 오류는 [14](14-errors.md)의 본문을 가진다.

## 1. 엔드포인트

| 메서드와 경로 | 서명 | 본문과 답 | 스키마 |
|---|---|---|---|
| `GET /.well-known/hail/server` | 아니오 | 서버 이름 위임 | `well-known` |
| `GET server` | 아니오 | 이름, 소프트웨어, 스펙과 대화 버전 | `server` |
| `GET keys` | 아니오(문서가 스스로 서명함) | 서버 키 | `keys` |
| `GET resolve/{handle}` | 예 | 주체 ID, 종류, 카드 URL. 없거나 숨겨졌으면 404 | `resolve` |
| `GET principals/{principalId}/card` | 선택 | Hail 확장이 든 A2A Agent Card | `agent-card` |
| `POST knock` | 예 | 노크 요청, 답은 노크 상태와 함께 202 | `knock`, `knock-status` |
| `GET knock/{knockId}` | 예 | 노크 상태. 노크를 보낸 서버만 읽을 수 있다 | `knock-status` |
| `PUT send/{txnId}` | 예 | 이벤트와 임시 신호 묶음, 답은 이벤트마다 결과 하나 | `transaction`, `transaction-result` |
| `GET conversations/{conversationId}/events?from=&limit=` | 예 | depth 순 이벤트. `from`부터 포함, `limit`는 최대 500(기본 100) | `conversation-events` |
| `GET conversations/{conversationId}/state` | 예 | 지금의 depth와 최신 create, config, tombstone, member 이벤트 | `conversation-state` |
| `GET media/{serverName}/{mediaId}` | 예 | 파일 바이트, `Content-Type`과 `Content-Length` 포함 | 없음 |

경로 안의 식별자는 퍼센트 인코딩(RFC 3986)한다. `@`는 `%40`, `:`는 `%3A`가 된다. 서버는 정확히 한 번만 디코딩해야 한다(MUST).

## 2. 보내기

`PUT /_hail/federation/v1/send/{txnId}`:

- `txnId`는 `[A-Za-z0-9._~-]` 1~64자이고, 보낸 서버와 받는 서버 짝마다 유일하다. ULID를 권한다(RECOMMENDED).
- 묶음 하나에 이벤트는 50개, 임시 신호는 50개, 본문은 1 MiB(1,048,576바이트)까지다. 넘으면 413 `HAIL_TOO_LARGE`다.
- 일부 이벤트가 실패해도 답은 200이고, 요청 순서대로 이벤트마다 결과가 하나씩 있다. 같은 `txnId`가 다시 오면 저장해 둔 답을 돌려준다.
- 참여 서버는 순번을 매기기 전의 이벤트(스키마 `proposed-event`)를 호스트로 보낸다. 호스트는 순번을 매긴 이벤트(스키마 `event`)를 참여 서버로 보낸다. 받는 쪽은 대화 ID로 둘을 가른다. 자기가 호스트인 대화라면 이벤트는 모두 proposed 이벤트여야 하고(MUST), 다른 대화라면 모두 그 호스트가 순번을 매긴 이벤트여야 한다(MUST). 그 밖은 `HAIL_BAD_EVENT`로 거절한다.

<!-- schema: transaction-result -->
```json
{
  "results": [
    { "eventId": "$qaWQsZO5cFR_t1SmYjhH7u4EnqlpfwB5aoHI3OY-JSs" },
    { "error": { "code": "HAIL_GRANT_REQUIRED", "message": "No grant covers skill:schedule.book" } }
  ]
}
```

## 3. 이벤트와 상태

`GET conversations/{id}/events`는 호출한 서버에 그 대화의 멤버가 지금 있거나 예전에 있었을 때만 답하고, 대화의 `historyVisibility`가 허락하는 이벤트만 준다(`joined`: 멤버가 들어온 뒤부터, `shared`: 전부). `next`는 다음에 물어볼 depth이고, 끝이면 `null`이다.

`GET conversations/{id}/state`는 새 참여 서버가 기록을 받기 전에 지금의 멤버와 설정을 알아보는 방법이다.

## 4. 속도 제한과 재시도

서버는 보낸 서버마다 속도를 제한하고, `retryAfterMs`와 HTTP `Retry-After` 헤더를 담아 429 `HAIL_RATE_LIMITED`로 답하는 것이 좋다(SHOULD). 클라이언트는 적어도 그만큼 기다려야 한다(MUST). 일시적인 오류(5xx, 시간 초과, 429)는 길어야 24시간 동안 지수 백오프로 다시 시도한다. 429가 아닌 4xx 오류는 그대로 다시 보내지 않아야 한다(MUST NOT).

아래 값은 보내는 쪽이 속도를 가늠할 수 있게 권하는 기본값이다(RECOMMENDED). 서버는 다른 값을 써도 되지만(MAY), [08](08-access-control.md#3-노크)의 노크 한도는 고정이다.

| 요청 | 세는 단위 | 권하는 한도 |
|---|---|---|
| `PUT send` | 보낸 서버 | 분당 600 |
| `GET resolve/{handle}`, `GET principals/{principalId}/card` | 보낸 서버, 서명이 없으면 클라이언트 주소 | 분당 120 |
| `GET conversations/{conversationId}/events`, `GET conversations/{conversationId}/state`, `GET media/{serverName}/{mediaId}` | 보낸 서버 | 분당 120 |
| `GET server`, `GET keys`, `GET /.well-known/hail/server` | 클라이언트 주소 | 분당 60 |
| A2A 입구 | 부른 주체, 맨 호출자는 클라이언트 주소 | 분당 60 |

## 5. A2A 입구

`/_hail/a2a/v1/{principalId}`는 주체 하나를 위한 A2A v1.0 HTTP+JSON 엔드포인트다. 그 주체의 Agent Card `supportedInterfaces`에 적힌다([10](10-a2a-binding.md)). 연합 엔드포인트와 A2A 입구를 나눠 두었기 때문에, A2A만 아는 클라이언트는 Hail 묶음을 몰라도 된다.
