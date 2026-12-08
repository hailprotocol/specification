# 05. 신원과 키

Hail 1.0에서 신뢰의 단위는 홈서버다. 홈서버마다 Ed25519 서명 키가 있다. 홈서버는 자기가 보내는 모든 연합 요청, 자기가 만들거나 순번을 매기는 모든 이벤트, 키 문서, 자기 주체의 Agent Card에 서명한다. 1.0에서 주체는 따로 키를 갖지 않는다. 주체별 키는 HIP 후보다.

## 1. 정규 JSON

서명하거나 해시하는 것은 모두 먼저 JSON Canonicalization Scheme, 곧 RFC 8785(JCS)로 직렬화한다. 멤버를 UTF-16 코드 단위 순으로 정렬하고, 공백을 넣지 않고, 숫자와 문자열은 ECMAScript 방식으로 쓴다. 구현은 `vectors/jcs.json`을 통과해야 한다(MUST).

JCS는 숫자를 IEEE 754 double로 직렬화하므로, 서명하는 객체 안의 정수는 플러스 마이너스 2^53 안에 있어야 한다(MUST). 금액을 문자열로 쓰는 까닭이 이것이다.

## 2. 서버 키

| 항목 | 규칙 |
|---|---|
| 알고리즘 | Ed25519(RFC 8032). 공개 키는 날 32바이트를 패딩 없는 base64url로 쓴다. |
| 키 ID | `ed25519:` 뒤에 `[A-Za-z0-9_]` 1~32자. 예: `ed25519:2026a`. |
| 키 전체 참조 | `<서버 이름>#<키 ID>`. 예: `ara.ax#ed25519:2026a`. RFC 9421 `keyid`와 JWS `kid`에 쓴다. |
| `validUntilTs` | 문서를 만든 때부터 길어야 7일 뒤. 받는 쪽은 이 시각이 지나면 다시 받아야 한다(MUST). |
| 교체 | 새 키는 옛 키가 서명을 멈추기 적어도 7일 전에 `verifyKeys`에 올려야 한다(MUST). 그 뒤 옛 키는 `expiredTs`와 함께 `oldVerifyKeys`로 옮긴다. |
| 옛 키 | `expiredTs` 전에 서명한 것은 계속 유효하다. 그 뒤에 서명한 것은 거절해야 한다(MUST). |
| 폐기 | 털린 키는 `revokedTs`와 함께 `oldVerifyKeys`로 옮긴다. 그 키로 서명한 것은 언제 서명했든 확인되지 않은 것으로 다뤄야 하고(MUST), 서버는 영향받은 대화 기록을 호스트에서 다시 받는 것이 좋다(SHOULD). |

키 문서는 `GET /_hail/federation/v1/keys`로 내주고, `verifyKeys`의 모든 키가 서명한다. 서명 대상은 `signatures`를 뺀 문서의 JCS다.

<!-- schema: keys; vector: server-keys.json/document -->
```json
{
  "serverName": "ara.ax",
  "verifyKeys": {
    "ed25519:2026a": {
      "key": "trxBGOXoi5Wt7tlTpT9Um27t1BnqvbxLFxKBHfxOwVo"
    }
  },
  "oldVerifyKeys": {
    "ed25519:2025a": {
      "key": "YJDeqjVkpkg0T8_8xDOpxJhbYuZ7e2LWV_SiqWw0mV4",
      "expiredTs": 1796450400000
    }
  },
  "validUntilTs": 1797314400000,
  "signatures": {
    "ed25519:2026a": "BmDfr9YnKpJCo9Z5_aIuDEYTy-CYsparmW3nKAuUU_pLmrDSEP6WOftbMiQ8GlNiVYjAVDBlh-69HpulHB3oAg"
  }
}
```

이 문서는 `vectors/server-keys.json`에서 그대로 옮겨 왔으므로 서명도 진짜다.

서버는 다른 서버의 키를 HTTPS로 직접 받아서 알게 된다. `validUntilTs`까지 캐시하는 것이 좋고(SHOULD), 물어본 호스트와 `serverName`이 다른 키 문서는 받지 않아야 한다(MUST NOT).

## 3. 요청 서명

`GET server`, `GET keys`, `GET /.well-known/hail/server`를 뺀 모든 연합 요청은 HTTP Message Signatures(RFC 9421)로 서명해야 하며(MUST), 서명 레이블은 `hail`이다.

| 요소 | 값 |
|---|---|
| 덮는 구성 요소(이 순서대로) | `"@method" "@target-uri" "content-digest" "hail-origin" "hail-destination"` |
| `Content-Digest` | RFC 9530, 본문의 `sha-256`. 본문 없는 요청은 빈 본문의 다이제스트를 쓴다. |
| `Hail-Origin` | 보내는 쪽의 서버 이름. |
| `Hail-Destination` | 받는 쪽의 서버 이름(위임받은 호스트가 아니다). |
| `created` | Unix 초. |
| `expires` | Unix 초. `created`에서 길어야 300초 뒤. |
| `nonce` | `[A-Za-z0-9_-]` 16자 이상, 요청마다 새로. |
| `keyid` | `<보낸 서버>#<키 ID>` |
| `alg` | `ed25519` |

서명 바탕(signature base)은 RFC 9421 2.5절대로 만든다. send 요청이면 다음과 같다(본문 다이제스트와 서명 값은 `vectors/request-signatures.json`에 있다).

```text
"@method": PUT
"@target-uri": https://hail.example.com/_hail/federation/v1/send/01M99GCBBK2GYKAJXT4ZEM1H3Z
"content-digest": sha-256=:fRAJEt1sDIUS50EwwoZLhPJY6IaZPYxDYv/fKuPVLK4=:
"hail-origin": ara.ax
"hail-destination": example.com
"@signature-params": ("@method" "@target-uri" "content-digest" "hail-origin" "hail-destination");created=1796709605;expires=1796709905;nonce="Mq9Z3vR0tX5yB8wK";keyid="ara.ax#ed25519:2026a";alg="ed25519"
```

### 3.1 확인 순서

받는 쪽은 다음 순서로 확인하고, 처음 실패한 곳에서 401 `HAIL_UNAUTHORIZED`로 답해야 한다(MUST).

1. `Signature-Input`에 위의 구성 요소를 정확히 덮는 `hail` 항목이 있다.
2. `alg`가 `ed25519`이고, `keyid`가 `Hail-Origin`의 서버를 가리킨다.
3. `Hail-Destination`이 이 서버의 이름이다.
4. 지금이 `created`에서 60초를 뺀 때보다 이르지 않고 `expires`보다 늦지 않다. `expires`에서 `created`를 뺀 값이 300 이하다.
5. 최근 10분 안에 같은 보낸 서버에서 같은 nonce를 본 적이 없다. 이 단계는 보기만 하고 nonce를 기록하지 않는다.
6. `Content-Digest`가 받은 본문과 맞다.
7. 키가 지금 키이거나, `expiredTs`가 `created`보다 뒤인 옛 키이고, 폐기되지 않았다.
8. 다시 만든 서명 바탕에 대해 서명이 맞는다.

여덟 가지를 다 통과해야 요청이 접근 제어([08](08-access-control.md))로 넘어간다.

받는 쪽은 8단계를 통과한 뒤에만 nonce를 기록해야 한다(MUST). 더 일찍 기록하면, 진짜 nonce를 베낀 위조 요청이 진짜 요청을 실패하게 만들 수 있다.

서버 이름 하나를 맡아 답하는 프로세스가 여럿이면 nonce 기록을 모두 같이 써야 한다(MUST). 그래야 같은 서버의 다른 프로세스로 다시 보낸 요청이 5단계에서 걸린다. 저장해 둔 묶음 결과([06](06-conversations.md#4-보내기와-순서))도 같다. 같은 `txnId`는 어느 프로세스가 받든 저장해 둔 답을 받는다.

### 3.2 대상 URI

`@target-uri`는 보낸 쪽이 요청한 절대 URI다. `https://`, 권한부(authority), 그리고 보낸 그대로의 경로와 쿼리로 이뤄진다.

1. 권한부는 찾기([04](04-discovery.md))로 얻은 연합 호스트를 소문자로 쓰고, 포트는 443이 아닐 때만 붙인다. 서버 이름이 위임됐으면 서버 이름이 아니라 위임받은 호스트(`hail.example.com`)다.
2. 보낸 쪽은 같은 권한부를 `Host` 헤더에 싣는다.
3. 받는 쪽은 `Host` 헤더와 도착한 그대로의 요청 대상으로 URI를 다시 만든다. 퍼센트 디코딩, 라우팅 접두 떼기 같은 고쳐 쓰기를 하기 전의 값이다. 쿼리도 들어가므로 `GET conversations/{id}/events?from=4`는 쿼리까지 서명된다.
4. TLS 프록시 뒤의 받는 쪽은 `https` 스킴과 보낸 쪽이 쓴 `Host`를 쓴다. 프록시가 `Host` 헤더나 경로를 바꾸면, 받는 쪽은 자기 공개 권한부와 경로 접두를 설정으로 받아 그것을 써야 한다(MUST).

## 4. 이벤트 서명

이벤트마다 서명이 둘 있다. 자세한 것은 [06](06-conversations.md#5-해시-서명-이벤트-id)에 있다.

- `signatures.origin`: 보낸 주체의 서버가, `depth` 없이 가린 이벤트에 서명한다.
- `signatures.host`: 대화 호스트가, `depth`가 들어간 가린 이벤트에 서명한다.

보낸 주체가 호스트에 있으면 두 서명을 같은 서버가 한다. 그게 정상이다.

## 5. Agent Card 서명

Hail은 카드 서명을 따로 만들지 않는다. A2A v1.0의 Agent Card 서명(A2A 스펙 8.4절)을 그대로 쓴다. 분리된 페이로드를 쓰는 JWS(RFC 7515)이고, 페이로드는 `signatures`를 뺀 카드의 JCS다. Hail은 요구 사항 셋을 더한다.

1. 보호 헤더의 `kid`는 그 주체를 둔 서버의 키 전체 참조여야 한다(MUST)(`ara.ax#ed25519:2026a`).
2. `alg`는 `Ed25519`(RFC 9864)가 좋다(SHOULD). 확인하는 쪽은 옛 이름 `EdDSA`도 받아야 한다(MUST).
3. 확인하는 쪽은 2절처럼 받은 서버 키로 서명을 확인해야 하고(MUST), Hail 확장 안의 주체 ID가 그 서버의 것인지도 확인해야 한다(MUST).

A2A는 `jku`를 선택 헤더로 정의하지만, Hail에서 확인하는 쪽은 이것을 무시하고 서버 키 문서를 써야 한다(MUST). 그래야 카드가 서버가 공개한 적 없는 키를 가리킬 수 없다. 서명까지 다 된 카드는 `vectors/card-signature.json`에 있다.
