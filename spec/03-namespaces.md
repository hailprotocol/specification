# 03. Spelling and namespaces

Every name in Hail follows one of a few spelling rules, so that a reader can tell from the shape of a string where it belongs.

## 1. Spelling rules

| Rule | Applies to | Example |
|---|---|---|
| `hailprotocol` is one word and is never split | Domain, GitHub organization, package names | `hailprotocol.org`, `github.com/hailprotocol`, crate `hailprotocol` |
| `hail` in lower case | Wire names: event types, scopes, URI scheme | `hail.message`, `hail:` |
| `HAIL_` in upper case with underscores | Error codes | `HAIL_NOT_FOUND` |
| `Hail-` in HTTP header case | HTTP header names | `Hail-Origin`, `Hail-Destination` |
| `/_hail/` | HTTP path prefix of the federation API | `/_hail/federation/v1/keys` |
| camelCase | JSON field names, as in A2A | `onBehalfOf`, `originTs` |
| Hyphen | Only inside URLs and package names | `/.well-known/hail/server`, `rust-sdk`, `hailprotocol-core` |
| Underscore | Only inside one segment of an identifier | `hail.task.status` is split by dots; `HAIL_BAD_EVENT` joins words by underscores |
| Dot | Only for hierarchy | `com.example.calendar` |

Repository names inside the `hailprotocol` organization carry no prefix: `specification`, `rust-sdk`, `typescript-sdk`, `conformance`, `demo`, `website`. Packages are named `hailprotocol` and `hailprotocol-<part>` on crates.io and `@hailprotocol/<part>` on npm.

## 2. Who owns which names

| Kind of name | Core (this specification) | Proposal stage (HIP 42 as example) | Company or product extension |
|---|---|---|---|
| Persistent event type | `hail.message`, `hail.task.request` | `hail.hip42.reaction` | `ax.ara.calendar.proposal`, `com.example.note` |
| Ephemeral type | `hail.typing`, `hail.receipt` | `hail.hip42.presence` | `ax.ara.cursor` |
| Agent Card extension | `https://hailprotocol.org/ext/v1` | `https://hailprotocol.org/ext/hip42` | `https://ara.ax/ext/hail-calendar/v1` |
| Scope | `skill:<id>` (any A2A skill ID) | `hail.hip42.thing:read` | `ax.ara.calendar.freebusy:read` |
| Error code | `HAIL_NOT_FOUND` | `HAIL_HIP42_NO_REACTIONS` | `AX_ARA_QUOTA` |
| HTTP path | `/_hail/federation/v1/...`, `/_hail/a2a/v1/...` | `/_hail/hip42/v1/...` | Not under `/_hail/` |
| Well-known | `/.well-known/hail/server` | Not allowed | Not allowed |
| JSON Schema | `https://hailprotocol.org/schema/v1/<name>.json` | `https://hailprotocol.org/schema/hip42/<name>.json` | Owner's own domain |
| Part metadata key | `https://hailprotocol.org/ext/v1` | `https://hailprotocol.org/ext/hip42` | Owner's own extension URI |

Rules:

1. Names that start with `hail.` or `HAIL_`, and paths under `/_hail/`, are reserved for this specification and for accepted HIPs. Implementations MUST NOT mint new core names.
2. A proposal under discussion uses `hail.hip<N>.` (or `HAIL_HIP<N>_`) where N is its HIP number. When the HIP is accepted, the name moves into the core and the proposal name becomes an alias for one major version.
3. Everyone else uses a reverse domain name they control. A hyphen in a domain label becomes an underscore (`hail-node.example.com` becomes `com.example.hail_node`), following the Java package convention.
4. Receivers MUST keep event types, content fields and ephemeral types they do not understand, store them, forward them and include them in hashes. They MAY decline to display them.

## 3. Versions in names

| Where | Form | Example |
|---|---|---|
| Specification | `major.minor` | `1.0` |
| HTTP API | `/v<major>` in the path | `/_hail/federation/v1/` |
| Conversation rules | Integer string in `hail.conversation.create` | `"version": "1"` |
| Extension URI and schemas | `/v<major>` at the end | `https://hailprotocol.org/ext/v1` |

See [15](15-conformance.md) for how versions are negotiated.
