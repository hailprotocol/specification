# 02. 식별자

Hail은 사람이 읽는 이름과 절대 바뀌지 않는 식별자를 나눈다. 핸들은 바꿀 수 있지만 주체 ID, 대화 ID, 일 ID, 허가 ID는 바꿀 수 없다. 권한, 기록, 감사 기록은 바뀌지 않는 식별자를 가리켜야 한다(MUST).

## 1. 문법

ABNF(RFC 5234, 대소문자를 가리는 문자열은 RFC 7405):

```abnf
server-name   = *( label "." ) top-label [ ":" port ]
label         = let-dig [ *61( let-dig / "-" ) let-dig ]
top-label     = lc-alpha [ *61( let-dig / "-" ) let-dig ]
let-dig       = lc-alpha / DIGIT
lc-alpha      = %x61-7A                       ; a-z only
port          = 1*5DIGIT                      ; 1 to 65535

localpart     = 1*64( lc-alpha / DIGIT / "." / "_" / "-" )
opaque        = "~" ulid
ulid          = %x30-37 25crockford           ; first char 0-7 keeps it in 128 bits
crockford     = DIGIT / %x41-48 / %x4A-4B / %x4D-4E / %x50-54 / %x56-5A
                                              ; 0-9 A-Z without I L O U

handle        = "@" localpart ":" server-name
principal-id  = "@" opaque ":" server-name
conv-id       = "!" opaque ":" server-name
conv-alias    = "#" localpart ":" server-name
event-id      = "$" 43base64url               ; SHA-256, 32 bytes
task-id       = "^" opaque ":" server-name
grant-id      = "%" opaque ":" server-name
knock-id      = opaque
media-id      = opaque
base64url     = ALPHA / DIGIT / "-" / "_"

hail-uri      = %s"hail:" ( handle / principal-id / conv-id / conv-alias )
              / %s"hail://" server-name "/media/" media-id
```

규칙을 더하면 다음과 같다.

1. 식별자 전체는 255옥텟을 넘지 않아야 한다(MUST NOT).
2. 서버 이름은 소문자여야 하고(MUST), ASCII가 아닌 이름은 IDNA A-label(`xn--`)로 쓴다. IP 리터럴은 서버 이름이 아니다. 마지막 레이블이 글자로 시작해야 하므로 문법에서 걸러진다.
3. 불투명 식별자 안의 ULID는 대문자 Crockford base32여야 한다(MUST). 받는 쪽은 식별자를 옥텟 그대로 비교해야 하고(MUST), 대소문자를 접지 않아야 한다(MUST NOT).
4. 로컬파트는 ASCII만 쓴다. 표시 이름은 어떤 문자로 써도 되며, 핸들이 아니라 Agent Card의 `name`에 둔다.

## 2. 기호

| 기호 | 식별자 | 예 | 만드는 쪽 |
|---|---|---|---|
| `@` + 로컬파트 | 핸들 | `@krisamin.assistant:ara.ax` | 주인이 요청하면 홈서버가 |
| `@~` | 주체 ID | `@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax` | 등록할 때 홈서버가 한 번 |
| `!~` | 대화 ID | `!~01M95SJ22CCRV4T91Z5ACM02MZ:example.com` | 대화 호스트가 |
| `#` | 대화 별칭 | `#team.design:ara.ax` | 별칭의 홈서버가 |
| `$` | 이벤트 ID | `$` 뒤에 base64url 43자 | 이벤트에서 계산([06](06-conversations.md)) |
| `^~` | 일 ID | `^~01M92E30D471SPZKEVYG9RTJK3:ara.ax` | 요청한 쪽의 홈서버가 |
| `%~` | 허가 ID | `%~01M93VNTHNJDM6F2E3RFGEXBB9:example.com` | 허가를 낸 쪽의 홈서버가 |
| `~` | 노크 ID, 미디어 ID | `~01M92P5CF1PPT56BVXYE6SZ3SR` | 받는 홈서버가 |

물결표는 서버가 만든 불투명 값이라는 표시다. 로컬파트에는 `~`를 쓸 수 없으므로 핸들이 주체 ID처럼 보일 일이 없다.

## 3. 핸들

1. 핸들은 어느 순간에나 서버 이름 안에서 유일해야 한다(MUST).
2. 홈서버는 주인이 핸들 이름을 바꾸게 해도 된다(MAY). 옛 핸들은 90일 동안 예약해 두어야 하고(MUST), 그동안 다른 주체에게 주지 않아야 한다(MUST NOT). 이 90일 동안 옛 핸들에 대한 `resolve`는 `HAIL_HANDLE_MOVED`로 답한다([04](04-discovery.md)).
3. 로컬파트 `_`는 다리로 잇는 맨 A2A 상대용으로 예약한다([11](11-bridges.md)). `hail`로 시작하는 로컬파트는 이 스펙이 나중에 쓰려고 예약한다.
4. 서버는 허가, 이벤트, 멤버십, 감사 기록, 캐시에 핸들이 아니라 주체 ID를 저장해야 한다(MUST). 핸들은 경계에서 풀고 나서 버린다.
5. 한 서버 안에서 사람과 에이전트는 로컬파트 이름 공간 하나를 같이 쓴다. 에이전트 핸들은 `@krisamin.assistant:ara.ax`처럼 `<주인 로컬파트>.<에이전트 이름>` 관례를 따르는 것이 좋고(SHOULD), 기기에서 도는 에이전트는 `<기기>.<에이전트>`를 쓴다([11](11-bridges.md#3-로컬-에이전트acp)). 이것은 관례이지 규칙이 아니다. 사람 로컬파트에 점을 허락하는 서버는 새 핸들이나 바꾼 핸들을 종류와 상관없이 같은 집합에 대어 확인해야 한다(MUST). 받는 쪽은 핸들 모양에서 주인을 짐작하지 않아야 한다(MUST NOT). 주인은 카드의 `owner`다([10](10-a2a-binding.md#1-hail-확장)).
6. 주인의 핸들이 바뀌어 서버가 그 주인의 에이전트 핸들도 맞춰 바꾸면, 바뀐 에이전트 핸들 하나하나가 규칙 2의 이름 바꾸기다. 옛 에이전트 핸들은 90일 동안 예약되고, 그 핸들에 대한 `resolve`는 그 에이전트의 새 핸들을 담아 `HAIL_HANDLE_MOVED`로 답한다.
7. 홈서버는 이름을 바꾼 주체를 가진 서버들에 서명된 핸들 갱신으로 알린다([09](09-federation-api.md#6-핸들-갱신)).
8. 다른 서버 주체의 핸들을 가진 서버는 그 핸들이 바뀐 시각과 함께 두고, 주체 ID로만 찾는다. 핸들 갱신을 받았을 때와, 그 주체 ID의 카드나 `resolve` 답이 다른 핸들을 보일 때마다 핸들을 바꾼다. 카드나 `resolve` 답은 `handleChangedTs`를 `changedTs`로 가진 갱신으로 본다. 그래서 비교하는 시각은 모두 그 주체 홈서버의 시계다. 핸들이 같다는 이유로 허가, 멤버십이나 다른 권리를 한 주체에서 다른 주체로 옮겨서는 안 된다(MUST NOT).
9. 표시 이름은 카드의 `name` 하나뿐이다. 표시 이름에는 권리가 묶이지 않으므로 바꿔도 이벤트나 핸들 갱신을 만들지 않는다. 다른 서버 주체의 표시 이름을 보여 주는 서버는 카드에서 가져온 표시 이름을 길어야 1시간만 두는 것이 좋고(SHOULD), 그 주체의 핸들 갱신을 받아들이면 카드를 다시 읽는 것이 좋다(SHOULD).

## 4. URI

`hail:@krisamin.assistant:ara.ax`는 핸들로 주체를 가리키고, `hail:@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax`는 바뀌지 않게 가리킨다. 클라이언트는 둘 다 받고(SHOULD) 화면에는 핸들을 보여 주는 것이 좋다(SHOULD).

`hail://ara.ax/media/~01M99JB59QX3PGS193SRMVA0WR`는 저장된 파일을 가리킨다. 가져올 때는 `GET /_hail/federation/v1/media/ara.ax/~01M99JB59QX3PGS193SRMVA0WR`를 쓴다([09](09-federation-api.md)). `hail://` URL을 가리키는 파트는 SHA-256과 크기를 함께 실어야 한다(MUST)([06](06-conversations.md#8-파일)).

`did:web` 대응은 선택 사항(OPTIONAL)이며 [DID 부록](appendix-did.md)에 있다.

## 5. 시험 데이터

`vectors/identifiers.json`에는 식별자 종류마다 받아야 할 문자열과 거절해야 할 문자열이 있다. `schemas/v1/common.json`의 패턴과, `scripts/verify_vectors.py`에 따로 쓴 정규식이 모두 이 파일을 통과한다.
