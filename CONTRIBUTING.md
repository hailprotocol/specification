# Contributing to Hail

Thank you for helping. This file covers how to propose changes and the style rules every change follows.

## Kinds of change

| Change | How |
|---|---|
| Typos, wording, broken links, clearer examples | Pull request |
| A question or a problem in the protocol | Issue |
| A new feature, a new event type, a change to any MUST | A HIP ([HIP-0001](hips/HIP-0001-process.md)) |
| Translation fixes in `ko/` | Pull request; the English text decides the meaning |

## Before you open a pull request

```sh
npm ci
sh scripts/check.sh
```

- If you change anything that a test vector depends on, edit `scripts/gen-vectors.mjs`, then run `node scripts/gen-vectors.mjs` and `node scripts/sync-docs.mjs`. Never edit `vectors/` by hand.
- If you change a schema, add at least one valid and one invalid example under `examples/`.
- A change to `spec/` needs the same change in `ko/spec/`, or an issue that tracks the translation.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/) in English, for example `spec(08): allow acceptOnce for knocks`.

## Writing style

These rules apply to the English and the Korean text, to schemas, to commit messages and to pull request descriptions. `scripts/check.sh` enforces the character rules.

1. Do not use these characters: middle dot (U+00B7), em dash (U+2014), en dash (U+2013), horizontal bar (U+2015), horizontal ellipsis (U+2026). Use commas, parentheses, colons or a new sentence instead. Use `to` or a hyphen for ranges.
2. Write requirements with the BCP 14 keywords in capitals. Do not use them in capitals for anything else.
3. Keep names as [spec/03](spec/03-namespaces.md) defines them. `hailprotocol` is never split.
4. Prefer a short table over a long paragraph when comparing things.
5. Write non ASCII text as literal UTF-8, never as `\u` escapes, and read the file again after saving.

## License of contributions

By contributing you agree that your contribution to the text is licensed under CC BY 4.0 and your contribution to code under the Apache License 2.0, as described in [README](README.md#license).
