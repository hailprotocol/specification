# 03. 표기와 네임스페이스

Hail의 이름은 모두 몇 가지 표기 규칙 가운데 하나를 따른다. 그래서 문자열의 생김새만 보고도 어디에 속하는 이름인지 알 수 있다.

## 1. 표기 규칙

| 규칙 | 적용 대상 | 예 |
|---|---|---|
| `hailprotocol`은 한 단어이고 절대 쪼개지 않는다 | 도메인, GitHub 조직, 패키지 이름 | `hailprotocol.org`, `github.com/hailprotocol`, crate `hailprotocol` |
| 소문자 `hail` | 와이어 이름: 이벤트 종류, 범위, URI 스킴 | `hail.message`, `hail:` |
| 대문자와 밑줄의 `HAIL_` | 오류 코드 | `HAIL_NOT_FOUND` |
| HTTP 헤더 꼴의 `Hail-` | HTTP 헤더 이름 | `Hail-Origin`, `Hail-Destination` |
| `/_hail/` | 연합 API의 HTTP 경로 접두 | `/_hail/federation/v1/keys` |
| camelCase | A2A와 같은 JSON 칸 이름 | `onBehalfOf`, `originTs` |
| 하이픈 | URL과 패키지 이름 안에서만 | `/.well-known/hail/server`, `rust-sdk`, `hailprotocol-core` |
| 밑줄 | 식별자의 한 마디 안에서만 | `hail.task.status`는 점으로 나누고, `HAIL_BAD_EVENT`는 밑줄로 낱말을 잇는다 |
| 점 | 계층에만 | `com.example.calendar` |

`hailprotocol` 조직 안의 저장소 이름에는 접두를 붙이지 않는다. `specification`, `rust-sdk`, `typescript-sdk`, `conformance`, `demo`, `website`다. 패키지는 crates.io에서 `hailprotocol`과 `hailprotocol-<부품>`, npm에서 `@hailprotocol/<부품>`으로 쓴다.

## 2. 이름의 주인

| 이름 종류 | 코어(이 스펙) | 제안 단계(예: HIP 42) | 회사나 제품 확장 |
|---|---|---|---|
| 지속 이벤트 종류 | `hail.message`, `hail.task.request` | `hail.hip42.reaction` | `ax.ara.calendar.proposal`, `com.example.note` |
| 임시 신호 종류 | `hail.typing`, `hail.receipt` | `hail.hip42.presence` | `ax.ara.cursor` |
| Agent Card 확장 | `https://hailprotocol.org/ext/v1` | `https://hailprotocol.org/ext/hip42` | `https://ara.ax/ext/hail-calendar/v1` |
| 범위 | `skill:<id>`(어떤 A2A 스킬 ID든) | `hail.hip42.thing:read` | `ax.ara.calendar.freebusy:read` |
| 오류 코드 | `HAIL_NOT_FOUND` | `HAIL_HIP42_NO_REACTIONS` | `AX_ARA_QUOTA` |
| HTTP 경로 | `/_hail/federation/v1/...`, `/_hail/a2a/v1/...` | `/_hail/hip42/v1/...` | `/_hail/` 아래가 아닌 곳 |
| Well-known | `/.well-known/hail/server` | 허용 안 함 | 허용 안 함 |
| JSON Schema | `https://hailprotocol.org/schema/v1/<이름>.json` | `https://hailprotocol.org/schema/hip42/<이름>.json` | 주인의 도메인 |
| 파트 metadata 열쇠 | `https://hailprotocol.org/ext/v1` | `https://hailprotocol.org/ext/hip42` | 주인의 확장 URI |

규칙:

1. `hail.`이나 `HAIL_`로 시작하는 이름과 `/_hail/` 아래 경로는 이 스펙과 받아들여진 HIP만 쓴다. 구현은 새 코어 이름을 만들지 않아야 한다(MUST NOT).
2. 논의 중인 제안은 HIP 번호 N을 넣어 `hail.hip<N>.`(오류 코드는 `HAIL_HIP<N>_`)을 쓴다. HIP가 받아들여지면 이름이 코어로 옮겨 가고, 제안 단계 이름은 한 메이저 버전 동안 별칭으로 남는다.
3. 그 밖의 모든 쪽은 자기가 가진 도메인의 역도메인 이름을 쓴다. 도메인 레이블의 하이픈은 Java 패키지 관례처럼 밑줄로 바꾼다(`hail-node.example.com`은 `com.example.hail_node`).
4. 받는 쪽은 모르는 이벤트 종류, 내용 칸, 임시 신호 종류를 버리지 않고 저장하고 전달해야 하며, 해시에도 넣어야 한다(MUST). 화면에 보여 주지 않는 것은 괜찮다(MAY).

## 3. 이름 속의 버전

| 자리 | 꼴 | 예 |
|---|---|---|
| 스펙 | `major.minor` | `1.0` |
| HTTP API | 경로의 `/v<major>` | `/_hail/federation/v1/` |
| 대화 규칙 | `hail.conversation.create` 안의 정수 문자열 | `"version": "1"` |
| 확장 URI와 스키마 | 끝의 `/v<major>` | `https://hailprotocol.org/ext/v1` |

버전을 어떻게 맞추는지는 [15](15-conformance.md)에 있다.
