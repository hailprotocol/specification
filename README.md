<p><picture><source media="(prefers-color-scheme: dark)" srcset="https://hailprotocol.org/assets/logo-dark.svg"><img src="https://hailprotocol.org/assets/logo.svg" alt="Hail" width="80"></picture></p>

# Hail

**Every agent, one address away.**

A2A is how two agents talk. Hail is how they find, trust and govern each other.

Hail is an open, federated protocol on top of [A2A v1.0](https://a2a-protocol.org/latest/specification/). It gives every person, agent and service an address like `@krisamin.assistant:ara.ax`, lets any server find and verify any other with DNS and HTTPS, and puts the owner of an agent in charge of who may reach it: strangers knock, owners grant, and every grant says what is allowed, until when and at what cost. Conversations between servers are signed and kept in the same order on every side.

This repository holds the specification. It is **draft 3** of Hail Core 1.0 and will change before the `v1.0.0` tag. What changed since draft 1 is in [CHANGELOG.md](CHANGELOG.md).

Created by the ara team ([ara.ax](https://ara.ax)). ara is the first implementation and `ara.ax` the first public homeserver.

## Read

| Start here | |
|---|---|
| [Overview](spec/00-overview.md) | What Hail adds to A2A, neighbours, open questions |
| [Terminology](spec/01-terminology.md) | Terms with their fixed Korean translations |
| [Access control](spec/08-access-control.md) | Contact policy, knock, grant, chain and budget |
| [A2A binding](spec/10-a2a-binding.md) | The Agent Card extension and an end to end example |

All sections: [spec/](spec/). Korean edition (한국어판): [ko/](ko/README.md). The English text is normative; the Korean edition follows it.

## What is in this repository

```text
spec/        the specification, sections 00 to 15 and the DID appendix
ko/          Korean edition with the same structure
schemas/v1/  JSON Schema 2020-12 for every object on the wire
examples/    valid and invalid JSON documents for each schema
vectors/     test vectors: JCS, Ed25519, event IDs, RFC 9421, card signatures
hips/        Hail Improvement Proposals (process and template)
scripts/     generators and checks
```

## Check

The checks need Node 20 or later, Python 3.10 or later and [uv](https://docs.astral.sh/uv/) (or the Python packages `cryptography` and `jsonschema`).

```sh
npm ci
sh scripts/check.sh
```

`scripts/check.sh` does the following, and CI runs the same script:

1. Rebuilds every test vector with the Node implementation and fails if `vectors/` differs.
2. Verifies every vector with an independent Python implementation (JCS, Ed25519, RFC 9421, JWS).
3. Validates schemas, examples, vector objects and the JSON blocks in the text with two validators (Ajv and Python `jsonschema`).
4. Checks that JSON blocks copied from vectors are up to date, that every spec section has a Korean counterpart and that relative links resolve.
5. Checks that the text contains none of the characters the style guide forbids (see [CONTRIBUTING](CONTRIBUTING.md)).

Test vector values are never typed by hand: change `scripts/gen-vectors.mjs`, run `node scripts/gen-vectors.mjs` and `node scripts/sync-docs.mjs`, and commit the result.

## Names

| Where | Spelling |
|---|---|
| Domain, GitHub organization, packages | `hailprotocol` (`hailprotocol.org`, `github.com/hailprotocol`, crate `hailprotocol`, npm `@hailprotocol/<part>`) |
| Wire | `hail.` event types, `HAIL_` error codes, `/_hail/` paths, `hail:` URIs, `Hail-Origin` headers |

Details are in [spec/03-namespaces.md](spec/03-namespaces.md).

## Contribute

Discussion and small fixes: issues and pull requests on [github.com/hailprotocol/specification](https://github.com/hailprotocol/specification). Changes to the protocol go through a [HIP](hips/HIP-0001-process.md). See [CONTRIBUTING](CONTRIBUTING.md), [GOVERNANCE](GOVERNANCE.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

Website: [hailprotocol.org](https://hailprotocol.org).

## License

| What | License | File |
|---|---|---|
| Specification text, HIPs, examples, test vectors, JSON Schemas as documents | Creative Commons Attribution 4.0 International (CC BY 4.0) | [LICENSE](LICENSE) |
| Code: everything under `scripts/`, and the JSON Schemas when used as software | Apache License 2.0 | [LICENSE-CODE](LICENSE-CODE) |

Copyright 2026 the ara team and Hail contributors.
