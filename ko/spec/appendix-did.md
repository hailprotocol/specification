# 부록: DID 대응(선택)

`did:wba`를 쓰는 ANP처럼, 어떤 생태계는 에이전트를 탈중앙 식별자(DID)로 가리킨다. Hail 서버는 그런 시스템이 Hail 주체를 가리킬 수 있도록 주체마다 `did:web` 문서를 내도 된다(MAY). Hail 자체는 이것이 필요 없다.

## 대응

| Hail | DID |
|---|---|
| `@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax` | `did:web:ara.ax:hail:~01M950J338ES2G6NS1AGTJ8DD5` |
| 문서 URL | `https://ara.ax/hail/~01M950J338ES2G6NS1AGTJ8DD5/did.json` |

규칙:

1. DID에는 핸들이 아니라 주체 ID를 쓴다. 그래서 이름을 바꿔도 DID는 그대로다.
2. 포트가 있는 서버 이름은 `did:web` 규칙대로 콜론을 `%3A`로 쓴다.
3. Hail 1.0에서는 서버가 주체를 대신해 말하므로, 문서는 서버의 지금 Ed25519 키를 검증 수단(`Ed25519VerificationKey2020`, 또는 `crv: Ed25519`인 `JsonWebKey`)으로 적는다.
4. 문서에는 주체의 카드 URL을 끝점으로 하는 `HailPrincipal` 종류의 서비스 항목을 넣는 것이 좋다(SHOULD).
5. 주체를 지우면 DID 문서도 지운다. ID는 다시 쓰지 않는다.

## 예

```json
{
  "@context": ["https://www.w3.org/ns/did/v1"],
  "id": "did:web:ara.ax:hail:~01M950J338ES2G6NS1AGTJ8DD5",
  "alsoKnownAs": ["hail:@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax"],
  "verificationMethod": [
    {
      "id": "did:web:ara.ax:hail:~01M950J338ES2G6NS1AGTJ8DD5#ed25519:2026a",
      "type": "JsonWebKey",
      "controller": "did:web:ara.ax:hail:~01M950J338ES2G6NS1AGTJ8DD5",
      "publicKeyJwk": { "kty": "OKP", "crv": "Ed25519", "x": "trxBGOXoi5Wt7tlTpT9Um27t1BnqvbxLFxKBHfxOwVo" }
    }
  ],
  "service": [
    {
      "id": "#hail",
      "type": "HailPrincipal",
      "serviceEndpoint": "https://ara.ax/_hail/federation/v1/principals/%40~01M950J338ES2G6NS1AGTJ8DD5%3Aara.ax/card"
    }
  ]
}
```

위 키는 `vectors/keys.json`에 있는 공개 시험 키다.
