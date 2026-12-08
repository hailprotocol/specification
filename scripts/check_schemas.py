#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Schema checks with the Python jsonschema package (second validator).

Mirrors scripts/check-schemas.mjs: metaschema check, examples, vector objects,
and typed JSON blocks in the documents. Needs 'jsonschema' (4.18 or later).
"""

import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://hailprotocol.org/schema/v1/"
failures = 0
passes = 0


def fail(msg):
    global failures
    failures += 1
    print("FAIL", msg)


def ok():
    global passes
    passes += 1


schemas = {}
for f in sorted((ROOT / "schemas/v1").rglob("*.json")):
    s = json.loads(f.read_text(encoding="utf-8"))
    rel = f.relative_to(ROOT / "schemas/v1").as_posix()
    try:
        Draft202012Validator.check_schema(s)
        ok()
    except Exception as e:  # noqa: BLE001
        fail(f"{rel}: {e}")
    schemas[BASE + rel] = s
registry = Registry().with_resources((k, Resource.from_contents(v)) for k, v in schemas.items())
print(f"schemas: {len(schemas)} pass the 2020-12 metaschema")


def validator(name):
    return Draft202012Validator({"$ref": BASE + name + ".json"}, registry=registry)


def first_error(v, obj):
    errs = sorted(v.iter_errors(obj), key=lambda e: e.path)
    return errs[0].message[:300] if errs else None


def must(name, obj, where, expect=True):
    err = first_error(validator(name), obj)
    if expect and err:
        fail(f"{where}: should pass: {err}")
    elif not expect and err is None:
        fail(f"{where}: should fail but passed")
    else:
        ok()


for kind in ("valid", "invalid"):
    for d in sorted((ROOT / "examples" / kind).iterdir()):
        for f in sorted(d.glob("*.json")):
            must(d.name, json.loads(f.read_text(encoding="utf-8")), f.relative_to(ROOT).as_posix(), kind == "valid")


def vec(n):
    return json.loads((ROOT / "vectors" / n).read_text(encoding="utf-8"))


for c in vec("events.json")["cases"]:
    must("event", c["finalEvent"], f'vectors/events.json {c["name"]} finalEvent')
    must("proposed-event", c["proposedEvent"], f'vectors/events.json {c["name"]} proposedEvent')
for c in vec("request-signatures.json")["cases"]:
    if c["body"]:
        must("transaction", json.loads(c["body"]), f'vectors/request-signatures.json {c["name"]} body')
must("agent-card", vec("card-signature.json")["signedCard"], "vectors/card-signature.json signedCard")
must("keys", vec("server-keys.json")["document"], "vectors/server-keys.json document")

ids = vec("identifiers.json")
for expect, table in ((True, ids["valid"]), (False, ids["invalid"])):
    for kind, items in table.items():
        v = Draft202012Validator({"$ref": BASE + "common.json#/$defs/" + kind}, registry=registry)
        for s in items:
            good = v.is_valid(s)
            if good != expect:
                fail(f"identifiers {kind} {s}: expected {expect}")
            else:
                ok()

block_re = re.compile(r"(?:<!--\s*schema:\s*([a-z0-9./-]+)(?:\s*;[^>]*)?\s*-->\s*\n)?```json\n(.*?)\n```", re.S)
blocks = typed = 0
for sub in ("spec", "ko/spec", "hips", "ko/hips"):
    d = ROOT / sub
    if not d.exists():
        continue
    for f in sorted(d.rglob("*.md")):
        for m in block_re.finditer(f.read_text(encoding="utf-8")):
            blocks += 1
            rel = f.relative_to(ROOT).as_posix()
            try:
                obj = json.loads(m.group(2))
            except json.JSONDecodeError as e:
                fail(f"{rel}: JSON block does not parse: {e}")
                continue
            if m.group(1):
                typed += 1
                must(m.group(1), obj, f"{rel} block {m.group(1)}")
            else:
                ok()
print(f"documents: {blocks} JSON blocks, {typed} checked against a schema")
print(f"{passes} checks passed, {failures} failed")
sys.exit(1 if failures else 0)
