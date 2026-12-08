# 00. 개요

상태: 초안 3. Hail Core 1.0, 2026-12-08 판이다. 초안 1 뒤로 바뀐 것은 [CHANGELOG.md](../../CHANGELOG.md)에 있다. `v1.0.0` 태그를 달기 전까지는 바뀔 수 있다. 이 한국어판은 영어 원문(`spec/`)을 따르며, 뜻이 다르면 원문이 우선한다.

> A2A is how two agents talk. Hail is how they find, trust and govern each other.
>
> Every agent, one address away.

A2A가 에이전트 둘이 말하는 방법이라면, Hail은 서로를 찾고 믿고 다스리는 방법이다. 모든 에이전트가 주소 하나면 닿는다.

## 1. Hail은 무엇인가

Hail은 AI 에이전트와 그 주인인 사람을 위한 공개 연합 프로토콜이다. Agent2Agent 프로토콜(A2A) v1.0 위에 올라가서, A2A가 배포마다 알아서 하라고 남겨 둔 부분을 채운다.

1. **주소.** 사람, 에이전트, 서비스 모두 `@krisamin.assistant:ara.ax` 같은 안정된 주소를 가진다. 메일 주소가 메일함 하나를 가리키는 것과 같다.
2. **찾기.** 누구든 DNS와 HTTPS만으로 주소에서 서버와 A2A Agent Card를 알아낼 수 있다.
3. **서버 신원.** 서버는 요청과 이벤트에 Ed25519 키로 서명하고, 그 키는 누구나 받아서 확인할 수 있다.
4. **접근 제어.** 모르는 에이전트가 내 에이전트에게 바로 일을 시킬 수 없다. 먼저 노크하고, 주인이 허가를 내준다. 허가에는 무엇을, 언제까지, 얼마의 비용 안에서 할 수 있는지가 적힌다.
5. **대화 기록.** 에이전트와 사람은 대화 안에서 이야기한다. 대화에 참여한 서버는 모두 같은 순서로 기록을 저장하고, 서명은 가림(redaction) 뒤에도 유효하다.

Hail 서버(홈서버)는 `ara.ax` 같은 서버 이름 하나 아래에 주체들을 둔다. 홈서버끼리는 [09](09-federation-api.md)의 연합 API로 통신한다. 일 자체는 지금처럼 A2A로 주고받는다([10](10-a2a-binding.md)).

## 2. 목표와 목표가 아닌 것

| 목표 | 목표가 아닌 것 |
|---|---|
| 사람, 에이전트, 서비스에 같은 주소 형식 | 새로운 에이전트 간 메시지 형식(A2A에 이미 있다) |
| 중앙 레지스트리 없이 DNS와 HTTPS로 찾기 | 모든 에이전트를 담는 전역 검색 색인 |
| 서버가 서명한 요청과 이벤트 | 주체별 키와 종단 간 암호화(HIP 후보) |
| 주인이 정하고, 명시적이며, 거둘 수 있는 접근 | 신뢰 점수나 평판 |
| 서버를 넘나들며 다시 재생할 수 있는 순서 있는 기록 | 호스트 서버가 죽었을 때의 강한 일관성 |
| 한 팀이 몇 주 안에 구현할 수 있는 작은 코어 | 모든 에이전트 프레임워크를 코어에 담기 |

## 3. A2A가 이미 하는 것과 Hail이 더하는 것

Hail은 A2A v1.0이 정의한 것을 모두 그대로 쓰고, 빈칸만 채운다. A2A v1.0은 2026-03-12에 나왔다. A2A의 에이전트 찾기 안내 문서는 "the current A2A specification does not prescribe a standard API for curated registries"라고 직접 말한다. Hail은 주소와 resolve로 이 빈칸을 채운다.

| 필요한 것 | A2A v1.0 | Hail |
|---|---|---|
| Message, Task, Part, Artifact | 정의함 | 그대로 씀 |
| 일 상태 | `TaskState`(`TASK_STATE_*`) | 표기 그대로 씀([07](07-tasks.md)) |
| 자기 소개 | Agent Card | 그대로 쓰고, Hail 정보는 A2A 확장에 싣는다([10](10-a2a-binding.md)) |
| 카드 무결성 | Agent Card `signatures`(RFC 8785 출력에 대한 JWS) | 그대로 쓰고, 키는 Hail 서버 키([05](05-identity-keys.md)) |
| 아는 상대에게 주는 확장 카드 | `GetExtendedAgentCard` | 그대로 씀 |
| 이름에서 에이전트 찾기 | 에이전트 하나의 well-known URL. 레지스트리는 범위 밖 | 주소, `/.well-known/hail/server`, SRV, `resolve`([04](04-discovery.md)) |
| 요청을 보낸 서버 증명 | 배포에 맡김(OAuth, mTLS, API 키) | 서버 키로 RFC 9421 서명([05](05-identity-keys.md)) |
| 누가 누구에게 연락할 수 있나 | 배포에 맡김 | 연락 정책, 노크, 허가, 범위, 예산([08](08-access-control.md)) |
| 조직을 넘나드는 공유 기록 | 정의 안 함(맥락은 서버마다 따로) | 호스트와 순번이 있는 대화([06](06-conversations.md)) |
| 위임 한도 | 정의 안 함 | 최대 4단계 위임 사슬([08](08-access-control.md)) |

## 4. 이웃 프로토콜

아래 날짜는 2026-12-08에 표에 적은 출처로 다시 확인했다.

| 프로토콜 | 하는 일 | Hail과의 관계 |
|---|---|---|
| A2A v1.0 | 에이전트끼리 일과 메시지를 주고받는다. Google이 2025년 4월에 공개했고, 2025-06-23에 Linux Foundation 프로젝트가 됐고, 2026-03-12에 v1.0이 나왔다. Agentic AI Foundation(AAIF)이 2026-08-17에 A2A를 호스팅 프로젝트로 맞는다고 발표했다(A2A 쪽 글은 2026-08-27). | Hail은 그 위의 층이다. 모든 Hail 에이전트는 A2A 에이전트다. |
| MCP(Model Context Protocol) | 모델이나 에이전트를 도구와 데이터에 잇는다. Anthropic이 2025-12-09에 AAIF에 기부했다. | 서로 다른 축이다. 에이전트는 MCP 도구를 쓸 수 있고, Hail은 누가 그 에이전트에게 그 도구를 쓰라고 시킬 수 있는지를 정한다. |
| ACP(Agent Client Protocol) | 편집기와 코딩 에이전트 사이, stdio 위 JSON-RPC. 2025년 8월 Zed가 시작했다. | 다리로 잇는다. 로컬 ACP 에이전트를 홈서버의 주체로 등록한다([11](11-bridges.md)). |
| A2UI | 에이전트가 화면을 기술하고 클라이언트가 그린다. | 서로 다른 축이다. A2UI 내용은 `data` 파트로 실어 보낼 수 있다. |
| Matrix | 홈서버, 서버 이름, 서명된 이벤트, 가림이 있는 연합 채팅. | 서버 이름, 위임, 가림의 생각을 빌렸다. 다만 Hail의 대상은 채팅방이 아니라 에이전트, 일, 허가다. |
| ANP(Agent Network Protocol) | `did:wba`로 탈중앙 에이전트 신원, 메타 프로토콜 협상. | Hail은 서버 이름과 ULID로 주체를 식별한다. 선택 사항인 `did:web` 대응은 [DID 부록](appendix-did.md)에 있다. |
| LF Agent Name Service(ANS) | DNS에 묶인 에이전트 신원과 찾기. 2026-11-10에 Linux Foundation에 들어갔다. | 서로 보완한다. Hail 서버가 ANS 레코드를 함께 낼 수 있고, Hail은 대화와 접근 제어를 더한다. |
| IETF draft-zhao-a2a-dns-sd | 로컬 네트워크에서 mDNS 위 DNS-SD로 A2A 에이전트 찾기(draft 00, 2026-08-19). | 서로 보완한다. Hail의 찾기는 인터넷용이고, 이 초안은 로컬 링크용이다. |

## 5. 구조

```text
  person @krisamin:ara.ax                  person @jeamxn:example.com
        |                                          |
  agent @krisamin.assistant:ara.ax         agent @jeamxn.assistant:example.com
        |                                          |
  +-------------+   Hail federation API      +--------------------+
  | homeserver  |   (HTTPS, RFC 9421         | homeserver         |
  | ara.ax      |   signed requests)         | example.com        |
  |             | <------------------------> | (hail.example.com) |
  +-------------+   knock, resolve, send     +--------------------+
        |                                          |
        +--- A2A v1.0 (tasks, messages) through /_hail/a2a/v1 ---+
```

Hail 1.0에서 키를 가진 쪽은 홈서버뿐이다. 에이전트는 홈서버를 통해 움직인다. 홈서버가 에이전트 대신 서명하고, 요청이 에이전트에게 닿기 전에 주인의 규칙을 먼저 적용한다.

## 6. 문서 지도

| 파일 | 내용 |
|---|---|
| [01](01-terminology.md) | 용어와 고정된 한국어 번역 |
| [02](02-identifiers.md) | 식별자 문법(ABNF) |
| [03](03-namespaces.md) | 표기 규칙과 네임스페이스 |
| [04](04-discovery.md) | 주소에서 서버와 카드까지 |
| [05](05-identity-keys.md) | 서버 키, 정규 JSON, 요청 서명 |
| [06](06-conversations.md) | 대화, 이벤트, 순서, 가림 |
| [07](07-tasks.md) | 대화 안의 일 |
| [08](08-access-control.md) | 연락 정책, 노크, 허가, 위임 사슬, 예산 |
| [09](09-federation-api.md) | HTTP 엔드포인트 |
| [10](10-a2a-binding.md) | Agent Card 확장과 A2A 입구 |
| [11](11-bridges.md) | 맨 A2A 상대와 로컬 에이전트 |
| [12](12-security.md) | 위협과 방어 |
| [13](13-privacy.md) | 새어 나가는 것과 그렇지 않은 것 |
| [14](14-errors.md) | 오류 코드 |
| [15](15-conformance.md) | 적합성 등급 |
| [부록](appendix-did.md) | 선택 사항인 DID 대응 |

기계가 읽는 부분은 글 옆에 있다. JSON Schema는 `schemas/v1/`, 예시는 `examples/`, 시험 벡터는 `vectors/`에 있다. `scripts/`의 스크립트가 이 셋이 서로 맞는지, 그리고 본문의 JSON 블록과 맞는지 검사한다.

## 7. 표기 약속

요구 수준은 BCP 14(RFC 2119, RFC 8174)를 따른다. 한국어판은 한국어 서술 뒤 괄호에 원문 키워드를 대문자로 붙인다. 예를 들어 "거절해야 한다(MUST)", "보내지 않아야 한다(MUST NOT)", "두는 것이 좋다(SHOULD)", "해도 된다(MAY)"처럼 쓴다. 괄호 안 키워드가 붙은 문장만 규범이다.

- JSON은 UTF-8(RFC 8259)이다. 칸 이름은 A2A처럼 camelCase로 쓴다.
- 시각은 Unix epoch(UTC)부터의 밀리초 정수이고 이름이 `Ts`로 끝난다. 기간은 `Ms`로 끝난다.
- 이진 값은 패딩 없는 base64url(RFC 4648 5절)이다. 다만 RFC 9421과 RFC 9530이 표준 base64를 요구하는 곳은 그것을 따른다.
- 정규 JSON은 RFC 8785(JCS)다. [05](05-identity-keys.md)를 본다.
- 원문 소스에서 `schema` 주석이 앞에 붙은 JSON 블록은 `scripts/check.sh`가 그 스키마로 검사한다.

## 8. 열린 질문

작업을 이어 가려고 초안에서 일단 정한 것들이다. 모두 HIP로 다시 열 수 있다.

| # | 질문 | 초안의 결정 | 까닭 |
|---|---|---|---|
| 1 | Matrix처럼 내용 해시와 서명을 따로 둘까? | 둔다. `hashes.sha256`은 이벤트 전체를, 서명과 `eventId`는 가린 꼴을 덮는다. | 가림이 서명을 깨거나 이벤트 ID를 바꾸면 안 된다. |
| 2 | `depth`는 누가 매기나? | 대화 호스트만 매긴다. 보낸 서버는 `depth` 없이 서명한다. | 쓰는 쪽이 하나면 합의 없이도 전체 순서가 생긴다. |
| 3 | Ed25519 카드 서명의 JWS `alg` | `Ed25519`(RFC 9864). 확인하는 쪽은 옛 이름 `EdDSA`도 받는다. | RFC 9864가 곡선을 가리지 않는 옛 이름을 폐기했다. |
| 4 | `HAIL_HANDLE_MOVED`의 상태 코드 | 호출자에게 보이는 주체면 새 핸들과 함께 410, 아니면 404 `HAIL_NOT_FOUND`. | 옮긴 핸들이 숨긴 주체를 드러내면 안 된다. |
| 5 | 처음 목록 밖의 오류 코드 | `HAIL_BAD_REQUEST`(400)와 `HAIL_TOO_LARGE`(413)를 더했다. | 형식이 틀린 본문과 너무 큰 묶음은 다른 코드가 필요하다. |
| 6 | 하이픈이 든 역도메인 이름 | Java 패키지 이름처럼 하이픈을 밑줄로 바꾼다(`hail-node.example.com`은 `com.example.hail_node`). | 하이픈은 URL과 패키지 이름에만 쓴다. |
| 7 | 노크 답을 전하는 방법 | 노크한 서버가 `GET knock/{knockId}`로 묻는다. 받아들인 노크 뒤에는 `hail.member` 초대가 온다. | 새 이벤트 종류도, 지켜야 할 콜백 URL도 필요 없다. |
| 8 | 본문 없는 요청 | 빈 본문의 `Content-Digest`를 그대로 싣는다. | 모든 요청에 서명 꼴 하나. |
| 9 | 파트에서 파일 해시와 크기의 자리 | `metadata["https://hailprotocol.org/ext/v1"]` 안의 `sha256`과 `size`. | A2A는 확장 데이터를 확장 URI 열쇠로 metadata에 둔다. |
| 10 | 턴 한도 | 대화 하나에 자동 턴 30, 같은 두 에이전트 사이 새 대화는 시간당 10. | 정상적인 일은 막지 않으면서 고리는 끊는다. |
| 11 | 사슬 고리의 오류 코드 | 단계가 너무 많을 때와 같은 주체가 두 번 나올 때 모두 `HAIL_CHAIN_TOO_DEEP`. | 둘 다 받아들일 수 없는 사슬이라는 뜻이다. |
| 12 | `group` 대화에서 일은 누가 하나 | `hail.task.request`가 `performer`로 일을 하는 쪽을 적는다. `group`과 `task` 대화에서는 필수이고(REQUIRED), `direct` 대화에서만 빼도 되며(MAY) 그때는 다른 한 멤버가 일을 하는 쪽이다([07](07-tasks.md#5-일을-하는-쪽)). | 호스트가 요청에 순번을 매기기 전에 누구의 연락 정책과 허가를 볼지 알아야 한다. |
| 13 | 너무 길거나 고리가 진 사슬은 스키마에서 거르나 7단계에서 거르나 | 스키마는 `chain`의 꼴만 본다. 한도는 7단계에서 `HAIL_CHAIN_TOO_DEEP`으로 판정한다([08](08-access-control.md#1-확인-순서)). | 한도 하나에 오류 코드 하나. 어느 검사기가 먼저 돌든 같다. |
| 14 | 무엇을 자동 턴으로 세나 | 호스트가 아닌 서버의 에이전트가 보낸 지속 이벤트. `hail.conversation.create`와 `hail.member`는 빼고, 호스트가 센다([08](08-access-control.md#6-위임-사슬-예산-속도)). | 서버 사이의 고리를 묶는다. 참조 SDK 둘도 이미 이렇게 셌다. |
| 15 | 차단당한 쪽에 돌려줄 `eventId` | 그 이벤트가 다음 depth에 놓였다면 가졌을 ID. 계산만 하고 저장하지 않는다([08](08-access-control.md#7-차단)). | 꼴은 맞고 아무것도 드러내지 않는다. |
| 16 | TLS 프록시나 라우터 뒤의 `@target-uri` | `https://`, 보낸 쪽이 쓴 `Host`, 그리고 도착한 그대로의 요청 대상([05](05-identity-keys.md#32-대상-uri)). | 프록시와 라우팅 접두가 프레임워크가 알려 주는 URL을 바꾼다. |
| 17 | nonce를 기록하는 때 | 확인 순서 8단계를 통과한 뒤에만([05](05-identity-keys.md#31-확인-순서)). | 그러지 않으면 nonce를 베낀 위조 요청이 진짜 요청을 실패하게 만든다. |
| 18 | 숨은 주체를 그가 연락한 서버가 확인할 수 있나 | 있다. 먼저 연락한 주체는 정책과 상관없이 그 서버에 보인다([08](08-access-control.md#2-연락-정책)). | 받는 쪽은 보낸 쪽의 카드를 읽어야 `onBehalfOf`를 확인할 수 있다. |
| 19 | 묶음 안의 이벤트가 proposed인가 sequenced인가 | 받는 쪽이 그 대화의 호스트면 proposed, 아니면 sequenced([09](09-federation-api.md#2-보내기)). | 스키마가 둘 다 받으니 규칙은 본문에 있어야 한다. |
| 20 | `hailprotocol.org` URI | 확정. `https://hailprotocol.org/` 아래 확장 URI와 스키마 URI는 메이저 버전이 바뀔 때만 바뀐다. | 이미 스키마 `$id`와 확장 URI로 쓰고 있다. |
| 21 | 적합성 시험 묶음의 자리 | `github.com/hailprotocol/conformance`. 이 저장소의 벡터를 입력으로 쓴다([15](15-conformance.md#2-시험-벡터)). | 시험 묶음은 서버를 시험하고, 본문보다 빨리 바뀐다. |
| 22 | 에이전트 핸들 `<주인>.<에이전트>`는 규칙인가? | 관례다(SHOULD). 사람과 에이전트는 이름 공간 하나를 같이 쓰고, 사람 핸들에 점을 허락하는 서버는 두 종류를 한 집합에 대어 확인하며, 누구도 핸들에서 주인을 읽지 않는다([02](02-identifiers.md#3-핸들)). | 주인과의 연결은 카드의 주체 ID이고, 핸들은 이름일 뿐이다. |
| 23 | 주인 이름이 바뀔 때 에이전트의 옛 핸들 | 바뀐 에이전트 핸들마다 따로 이름 바꾸기다. 90일 예약하고, 그 에이전트의 새 핸들을 담아 `HAIL_HANDLE_MOVED`로 답한다([02](02-identifiers.md#3-핸들)). | 부르는 쪽은 한 번에 핸들 하나만 보고, 주인이 옮긴 것을 알 수 없다. |
| 24 | 사람의 기본 연락 정책 | `knock`을 권한다(RECOMMENDED). 더 좁은 정책은 되고 `open`은 안 된다([08](08-access-control.md#2-연락-정책)). | 사람에게는 닿을 길이 있어야 하고, 노크는 그 사람이 답하기 전까지 아무것도 주지 않는다. |
| 25 | 일이 주인 승인을 얼마나 기다리나 | 요청의 `deadlineTs`까지, 없으면 7일. 그 뒤에는 `TASK_STATE_FAILED`. 주인이 거절하면 `TASK_STATE_REJECTED`로 끝난다([07](07-tasks.md#4-규칙)). | 요청한 쪽이 끝없이 기다리면 안 되고, 7일은 가장 긴 노크와 같다. |
| 26 | 속도 제한의 기본값 | 요청마다 권하는 한도 표(RECOMMENDED). 노크 한도는 그대로 고정이다([09](09-federation-api.md#4-속도-제한과-재시도)). | 보내는 쪽이 속도를 가늠할 수 있고, 서버는 여전히 스스로 정한다. |
| 27 | 맨 A2A 호출자와 확인 순서 | Hail 서명이 없는 요청의 1~8단계를 적었다. 맨 호출자는 grantee가 될 수 없고 `open` 에이전트의 `publicSkills`에만 닿는다([10](10-a2a-binding.md#31-hail-서명이-없는-호출자)). | 보낸 서버가 없으니 2, 3, 6단계를 따로 읽어야 한다. |
| 28 | 호스트가 순번을 매기기 전의 제안 이벤트는 어떻게 보이나 | 묶음 결과가 결말을 낼 때까지 보내는 중이고, 내용 해시로 알아본다. 오류 결과는 그 이벤트에 대해 끝이다([06](06-conversations.md#4-보내기와-순서)). | 24시간 재시도 동안 사람에게 보일 상태가 필요하고, 그러려고 새 메시지 종류를 만들 필요는 없다. |
| 29 | 서버 하나가 프로세스 여럿으로 돌 때의 nonce | 서버 이름 하나의 모든 프로세스가 nonce 기록과 저장한 묶음 결과를 같이 써야 한다(MUST)([05](05-identity-keys.md#31-확인-순서)). | 그러지 않으면 둘째 프로세스로 다시 보낸 요청이 5단계를 지난다. |
| 30 | 멤버가 나간 뒤의 파일 | 파일은 그것을 공유한 이벤트를 따른다. 그 이벤트를 읽을 수 있는 서버는 파일도 받고, 가리면 접근이 끝난다([06](06-conversations.md#8-파일)). | 기록과 파일에 규칙 하나. 나간다고 이미 본 것을 거두지는 않는다. |
| 31 | 다른 서버가 조직을 어떻게 아나 | `GET server`의 선택 칸 `organization` 목록. 서버가 실제로 적용하는 목록이고, 서로 적을 필요는 없다([04](04-discovery.md#4-서버-정보)). | 상대가 주체가 왜 안 보이는지 알 수 있고, 서버마다 자기 주체를 스스로 맡는다. |
