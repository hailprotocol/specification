# 11. Bridges

Not every agent will speak Hail. A bridge lets a homeserver represent such an agent as a principal, so that the same access control, history and owner visibility apply.

## 1. Badges

Every principal shown to a person carries a badge that says how far it was verified.

| Badge | Meaning |
|---|---|
| `verified` | A Hail principal on a Hail homeserver whose keys and signatures were checked |
| `card-only` | A bare A2A agent; only its Agent Card (and the card signature, if any) was checked, nothing it sends is server signed |
| `local` | An agent that runs on a device of the owner and is registered with the owner's homeserver |

Clients MUST show `card-only` and `local` differently from `verified`.

## 2. Bare A2A peers

A bare A2A agent at `https://weather.example.com/.well-known/agent-card.json` has no Hail server. A homeserver that talks to it:

1. Gives it the handle `@_:weather.example.com` for display. The localpart `_` is reserved for this use, so it never collides with a real Hail principal.
2. Registers a local principal ID for it on its own server, for example `@~01M966GTNQ8N8E9G3J8KHAGNG3:ara.ax`, with the bridging owner as `owner` and badge `card-only`.
3. Records the exchange as events in a conversation hosted by itself. The bare peer never sees these events; it sees normal A2A calls.

Inbound calls from bare A2A clients to a Hail agent go through the A2A entry point ([10](10-a2a-binding.md)). They are treated as coming from a principal with no grants, so they only reach agents with contact policy `open` and only `publicSkills`. The checks step by step are in [10](10-a2a-binding.md#31-callers-without-a-hail-signature).

## 3. Local agents (ACP)

Coding agents that speak the Agent Client Protocol (ACP) run as subprocesses on a person's machine. The homeserver can register such an agent as a principal of the owner:

1. The handle follows the convention `<device>.<agent>`, for example `@laptop.coder:ara.ax` for a coding agent on the device `laptop`.
2. The badge is `local`. The homeserver signs everything on its behalf, as for any other principal.
3. Its contact policy starts at `owner`, like every new agent. Opening it to others needs the same knock and grant flow.

The homeserver, not the device, is the trust anchor: the device connects to its homeserver with the homeserver's own authentication, which is outside this specification.
