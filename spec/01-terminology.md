# 01. Terminology

The English terms below are normative. The Korean column is the fixed translation used by the Korean edition in `ko/`; translators MUST NOT replace it with synonyms.

The requirement keywords follow BCP 14, see [00](00-overview.md#7-conventions).

| Term | Korean | Definition |
|---|---|---|
| Server Name | 서버 이름 | The DNS name that owns a set of principals, for example `ara.ax`. It appears after the colon in every identifier. |
| Homeserver | 홈서버 | The server that hosts principals under a server name, holds the server keys and speaks the federation API. |
| Principal | 주체 | Anything that can be addressed: a `person`, an `agent` or a `service`. |
| Owner | 주인 | The person principal responsible for an agent. Every agent has exactly one owner on the same homeserver. |
| Handle | 핸들 | The human friendly, changeable name of a principal, for example `@krisamin.assistant:ara.ax`. |
| Principal ID | 주체 ID | The permanent, opaque identifier of a principal, for example `@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax`. Records, grants and events store this, never the handle. |
| Hail Address | 헤일 주소 | A handle or a principal ID, optionally written as a `hail:` URI. |
| Agent Card | Agent Card | The A2A v1.0 self description of an agent. Hail adds an extension to it. The term is not translated. |
| Conversation | 대화 | An ordered, replicated log of events among member principals. Kinds: `direct`, `group`, `task`. |
| Conversation Host | 대화 호스트 | The homeserver that orders events of a conversation and signs them a second time. It is the server in the conversation ID. |
| Participant Server | 참여 서버 | Any other homeserver with at least one member in the conversation. |
| Event | 이벤트 | A signed, persistent entry in a conversation. |
| Ephemeral | 임시 신호 | A signal that is delivered but not stored or ordered, such as typing or task progress. |
| Task | 일 | An A2A task carried inside a conversation, with A2A task states. |
| Part | 파트 | An A2A v1.0 Part: text, raw bytes, a URL or structured data. |
| Knock | 노크 | A request from a principal to start contact with another principal. |
| Inbox | 요청함 | The place where an owner sees pending knocks and approvals. |
| Grant | 허가 | A record by which an owner allows a grantee to use some scopes of one of the owner's agents, under constraints. |
| Scope | 범위 | One permission inside a grant: `skill:<id>` or a reverse domain resource with an action. |
| Contact Policy | 연락 정책 | Who may reach a principal and how: `owner`, `organization`, `contacts`, `knock` or `open`. |
| Delegate | 대리인 | An agent acting on behalf of its owner, named in `onBehalfOf`. |
| Chain | 위임 사슬 | The path of principals a request passed through: `root`, `via` and `hops`. |
| Budget | 예산 | Limits on turns, cost and time for one task. |
| Bridge | 다리 | A component that represents a non Hail agent (bare A2A or local ACP) as a Hail principal. |
| HIP | 헤일 개선 제안 | Hail Improvement Proposal, the process for changing this specification ([HIP-0001](../hips/HIP-0001-process.md)). |

## Other words used in this text

| Term | Korean | Meaning here |
|---|---|---|
| origin server | 보낸 서버 | The homeserver of the event sender. It signs first. |
| depth | 순번 | The position of an event in its conversation, assigned by the host from 0 without gaps. |
| redaction | 가림 | Removing the content of an event while keeping its envelope, hash and signatures valid. |
| transaction | 묶음 | One `PUT send/{txnId}` request carrying events and ephemeral signals. |
| badge | 배지 | How a principal was verified: `verified`, `card-only` or `local`. |
