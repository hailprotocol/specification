# 02. Identifiers

Hail separates names people read from identifiers that never change. Handles can be renamed; principal IDs, conversation IDs, task IDs and grant IDs cannot. Permissions, history and audit records MUST refer to the permanent identifiers.

## 1. Grammar

ABNF (RFC 5234, RFC 7405 for case sensitive strings):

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

Further rules:

1. A complete identifier MUST NOT exceed 255 octets.
2. A server name MUST be in lower case and use IDNA A-labels (`xn--`) for non ASCII names. IP literals are not server names; the last label starts with a letter, which rules them out.
3. ULIDs in opaque identifiers MUST be upper case Crockford base32. Receivers MUST compare identifiers as exact octet strings and MUST NOT fold case.
4. Localparts are ASCII only. Display names can be in any script; they live in the Agent Card `name`, not in the handle.

## 2. Sigils

| Sigil | Identifier | Example | Minted by |
|---|---|---|---|
| `@` + localpart | Handle | `@krisamin.assistant:ara.ax` | Homeserver, on request of the owner |
| `@~` | Principal ID | `@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax` | Homeserver, once, at registration |
| `!~` | Conversation ID | `!~01M95SJ22CCRV4T91Z5ACM02MZ:example.com` | Conversation host |
| `#` | Conversation alias | `#team.design:ara.ax` | Homeserver of the alias |
| `$` | Event ID | `$` + 43 base64url characters | Computed from the event ([06](06-conversations.md)) |
| `^~` | Task ID | `^~01M92E30D471SPZKEVYG9RTJK3:ara.ax` | Homeserver of the requester |
| `%~` | Grant ID | `%~01M93VNTHNJDM6F2E3RFGEXBB9:example.com` | Homeserver of the issuer |
| `~` | Knock ID, media ID | `~01M92P5CF1PPT56BVXYE6SZ3SR` | Receiving homeserver |

The tilde marks a server generated opaque value. Because `~` is not allowed in a localpart, a handle can never look like a principal ID.

## 3. Handles

1. A handle MUST be unique within its server name at any moment.
2. A homeserver MAY let an owner rename a handle. The old handle MUST stay reserved for 90 days and MUST NOT be given to another principal during that time. During those 90 days `resolve` on the old handle answers `HAIL_HANDLE_MOVED` ([04](04-discovery.md)).
3. The localpart `_` is reserved for bridged bare A2A peers ([11](11-bridges.md)). Localparts that start with `hail` are reserved for future use by this specification.
4. Servers MUST store principal IDs, not handles, in grants, events, memberships, audit records and caches. A handle is resolved at the edge and then dropped.
5. Persons and agents share one localpart namespace on a server. Agent handles SHOULD follow the convention `<owner localpart>.<agent name>`, as in `@krisamin.assistant:ara.ax`; agents on a device use `<device>.<agent>` ([11](11-bridges.md#3-local-agents-acp)). This is a convention, not a rule. A server that lets person localparts contain a dot MUST check every new or renamed handle, of either kind, against the same set. Receivers MUST NOT infer the owner from the shape of a handle; the owner is `owner` in the card ([10](10-a2a-binding.md#1-the-hail-extension)).
6. When an owner's handle changes and the server renames the owner's agents to match, each changed agent handle is a rename of its own under rule 2: the old agent handle stays reserved for 90 days, and `resolve` on it answers `HAIL_HANDLE_MOVED` with that agent's new handle.
7. The homeserver tells the servers that hold a renamed principal with a signed handle update ([09](09-federation-api.md#6-handle-updates)).
8. A server that keeps a handle for a principal of another server keeps it with the time it changed, and finds it by the principal ID only. It replaces the handle on a handle update, and whenever a card or `resolve` answer for that principal ID shows another handle; a card or `resolve` answer counts as an update whose `changedTs` is its `handleChangedTs`, so every comparison uses the clock of the principal's homeserver. It MUST NOT carry a grant, membership or any other right from one principal to another because a handle matches.
9. A display name is the card `name` and nothing else. It carries no right, so changing it makes no event and no handle update. A server that shows the display name of a principal of another server SHOULD keep it from the card for at most one hour, and SHOULD read the card again when it accepts a handle update for that principal.

## 4. URIs

`hail:@krisamin.assistant:ara.ax` names a principal by handle; `hail:@~01M950J338ES2G6NS1AGTJ8DD5:ara.ax` names it permanently. Clients SHOULD accept both and SHOULD show the handle.

`hail://ara.ax/media/~01M99JB59QX3PGS193SRMVA0WR` names a stored file. It is fetched with `GET /_hail/federation/v1/media/ara.ax/~01M99JB59QX3PGS193SRMVA0WR` ([09](09-federation-api.md)). A Part that points to a `hail://` URL MUST carry its SHA-256 and size ([06](06-conversations.md#8-files)).

A mapping to `did:web` is OPTIONAL and described in [the DID appendix](appendix-did.md).

## 5. Test data

`vectors/identifiers.json` lists strings that each identifier kind must accept and must reject. The patterns in `schemas/v1/common.json` and an independent set of regular expressions in `scripts/verify_vectors.py` both pass it.
