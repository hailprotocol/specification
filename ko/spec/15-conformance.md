# 15. 적합성과 버전

## 1. 등급

| 등급 | 이 등급의 서버가 해야 하는 것(MUST) | 주로 쓰는 곳 |
|---|---|---|
| Hail Core | 찾기와 `resolve`([04](04-discovery.md)), 서버 키와 요청 서명([05](05-identity-keys.md)), 호스트와 참여 서버 양쪽으로서 `direct`와 `task` 대화와 쌍마다 하나인 `direct` 대화와 합침 tombstone([06](06-conversations.md)), 일([07](07-tasks.md)), 연락 정책, 노크, 허가, 사슬, 예산([08](08-access-control.md)), [09](09-federation-api.md)의 모든 엔드포인트, 카드 확장과 A2A 입구([10](10-a2a-binding.md)), [14](14-errors.md)의 모든 코드 | 모든 홈서버 |
| Hail Group | Hail Core에 더해, 설정, 초대, 내보내기, 만든 주체의 가림, `historyVisibility`, tombstone을 갖춘 `group` 대화 | 팀과 커뮤니티 서버 |
| Hail Bridge | Hail Core에 더해, 배지가 붙은 맨 A2A 상대와 로컬 에이전트([11](11-bridges.md)) | 기존 에이전트 앞에 서는 서버 |

클라이언트나 라이브러리는 자기가 구현한 부분에 대해 등급을 내세워도 된다(MAY). 예를 들어 서명과 이벤트만 확인하는 라이브러리는 "Hail Core verifier"라고 할 수 있다.

## 2. 시험 벡터

Hail Core 구현은 `vectors/`의 모든 값을 똑같이 만들어 내야 한다(MUST).

| 파일 | 확인하는 것 |
|---|---|
| `keys.json` | 레이블로 Ed25519 시험 키 만들기 |
| `jcs.json` | RFC 8785 출력. RFC 8785의 예시 포함 |
| `events.json` | 내용 해시, 보낸 서버와 호스트의 서명 입력, 서명, 이벤트 ID, 가림 |
| `request-signatures.json` | RFC 9421 서명 바탕, `Content-Digest`, 서명 |
| `card-signature.json` | Hail 서버 키로 한 A2A Agent Card JWS |
| `server-keys.json` | 스스로 서명한 키 문서 |
| `identifiers.json` | 종류별로 맞는 식별자와 틀린 식별자 |

벡터는 Node 구현이 만들고, 이 저장소에 있는 독립된 Python 구현이 확인한다. 더 큰 시험 묶음은 `github.com/hailprotocol/conformance`에 둘 예정이다.

## 3. 버전

| 대상 | 규칙 |
|---|---|
| 스펙 | `major.minor`. 마이너 버전은 선택 사항만 더한다. 메이저 버전은 호환을 깰 수 있다. |
| HTTP API | 경로의 메이저 버전(`/v1`). 서버는 여러 메이저를 나란히 받아도 된다(MAY). |
| 대화 규칙 | `hail.conversation.create`의 `version`, 정수 문자열. 대화가 사는 동안 바뀌지 않는다. |
| 협상 | 양쪽이 서로의 `GET server`를 읽고, 둘 다 적은 버전 가운데 가장 높은 것을 쓴다. 겹치는 버전이 없으면 요청은 `HAIL_UNKNOWN_VERSION`으로 실패한다. |
| 모르는 칸 | 저장하고 전달하며 해시에도 넣어야 한다(MUST)([03](03-namespaces.md)). |

확장 URI `https://hailprotocol.org/ext/v1`과 `https://hailprotocol.org/schema/v1/` 아래 스키마 URI는 메이저 버전이 바뀔 때만 바뀐다.
