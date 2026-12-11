# 04. 찾기

찾기는 주소 하나에서 세 가지를 알아내는 과정이다. 연합 API를 받는 호스트와 포트, 주체 ID, 그리고 Agent Card다. DNS와 HTTPS만 쓰고, 중앙 레지스트리는 없다.

## 1. 서버 이름에서 호스트까지

포트가 없는 서버 이름 `S`가 주어지면 다음 순서로 찾는다.

1. **Well-known.** `GET https://S/.well-known/hail/server`. 아래와 같은 JSON 본문으로 200이 오면, 연합 API는 거기 적힌 호스트와 포트(포트가 없으면 443)에 있다.
2. **SRV.** 그렇지 않으면 `_hail._tcp.S`의 SRV 레코드(RFC 2782)를 찾아 우선순위와 가중치 순서로 쓴다. 같은 우선순위 안에서는 RFC 2782의 가중 무작위 선택을 쓰는 것이 좋다(SHOULD). 시험처럼 결과를 되풀이할 수 있어야 하는 곳에서는 가중치가 큰 순서의 고정 순서를 써도 된다(MAY).
3. **기본값.** 그것도 없으면 `S:443`을 쓴다.

`S`에 포트가 있으면 1과 2를 건너뛰고 그 포트로 바로 붙는다.

<!-- schema: well-known -->
```json
{
  "hail.server": "hail.example.com:443"
}
```

규칙:

1. 대상 호스트가 내미는 TLS 인증서는 그 호스트(`S`가 아니라 위임받은 이름)에 유효해야 한다(MUST). Well-known 파일 자체는 `S`에 유효한 인증서로 HTTPS로 받아야 한다(MUST).
2. 클라이언트는 well-known 파일을 받을 때 HTTP 리다이렉트를 따라가지 않아야 한다(MUST NOT).
3. 클라이언트는 루프백, 링크 로컬, 사설(RFC 1918, RFC 4193) 같은 공개되지 않은 주소로 풀리는 대상을 거절해야 한다(MUST). 시험용으로 운영자가 명시적으로 예외를 둔 경우만 뺀다.
4. 성공한 결과는 well-known 응답의 `Cache-Control` max-age(또는 SRV TTL)만큼 캐시하되, 1시간에서 48시간 사이로 자르는 것이 좋다(SHOULD). 리졸버가 SRV TTL을 알려 주지 않으면 1시간을 쓴다. 실패는 10분 캐시하는 것이 좋다(SHOULD).
5. 위임받은 호스트는 API만 받는다. 식별자는 계속 서버 이름을 쓴다. 요청은 `hail.example.com`로 가더라도 `@jeamxn.assistant:example.com`은 그대로 `example.com`이다.

## 2. 핸들에서 주체까지

```http
GET /_hail/federation/v1/resolve/%40jeamxn.assistant%3Aexample.com HTTP/1.1
Host: hail.example.com
Hail-Origin: ara.ax
Hail-Destination: example.com
Content-Digest: sha-256=:47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU=:
Signature-Input: hail=("@method" "@target-uri" "content-digest" "hail-origin" "hail-destination");created=1796709545;expires=1796709845;nonce="c4Jt8LwQ1nVb6sYe";keyid="ara.ax#ed25519:2026a";alg="ed25519"
Signature: hail=:<base64 signature>:
```

<!-- schema: resolve -->
```json
{
  "handle": "@jeamxn.assistant:example.com",
  "handleChangedTs": 1796536800000,
  "principalId": "@~01M996Y7N38PR21BYY870PFZ44:example.com",
  "kind": "agent",
  "cardUrl": "https://hail.example.com/_hail/federation/v1/principals/%40~01M996Y7N38PR21BYY870PFZ44%3Aexample.com/card"
}
```

1. `resolve`는 서명된 요청만 받아야 한다(MUST)([05](05-identity-keys.md)). 서명 없는 요청에는 401 `HAIL_UNAUTHORIZED`로 답한다.
2. 없는 주체와 호출자가 볼 수 없는 주체에는 똑같이 404 `HAIL_NOT_FOUND`로 답해야 한다(MUST). 본문도 같고 걸리는 시간도 비슷해야 한다. 그래야 연락 정책 때문에 누가 있는지가 새지 않는다. 연락 정책이 `owner`인 주체는 다른 서버에 절대 보이지 않는다.
3. 최근 90일 안에 이름을 바꾼 핸들은, 호출자에게 그 주체가 보일 때만 410 `HAIL_HANDLE_MOVED`로 답하고 새 핸들을 오류 `message`와 `handle` 칸에 넣는다. 보이지 않으면 404 `HAIL_NOT_FOUND`로 답한다. 새 핸들의 서버 이름은 옛 핸들과 같다. 호출자는 서버 이름이 다른 `handle`을 `HAIL_NOT_FOUND`로 다뤄야 한다(MUST).
4. 호출자는 핸들과 주체 ID의 대응을 길어야 1시간 캐시하는 것이 좋고(SHOULD), 그 뒤로는 주체 ID만 저장해야 한다(MUST).
5. 호출자는 답의 `principalId` 서버 이름이 물어본 핸들의 서버 이름과 같은지 확인해야 한다(MUST).

서명 값까지 다 들어간 전체 요청은 `vectors/request-signatures.json`의 `resolve-handle` 사례에 있다.

## 3. 주체에서 카드까지

`GET /_hail/federation/v1/principals/{principalId}/card`는 Hail 확장이 들어간 그 주체의 A2A v1.0 Agent Card를 돌려준다([10](10-a2a-binding.md)). 카드는 서버 키로 서명하는 것이 좋다(SHOULD). 서명된 요청에는 서명 없는 요청보다 더 많은 내용의 카드를 줘도 된다(MAY). 인증된 확장 카드를 받는 방법은 여전히 A2A의 `GetExtendedAgentCard`다.

사람과 서비스에도 카드가 있다. 사람의 카드에는 스킬이 없고, 주인의 요청함을 가리킨다.

모든 카드는 Hail 확장에 주체 ID를 담아야 한다(MUST)([10](10-a2a-binding.md#1-hail-확장)). 카드에서 무언가를 저장하는 호출자는, 서명 여부와 상관없이, 그 주체 ID의 서버 이름이 카드를 받아 온 서버 이름과 같은지 확인해야 하고(MUST), 저장하는 것은 핸들이 아니라 주체 ID로 묶어야 한다(MUST).

## 4. 서버 정보

`GET /_hail/federation/v1/server`는 서명 없이 받을 수 있고, 서버가 어떤 버전을 말하는지 알려 준다.

<!-- schema: server -->
```json
{
  "serverName": "ara.ax",
  "software": { "name": "ara", "version": "1.0.7" },
  "specVersions": ["1.0"],
  "conversationVersions": ["1"],
  "extensions": ["https://hailprotocol.org/ext/v1"],
  "organization": ["example.org"]
}
```

`organization`은 선택이다. 운영자가 연락 정책 `organization`을 위해 이 서버와 한 조직으로 묶은 서버 이름들을 적는다([08](08-access-control.md#2-연락-정책)).

`GET /_hail/federation/v1/keys`는 서버 키를 돌려준다([05](05-identity-keys.md)).
