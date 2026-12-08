// SPDX-License-Identifier: Apache-2.0
// Reference computations for Hail Core 1.0 test vectors (Node implementation).
// The Python file scripts/verify_vectors.py recomputes every value on its own;
// the two files share no code on purpose.

import crypto from "node:crypto";
import { canonicalize } from "./jcs.mjs";

export const b64url = (buf) => Buffer.from(buf).toString("base64url");
export const b64 = (buf) => Buffer.from(buf).toString("base64");
export const sha256 = (data) => crypto.createHash("sha256").update(data).digest();

// Test keys are derived from a public label so anyone can rebuild them.
// They are published on purpose and MUST NOT be used outside tests.
export function testKey(label) {
  const seed = sha256(Buffer.from(label, "utf8"));
  const pkcs8 = Buffer.concat([Buffer.from("302e020100300506032b657004220420", "hex"), seed]);
  const privateKey = crypto.createPrivateKey({ key: pkcs8, format: "der", type: "pkcs8" });
  const publicKey = crypto.createPublicKey(privateKey);
  const x = publicKey.export({ format: "jwk" }).x; // raw 32 bytes, base64url
  return { label, seedHex: seed.toString("hex"), publicKey: x, privateKey };
}

export function sign(key, bytes) {
  return crypto.sign(null, Buffer.from(bytes), key.privateKey);
}

export function verify(publicKeyB64url, bytes, sig) {
  const publicKey = crypto.createPublicKey({ key: { kty: "OKP", crv: "Ed25519", x: publicKeyB64url }, format: "jwk" });
  return crypto.verify(null, Buffer.from(bytes), publicKey, Buffer.from(sig));
}

// Section 06: content keys that survive redaction, per event type.
export const REDACTION_KEEP = {
  "hail.conversation.create": ["version", "kind", "creator"],
  "hail.conversation.config": ["joinRule", "historyVisibility"],
  "hail.conversation.tombstone": ["successor"],
  "hail.member": ["membership", "principal"],
  "hail.message": [],
  "hail.task.request": ["taskId", "skill", "performer"],
  "hail.task.status": ["taskId", "state"],
  "hail.task.artifact": ["taskId"],
  "hail.task.cancel": ["taskId"],
  "hail.redaction": ["redacts"],
};

export const ENVELOPE_KEEP = [
  "type", "conversation", "sender", "onBehalfOf", "originTs", "depth",
  "chain", "hashes", "eventId", "signatures", "content",
];

export function redact(event) {
  const out = {};
  for (const k of ENVELOPE_KEEP) if (k in event) out[k] = structuredClone(event[k]);
  const keep = REDACTION_KEEP[event.type] ?? [];
  const content = {};
  for (const k of keep) if (event.content && k in event.content) content[k] = structuredClone(event.content[k]);
  out.content = content;
  return out;
}

// Content hash: the whole event as the origin server built it.
export function contentHashInput(event) {
  const e = structuredClone(event);
  for (const k of ["signatures", "unsigned", "eventId", "hashes", "depth"]) delete e[k];
  return canonicalize(e);
}

export function withContentHash(event) {
  const e = structuredClone(event);
  e.hashes = { sha256: b64url(sha256(contentHashInput(event))) };
  return e;
}

// Signing input for role "origin" (no depth yet) or "host" (with depth).
export function signingInput(event, role) {
  const r = redact(event);
  delete r.signatures;
  delete r.eventId;
  if (role === "origin") delete r.depth;
  return canonicalize(r);
}

export function eventId(event) {
  return "$" + b64url(sha256(signingInput(event, "host")));
}

// RFC 9421 request signature with the Hail component list.
export const COVERED = ["@method", "@target-uri", "content-digest", "hail-origin", "hail-destination"];

export function contentDigest(body) {
  return "sha-256=:" + b64(sha256(body)) + ":";
}

export function signatureParams({ created, expires, nonce, keyid }) {
  const list = "(" + COVERED.map((c) => JSON.stringify(c)).join(" ") + ")";
  return `${list};created=${created};expires=${expires};nonce="${nonce}";keyid="${keyid}";alg="ed25519"`;
}

export function signatureBase({ method, targetUri, body, origin, destination, created, expires, nonce, keyid }) {
  const values = {
    "@method": method,
    "@target-uri": targetUri,
    "content-digest": contentDigest(body),
    "hail-origin": origin,
    "hail-destination": destination,
  };
  const lines = COVERED.map((c) => `${JSON.stringify(c)}: ${values[c]}`);
  lines.push(`"@signature-params": ${signatureParams({ created, expires, nonce, keyid })}`);
  return lines.join("\n");
}

// A2A v1.0 Agent Card signature (JWS, detached payload, RFC 8785 payload).
export function cardSigningInput(card, header) {
  const c = structuredClone(card);
  delete c.signatures;
  const protectedB64 = b64url(Buffer.from(canonicalize(header), "utf8"));
  const payloadB64 = b64url(Buffer.from(canonicalize(c), "utf8"));
  return { protectedB64, payloadB64, input: protectedB64 + "." + payloadB64 };
}

// Self signed key document (Section 05).
export function keysSigningInput(doc) {
  const d = structuredClone(doc);
  delete d.signatures;
  return canonicalize(d);
}
