#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Second, independent implementation that checks every file in vectors/.

It shares no code with scripts/gen-vectors.mjs. It rebuilds keys from their
labels, recomputes RFC 8785 output, content hashes, signing inputs, event IDs,
RFC 9421 signature bases and JWS inputs, and verifies every Ed25519 signature.
Ed25519 is deterministic, so it also re-signs and compares byte for byte.

Usage: python3 scripts/verify_vectors.py   (needs the 'cryptography' package)
"""

import base64
import copy
import hashlib
import json
import math
import re
import sys
from decimal import Decimal
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

ROOT = Path(__file__).resolve().parent.parent
VEC = ROOT / "vectors"
failures = []


def fail(msg):
    failures.append(msg)
    print("FAIL", msg)


def ok(msg):
    print("ok  ", msg)


# RFC 8785 -----------------------------------------------------------------

def es_number(x):
    """ECMAScript Number::toString, as RFC 8785 Section 3.2.2.3 requires."""
    x = float(x)
    if math.isnan(x) or math.isinf(x):
        raise ValueError("non-finite number")
    if x == 0:
        return "0"
    if x < 0:
        return "-" + es_number(-x)
    sign, digits, exp = Decimal(repr(x)).as_tuple()
    digits = list(digits)
    while len(digits) > 1 and digits[-1] == 0:
        digits.pop()
        exp += 1
    s = "".join(map(str, digits))
    k = len(s)
    n = exp + k
    if k <= n <= 21:
        return s + "0" * (n - k)
    if 0 < n <= 21:
        return s[:n] + "." + s[n:]
    if -6 < n <= 0:
        return "0." + "0" * (-n) + s
    e = n - 1
    mant = s[0] + ("." + s[1:] if k > 1 else "")
    return mant + "e" + ("+" if e >= 0 else "-") + str(abs(e))


def es_string(s):
    out = ['"']
    for ch in s:
        c = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif c < 0x20:
            short = {8: "\\b", 9: "\\t", 10: "\\n", 12: "\\f", 13: "\\r"}
            out.append(short.get(c, "\\u%04x" % c))
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def jcs(v):
    if v is None:
        return "null"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, (int, float)):
        return es_number(v)
    if isinstance(v, str):
        return es_string(v)
    if isinstance(v, list):
        return "[" + ",".join(jcs(x) for x in v) + "]"
    if isinstance(v, dict):
        keys = sorted(v.keys(), key=lambda k: k.encode("utf-16-be"))
        return "{" + ",".join(es_string(k) + ":" + jcs(v[k]) for k in keys) + "}"
    raise TypeError(type(v))


# helpers --------------------------------------------------------------------

def b64url(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def unb64url(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def sha256(b):
    return hashlib.sha256(b).digest()


def load(name):
    return json.loads((VEC / name).read_text(encoding="utf-8"))


KEYS = {}


def build_keys():
    for k in load("keys.json")["keys"]:
        seed = sha256(k["label"].encode())
        sk = Ed25519PrivateKey.from_private_bytes(seed)
        pub = b64url(sk.public_key().public_bytes_raw())
        name = f'{k["server"]} {k["keyId"]}'
        if seed.hex() != k["seedHex"] or pub != k["publicKey"]:
            fail(f"keys.json {name}: seed or public key mismatch")
        else:
            ok(f"keys.json {name}")
        KEYS[name] = sk


def check_sig(where, keyname, message, sig_bytes):
    sk = KEYS[keyname]
    pk = Ed25519PublicKey.from_public_bytes(sk.public_key().public_bytes_raw())
    try:
        pk.verify(sig_bytes, message)
    except Exception:
        fail(f"{where}: signature does not verify")
        return
    if sk.sign(message) != sig_bytes:
        fail(f"{where}: re-signing gives different bytes")
        return
    ok(f"{where}: signature")


def same(where, got, want):
    if got != want:
        fail(f"{where}: got {got!r} want {want!r}")
    else:
        ok(where)


# 1. JCS ---------------------------------------------------------------------

def check_jcs():
    for case in load("jcs.json")["cases"]:
        value = json.loads(case["input"], parse_int=float)
        same(f'jcs.json {case["name"]}', jcs(value), case["canonical"])


# 2. events --------------------------------------------------------------------
# Redaction table written from spec/06, independent of the Node table.
KEEP_TOP = {"type", "conversation", "sender", "onBehalfOf", "originTs", "depth",
            "chain", "hashes", "eventId", "signatures", "content"}
KEEP_CONTENT = {
    "hail.conversation.create": {"version", "kind", "creator"},
    "hail.conversation.config": {"joinRule", "historyVisibility"},
    "hail.conversation.tombstone": {"successor"},
    "hail.member": {"membership", "principal"},
    "hail.task.request": {"taskId", "skill", "performer"},
    "hail.task.status": {"taskId", "state"},
    "hail.task.artifact": {"taskId"},
    "hail.task.cancel": {"taskId"},
    "hail.redaction": {"redacts"},
}


def redact(ev):
    out = {k: copy.deepcopy(v) for k, v in ev.items() if k in KEEP_TOP}
    keep = KEEP_CONTENT.get(ev["type"], set())
    out["content"] = {k: copy.deepcopy(v) for k, v in ev.get("content", {}).items() if k in keep}
    return out


def signing_form(ev, role):
    r = redact(ev)
    r.pop("signatures", None)
    r.pop("eventId", None)
    if role == "origin":
        r.pop("depth", None)
    return jcs(r)


def content_hash_input(ev):
    e = {k: v for k, v in ev.items() if k not in ("signatures", "unsigned", "eventId", "hashes", "depth")}
    return jcs(e)


def check_events():
    for c in load("events.json")["cases"]:
        n = "events.json " + c["name"]
        base = c["unsignedEvent"]
        chi = content_hash_input(base)
        same(n + " contentHashInput", chi, c["contentHashInput"])
        same(n + " contentHash", b64url(sha256(chi.encode())), c["contentHash"])
        final = c["finalEvent"]
        same(n + " final hashes", final["hashes"]["sha256"], c["contentHash"])
        same(n + " originSigningInput", signing_form(final, "origin"), c["originSigningInput"])
        same(n + " hostSigningInput", signing_form(final, "host"), c["hostSigningInput"])
        o = final["signatures"]["origin"]
        h = final["signatures"]["host"]
        same(n + " origin key", f'{o["server"]} {o["keyId"]}', c["originKey"])
        same(n + " host key", f'{h["server"]} {h["keyId"]}', c["hostKey"])
        # origin server must be the sender's server, host must be the conversation's server
        same(n + " origin is sender server", o["server"], final["sender"].split(":", 1)[1])
        same(n + " host is conversation server", h["server"], final["conversation"].split(":", 1)[1])
        check_sig(n + " origin", c["originKey"], c["originSigningInput"].encode(), unb64url(o["sig"]))
        check_sig(n + " host", c["hostKey"], c["hostSigningInput"].encode(), unb64url(h["sig"]))
        eid = "$" + b64url(sha256(signing_form(final, "host").encode()))
        same(n + " eventId", eid, c["eventId"])
        same(n + " final eventId", final["eventId"], eid)
        red = redact(final)
        same(n + " redactedEvent", jcs(red), jcs(c["redactedEvent"]))
        same(n + " eventId after redaction", "$" + b64url(sha256(signing_form(red, "host").encode())), eid)
        proposed = c["proposedEvent"]
        same(n + " proposed has no depth", "depth" in proposed, False)
        same(n + " proposed signs the same", signing_form(proposed, "origin"), c["originSigningInput"])


# 3. RFC 9421 ------------------------------------------------------------------

def parse_signature_input(value):
    m = re.fullmatch(r'hail=\(([^)]*)\)(.*)', value)
    comps = re.findall(r'"([^"]+)"', m.group(1))
    params = dict(re.findall(r';([a-z]+)=("[^"]*"|[0-9]+)', m.group(2)))
    return comps, params, "(" + m.group(1) + ")" + m.group(2)


def check_requests():
    for c in load("request-signatures.json")["cases"]:
        n = "request-signatures.json " + c["name"]
        hdr = c["headers"]
        body = c["body"].encode()
        digest = "sha-256=:" + base64.b64encode(sha256(body)).decode() + ":"
        same(n + " Content-Digest", hdr["Content-Digest"], digest)
        comps, params, params_text = parse_signature_input(hdr["Signature-Input"])
        same(n + " covered components", comps,
             ["@method", "@target-uri", "content-digest", "hail-origin", "hail-destination"])
        created, expires = int(params["created"]), int(params["expires"])
        same(n + " expires within 300 s", 0 < expires - created <= 300, True)
        same(n + " alg", params["alg"], '"ed25519"')
        keyid = params["keyid"].strip('"')
        server, key_id = keyid.split("#", 1)
        same(n + " keyid server is Hail-Origin", server, hdr["Hail-Origin"])
        values = {
            "@method": c["method"],
            "@target-uri": c["targetUri"],
            "content-digest": digest,
            "hail-origin": hdr["Hail-Origin"],
            "hail-destination": hdr["Hail-Destination"],
        }
        lines = [f'"{k}": {values[k]}' for k in comps]
        lines.append(f'"@signature-params": {params_text}')
        base = "\n".join(lines)
        same(n + " signatureBase", base, c["signatureBase"])
        sig = re.fullmatch(r"hail=:([A-Za-z0-9+/=]+):", hdr["Signature"]).group(1)
        check_sig(n, f"{server} {key_id}", base.encode(), base64.b64decode(sig))


# 4. Agent Card JWS ------------------------------------------------------------

def check_card():
    v = load("card-signature.json")
    card = {k: x for k, x in v["signedCard"].items() if k != "signatures"}
    same("card-signature.json card", jcs(card), jcs(v["card"]))
    payload = jcs(card)
    same("card-signature.json canonicalPayload", payload, v["canonicalPayload"])
    sig_entry = v["signedCard"]["signatures"][0]
    header = json.loads(unb64url(sig_entry["protected"]))
    same("card-signature.json header", header, v["protectedHeader"])
    same("card-signature.json alg", header["alg"], "Ed25519")
    inp = sig_entry["protected"] + "." + b64url(payload.encode())
    same("card-signature.json signingInput", inp, v["signingInput"])
    server, key_id = header["kid"].split("#", 1)
    check_sig("card-signature.json", f"{server} {key_id}", inp.encode(), unb64url(sig_entry["signature"]))
    ext = [e for e in card["capabilities"]["extensions"] if e["uri"] == "https://hailprotocol.org/ext/v1"]
    same("card-signature.json Hail extension declared once", len(ext), 1)
    same("card-signature.json kid server is principal server", server, ext[0]["params"]["principalId"].split(":", 1)[1])


# 5. Server keys ----------------------------------------------------------------

def check_server_keys():
    v = load("server-keys.json")
    doc = v["document"]
    body = {k: x for k, x in doc.items() if k != "signatures"}
    same("server-keys.json signingInput", jcs(body), v["signingInput"])
    for key_id, sig in doc["signatures"].items():
        name = f'{doc["serverName"]} {key_id}'
        pub = b64url(KEYS[name].public_key().public_bytes_raw())
        same(f"server-keys.json {key_id} published key", doc["verifyKeys"][key_id]["key"], pub)
        check_sig(f"server-keys.json {key_id}", name, v["signingInput"].encode(), unb64url(sig))
    same("server-keys.json every verify key signed", set(doc["signatures"]), set(doc["verifyKeys"]))
    same("server-keys.json old keys carry expiredTs or revokedTs",
         all(("expiredTs" in k) or ("revokedTs" in k) for k in doc["oldVerifyKeys"].values()), True)


# 6. Identifiers (regular expressions written from the ABNF in spec/02) ---------
LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
TOP = r"[a-z](?:[a-z0-9-]{0,61}[a-z0-9])?"
SERVER = rf"(?:{LABEL}\.)*{TOP}(?::[0-9]{{1,5}})?"
LOCAL = r"[a-z0-9._-]{1,64}"
ULID = r"~[0-7][0-9A-HJKMNP-TV-Z]{25}"
PATTERNS = {
    "serverName": SERVER,
    "handle": rf"@{LOCAL}:{SERVER}",
    "principalId": rf"@{ULID}:{SERVER}",
    "conversationId": rf"!{ULID}:{SERVER}",
    "conversationAlias": rf"#{LOCAL}:{SERVER}",
    "eventId": r"\$[A-Za-z0-9_-]{43}",
    "taskId": rf"\^{ULID}:{SERVER}",
    "grantId": rf"%{ULID}:{SERVER}",
    "hailUri": rf"hail:(?:@{LOCAL}:{SERVER}|@{ULID}:{SERVER}|!{ULID}:{SERVER}|#{LOCAL}:{SERVER}|//{SERVER}/media/{ULID})",
}


def check_identifiers():
    v = load("identifiers.json")
    for kind, items in v["valid"].items():
        for s in items:
            good = re.fullmatch(PATTERNS[kind], s) is not None and len(s.encode()) <= 255
            same(f"identifiers.json valid {kind} {s}", good, True)
    for kind, items in v["invalid"].items():
        for s in items:
            good = re.fullmatch(PATTERNS[kind], s) is not None and len(s.encode()) <= 255
            same(f"identifiers.json invalid {kind} {s}", good, False)


def main():
    build_keys()
    check_jcs()
    check_events()
    check_requests()
    check_card()
    check_server_keys()
    check_identifiers()
    if failures:
        print(f"\n{len(failures)} failure(s)")
        sys.exit(1)
    print("\nall vectors verified by the Python implementation")


if __name__ == "__main__":
    main()
