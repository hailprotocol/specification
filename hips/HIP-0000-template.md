# HIP-NNNN: Title

| Field | Value |
|---|---|
| HIP | NNNN (assigned by an editor) |
| Title | Short title |
| Author | Name, contact |
| Status | Draft |
| Type | Core, Process or Informational |
| Created | YYYY-MM-DD |
| Requires | HIPs this depends on, or none |
| Replaces | HIPs this replaces, or none |

## Summary

One paragraph: what changes and for whom.

## Motivation

What problem does this solve? Why can it not be done with an extension in a reverse domain namespace?

## Specification

The exact change, written with BCP 14 keywords. While the HIP is a draft, new names use the `hail.hip<N>.` prefix, error codes `HAIL_HIP<N>_`, paths `/_hail/hip<N>/v1/` and schemas under `https://hailprotocol.org/schema/hip<N>/`, where N is the HIP number without leading zeros.

## Compatibility

What happens when a server that implements this talks to one that does not.

## Security and privacy

New threats, and how they are handled. Refer to [spec/12](../spec/12-security.md) and [spec/13](../spec/13-privacy.md).

## Test vectors and schemas

Which files under `vectors/`, `schemas/` and `examples/` are added or changed.

## Alternatives

What else was considered and why it was not chosen.

## Implementations

Links to implementations, at least one before the HIP can be accepted.
