# 01. 용어

아래 영어 용어가 규범이다. 한국어 칸은 이 한국어판이 쓰는 고정 번역이고, 번역하는 사람이 비슷한 말로 바꾸지 않아야 한다(MUST NOT).

요구 수준 키워드는 BCP 14를 따른다. [00](00-overview.md#7-표기-약속)을 본다.

| 용어 | 한국어 | 정의 |
|---|---|---|
| Server Name | 서버 이름 | 주체 묶음을 가진 DNS 이름. 예: `ara.ax`. 모든 식별자의 콜론 뒤에 온다. |
| Homeserver | 홈서버 | 서버 이름 아래 주체를 두고, 서버 키를 갖고, 연합 API를 말하는 서버. |
| Principal | 주체 | 주소로 가리킬 수 있는 모든 것. `person`(사람), `agent`(에이전트), `service`(서비스). |
| Owner | 주인 | 에이전트를 책임지는 사람 주체. 에이전트마다 같은 홈서버에 주인이 정확히 하나 있다. |
| Handle | 핸들 | 사람이 읽기 좋고 바꿀 수 있는 주체 이름. 예: `@krisamin.assistant:ara.ax`. |
| Principal ID | 주체 ID | 바뀌지 않는 불투명 식별자. 예: `@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax`. 기록, 허가, 이벤트에는 핸들이 아니라 이것을 저장한다. |
| Hail Address | 헤일 주소 | 핸들 또는 주체 ID. `hail:` URI로 써도 된다. |
| Agent Card | Agent Card | 에이전트의 A2A v1.0 자기 소개. Hail은 여기에 확장을 더한다. 번역하지 않는다. |
| Conversation | 대화 | 멤버 주체들 사이의 순서 있는 복제 기록. 종류는 `direct`, `group`, `task`. |
| Conversation Host | 대화 호스트 | 대화의 이벤트 순서를 정하고 두 번째 서명을 하는 홈서버. 대화 ID에 적힌 서버다. |
| Participant Server | 참여 서버 | 대화에 멤버가 하나 이상 있는 다른 홈서버. |
| Event | 이벤트 | 대화에 남는 서명된 항목. |
| Ephemeral | 임시 신호 | 전달은 되지만 저장되거나 순서가 매겨지지 않는 신호. 입력 중 표시, 일 진행률 같은 것. |
| Task | 일 | 대화 안에서 오가는 A2A 일. 상태는 A2A 일 상태를 쓴다. |
| Part | 파트 | A2A v1.0 Part. 글, 날 바이트, URL, 구조화된 데이터 중 하나. |
| Knock | 노크 | 어떤 주체가 다른 주체와 연락을 시작하자고 보내는 요청. |
| Inbox | 요청함 | 주인이 대기 중인 노크와 승인 요청을 보는 곳. |
| Grant | 허가 | 주인이 받는 쪽에게 자기 에이전트의 일부 범위를 제약과 함께 쓰도록 허락한 기록. |
| Scope | 범위 | 허가 안의 권한 하나. `skill:<id>`, 또는 역도메인 자원과 동작. |
| Contact Policy | 연락 정책 | 누가 어떻게 주체에게 닿을 수 있는지. `owner`, `organization`, `contacts`, `knock`, `open`. |
| Delegate | 대리인 | 주인을 대신해 움직이는 에이전트. `onBehalfOf`에 주인이 적힌다. |
| Chain | 위임 사슬 | 요청이 거쳐 온 주체들의 경로. `root`, `via`, `hops`. |
| Budget | 예산 | 일 하나에 거는 턴, 비용, 시간의 한도. |
| Bridge | 다리 | Hail이 아닌 에이전트(맨 A2A나 로컬 ACP)를 Hail 주체로 나타내는 부품. |
| HIP | 헤일 개선 제안 | Hail Improvement Proposal. 이 스펙을 바꾸는 절차([HIP-0001](../hips/HIP-0001-process.md)). |

## 이 문서에서 쓰는 다른 말

| 용어 | 한국어 | 여기서의 뜻 |
|---|---|---|
| origin server | 보낸 서버 | 이벤트를 보낸 주체의 홈서버. 먼저 서명한다. |
| depth | 순번 | 대화 안에서 이벤트의 위치. 호스트가 0부터 빈틈없이 매긴다. |
| redaction | 가림 | 봉투, 해시, 서명은 유효하게 둔 채 이벤트 내용을 지우는 것. |
| transaction | 묶음 | 이벤트와 임시 신호를 싣는 `PUT send/{txnId}` 요청 하나. |
| badge | 배지 | 주체를 어디까지 확인했는지. `verified`, `card-only`, `local`. |
