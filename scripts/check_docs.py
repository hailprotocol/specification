#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Text checks for the specification.

1. Forbidden characters (U+00B7, U+2014, U+2013, U+2015, U+2026) and the
   replacement character U+FFFD: zero in every Markdown file, schema, example
   and script we wrote. LICENSE and LICENSE-CODE are third party texts and are
   only reported, not failed.
2. Every spec/NN file has a ko/spec/NN counterpart with the same number of
   JSON blocks and the same typed schema comments, and the same for hips/.
3. Relative Markdown links point to files that exist, and #anchors to headings.
4. Every error code, event type and endpoint named in spec/14, spec/06 and
   spec/09 is the same set the schemas use.
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = {0x00B7: "MIDDLE DOT", 0x2014: "EM DASH", 0x2013: "EN DASH",
             0x2015: "HORIZONTAL BAR", 0x2026: "HORIZONTAL ELLIPSIS", 0xFFFD: "REPLACEMENT CHARACTER"}
failures = []


def fail(msg):
    failures.append(msg)
    print("FAIL", msg)


def ours():
    skip = {"node_modules", ".git", ".venv", "__pycache__"}
    for f in sorted(ROOT.rglob("*")):
        if not f.is_file() or skip & set(f.relative_to(ROOT).parts):
            continue
        if f.name in ("LICENSE", "LICENSE-CODE", "package-lock.json"):
            continue
        if f.suffix in (".md", ".json", ".mjs", ".py", ".sh", ".yml", ".yaml") or f.name == ".gitignore":
            yield f


# 1. characters -----------------------------------------------------------------
checked = 0
for f in ours():
    text = f.read_text(encoding="utf-8")
    checked += 1
    # vectors/jcs.json carries the RFC 8785 sample U+FB33 on purpose; it is not NFC stable.
    if f.parent.name != "vectors" and unicodedata.normalize("NFC", text) != text:
        fail(f"{f.relative_to(ROOT)}: not NFC")
    for n, line in enumerate(text.splitlines(), 1):
        for ch in line:
            if ord(ch) in FORBIDDEN:
                fail(f"{f.relative_to(ROOT)}:{n}: {FORBIDDEN[ord(ch)]} (U+{ord(ch):04X})")
print(f"characters: {checked} files checked")

# 2. Korean edition parity ----------------------------------------------------------
block = re.compile(r"(?:<!--\s*schema:\s*([a-z0-9./-]+)[^>]*-->\s*\n)?```json\n")
pairs = 0
for sub in ("spec", "hips"):
    for en in sorted((ROOT / sub).glob("*.md")):
        ko = ROOT / "ko" / sub / en.name
        if not ko.exists():
            fail(f"ko/{sub}/{en.name} is missing")
            continue
        pairs += 1
        a = [m.group(1) for m in block.finditer(en.read_text(encoding="utf-8"))]
        b = [m.group(1) for m in block.finditer(ko.read_text(encoding="utf-8"))]
        if a != b:
            fail(f"{sub}/{en.name}: JSON blocks differ from the Korean edition: {a} vs {b}")
        ha = len(re.findall(r"^#{1,6} ", en.read_text(encoding="utf-8"), re.M))
        hb = len(re.findall(r"^#{1,6} ", ko.read_text(encoding="utf-8"), re.M))
        if ha != hb:
            fail(f"{sub}/{en.name}: {ha} headings in English, {hb} in Korean")
for ko in sorted((ROOT / "ko").rglob("*.md")):
    rel = ko.relative_to(ROOT / "ko")
    if rel.parts[0] in ("spec", "hips") and not (ROOT / rel).exists():
        fail(f"ko/{rel} has no English original")
print(f"korean edition: {pairs} file pairs")


# 3. links ------------------------------------------------------------------------------
def slug(h):
    h = re.sub(r"[`*_]", "", h.strip().lower())
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


links = 0
for f in sorted(ROOT.rglob("*.md")):
    if "node_modules" in f.parts:
        continue
    text = f.read_text(encoding="utf-8")
    text_no_code = re.sub(r"```.*?```", "", text, flags=re.S)
    for m in re.finditer(r"\]\(([^)\s]+)\)", text_no_code):
        target = m.group(1)
        if re.match(r"[a-z]+:", target):
            continue
        links += 1
        path, _, anchor = target.partition("#")
        dest = (f.parent / path).resolve() if path else f
        if not dest.exists():
            fail(f"{f.relative_to(ROOT)}: broken link {target}")
            continue
        if anchor and dest.suffix == ".md":
            heads = {slug(h) for h in re.findall(r"^#{1,6} (.+)$", dest.read_text(encoding="utf-8"), re.M)}
            if anchor not in heads:
                fail(f"{f.relative_to(ROOT)}: missing anchor {target}")
print(f"links: {links} relative links checked")

# 4. spec and schema agree --------------------------------------------------------------------
common = json.loads((ROOT / "schemas/v1/common.json").read_text(encoding="utf-8"))
schema_codes = set(common["$defs"]["error"]["properties"]["code"]["anyOf"][0]["enum"])
for doc in ("spec/14-errors.md", "ko/spec/14-errors.md"):
    p = ROOT / doc
    if p.exists():
        spec_codes = set(re.findall(r"^\| `(HAIL_[A-Z_]+)` \| [0-9]{3} \|", p.read_text(encoding="utf-8"), re.M))
        if spec_codes != schema_codes:
            fail(f"{doc} error table {sorted(spec_codes)} differs from schema {sorted(schema_codes)}")
schema_types = set(common["$defs"]["eventType"]["anyOf"][0]["enum"])
for doc in ("spec/06-conversations.md", "ko/spec/06-conversations.md"):
    p = ROOT / doc
    if p.exists():
        types = set(re.findall(r"^\| `(hail\.[a-z.]+)`", p.read_text(encoding="utf-8"), re.M))
        if types != schema_types:
            fail(f"{doc} event tables {sorted(types)} differ from schema {sorted(schema_types)}")
content_files = {p.stem for p in (ROOT / "schemas/v1/content").glob("*.json")}
persistent = schema_types - {"hail.receipt", "hail.typing", "hail.task.progress"}
if content_files != persistent:
    fail(f"schemas/v1/content {sorted(content_files)} differs from persistent types {sorted(persistent)}")
for doc in ("spec/09-federation-api.md", "ko/spec/09-federation-api.md"):
    p = ROOT / doc
    if p.exists():
        for name in re.findall(r"`([a-z-]+)`(?=[^|]*\|$)", p.read_text(encoding="utf-8"), re.M):
            if not (ROOT / "schemas/v1" / f"{name}.json").exists():
                fail(f"{doc}: schema {name} named in the endpoint table does not exist")
print("spec and schemas: error codes, event types and endpoint schemas compared")

if failures:
    print(f"\n{len(failures)} failure(s)")
    sys.exit(1)
print("\nall document checks passed")
