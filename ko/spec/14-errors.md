# 14. 오류

모든 오류 응답은 아래 본문을 싣고, HTTP 상태는 아래 표를 따른다.

<!-- schema: error -->
```json
{
  "code": "HAIL_RATE_LIMITED",
  "message": "Too many knocks from ara.ax today",
  "retryAfterMs": 3600000
}
```

| 칸 | 뜻 |
|---|---|
| `code` | 바뀌지 않는, 기계가 읽는 코드. 클라이언트는 `message`가 아니라 이것을 보고 움직인다. |
| `message` | 로그용 사람이 읽는 글. 숨긴 주체나 차단을 드러내지 않아야 한다(MUST NOT). |
| `retryAfterMs` | 언제 다시 시도할지. 429와 일부 5xx 답에 쓴다. |

묶음 안 이벤트 하나의 오류는 `results[].error`에 같은 객체로 둔다([09](09-federation-api.md#2-보내기)).

## 코드

| 코드 | HTTP | 언제 |
|---|---|---|
| `HAIL_BAD_REQUEST` | 400 | 본문이 올바른 JSON이 아니거나 스키마에 맞지 않음 |
| `HAIL_BAD_EVENT` | 400 | 이벤트 검증 실패: 스키마, 서명, 해시, `onBehalfOf`, `performer`, 상태 흐름, 잘못된 보낸 쪽 |
| `HAIL_UNKNOWN_VERSION` | 400 | 지원하지 않는 API, 스펙, 대화 버전 |
| `HAIL_UNAUTHORIZED` | 401 | 요청 서명이 없거나 틀림 |
| `HAIL_FORBIDDEN` | 403 | 서버 ACL, 멤버 아님, 이 이벤트 종류를 보낼 수 없음 |
| `HAIL_KNOCK_REQUIRED` | 403 | 대상이 노크 뒤에만 연락을 받음 |
| `HAIL_GRANT_REQUIRED` | 403 | 스킬이나 자원을 덮는 살아 있는 허가가 없음 |
| `HAIL_CHAIN_TOO_DEEP` | 403 | 4단계를 넘거나 같은 주체가 사슬에 두 번 나옴 |
| `HAIL_NOT_FOUND` | 404 | 없거나, 이 호출자에게 숨겨짐(둘을 가려 말하지 않는다) |
| `HAIL_HANDLE_MOVED` | 410 | 90일 안에 이름을 바꾼 핸들. 본문에 새 핸들을 담은 `handle`을 더한다 |
| `HAIL_TOO_LARGE` | 413 | 묶음이 이벤트 50, 신호 50, 1 MiB를 넘음 |
| `HAIL_BUDGET_EXCEEDED` | 429 | 일이나 허가의 예산을 다 씀 |
| `HAIL_RATE_LIMITED` | 429 | 요청이나 노크가 너무 많음. `retryAfterMs`를 본다 |

그 밖의 코드:

- 논의 중인 HIP는 `HAIL_HIP<N>_<이름>`을 쓴다.
- 확장은 자기 역도메인을 대문자와 밑줄로 쓴다. 예: `AX_ARA_QUOTA`. `HAIL_`로 시작하는 코드는 예약되어 있다.
- 모르는 코드를 받은 클라이언트는 HTTP 상태에 따라 다뤄야 한다(MUST).

## 조용한 결과

일부러 오류로 만들지 않는 결과도 있다. 차단당한 쪽은 평소와 같은 성공 답을 받고, 그 이벤트는 버려진다([08](08-access-control.md#7-차단)). 숨긴 주체는 없는 주체와 똑같아 보인다.
