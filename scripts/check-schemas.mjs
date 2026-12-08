#!/usr/bin/env node
// SPDX-License-Identifier: Apache-2.0
// Schema checks with Ajv (JSON Schema 2020-12). scripts/check_schemas.py runs the
// same checks with the Python jsonschema package, so two validators agree.
//   1. every schemas/v1 file compiles in strict mode
//   2. examples/valid/<schema>/*.json pass, examples/invalid/<schema>/*.json fail
//   3. objects inside vectors/ pass their schema
//   4. vectors/identifiers.json agrees with the patterns in common.json
//   5. every ```json block in spec/ and ko/ parses; blocks preceded by
//      <!-- schema: name --> must pass that schema

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import Ajv2020 from "ajv/dist/2020.js";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BASE = "https://hailprotocol.org/schema/v1/";
const ajv = new Ajv2020({ strict: true, strictRequired: false, strictTypes: false, allErrors: true, allowUnionTypes: true });

const walk = (dir) =>
  fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) =>
    d.isDirectory() ? walk(path.join(dir, d.name)) : [path.join(dir, d.name)],
  );
const readJson = (f) => JSON.parse(fs.readFileSync(f, "utf8"));
let failures = 0;
let passes = 0;
const fail = (m) => { failures++; console.error("FAIL " + m); };
const pass = () => { passes++; };

// 1. load and compile
const schemaDir = path.join(root, "schemas/v1");
const schemaFiles = walk(schemaDir).filter((f) => f.endsWith(".json"));
for (const f of schemaFiles) {
  const s = readJson(f);
  const rel = path.relative(schemaDir, f).split(path.sep).join("/");
  if (s.$id !== BASE + rel) fail(`${rel}: $id must be ${BASE + rel}`);
  if (s.$schema !== "https://json-schema.org/draft/2020-12/schema") fail(`${rel}: $schema must be 2020-12`);
  ajv.addSchema(s);
}
const get = (name) => {
  const v = ajv.getSchema(BASE + name + ".json");
  if (!v) throw new Error("no schema " + name);
  return v;
};
for (const f of schemaFiles) {
  const rel = path.relative(schemaDir, f).split(path.sep).join("/");
  try { ajv.getSchema(BASE + rel); pass(); } catch (e) { fail(`${rel}: ${e.message}`); }
}
console.log(`schemas: ${schemaFiles.length} compiled`);

const explain = (v) => ajv.errorsText(v.errors, { separator: "; " }).slice(0, 400);

// 2. examples
for (const kind of ["valid", "invalid"]) {
  const dir = path.join(root, "examples", kind);
  for (const schema of fs.readdirSync(dir)) {
    const v = get(schema);
    for (const f of walk(path.join(dir, schema))) {
      const ok = v(readJson(f));
      const rel = path.relative(root, f);
      if (kind === "valid" && !ok) fail(`${rel}: should pass: ${explain(v)}`);
      else if (kind === "invalid" && ok) fail(`${rel}: should fail but passed`);
      else pass();
    }
  }
}

// 3. vectors
const vec = (n) => readJson(path.join(root, "vectors", n));
const mustPass = (schema, obj, where) => {
  const v = get(schema);
  if (!v(obj)) fail(`${where}: ${explain(v)}`); else pass();
};
for (const c of vec("events.json").cases) {
  mustPass("event", c.finalEvent, `vectors/events.json ${c.name} finalEvent`);
  mustPass("proposed-event", c.proposedEvent, `vectors/events.json ${c.name} proposedEvent`);
}
for (const c of vec("request-signatures.json").cases) {
  if (c.body) mustPass("transaction", JSON.parse(c.body), `vectors/request-signatures.json ${c.name} body`);
}
mustPass("agent-card", vec("card-signature.json").signedCard, "vectors/card-signature.json signedCard");
mustPass("keys", vec("server-keys.json").document, "vectors/server-keys.json document");

// 4. identifiers
const ids = vec("identifiers.json");
for (const [expect, table] of [[true, ids.valid], [false, ids.invalid]]) {
  for (const [k, list] of Object.entries(table)) {
    const v = ajv.getSchema(BASE + "common.json#/$defs/" + k);
    for (const s of list) {
      if (v(s) !== expect) fail(`identifiers ${expect ? "valid" : "invalid"} ${k} ${s}`); else pass();
    }
  }
}

// 5. JSON blocks in the documents
const docs = ["spec", "ko/spec", "hips", "ko/hips"].flatMap((d) =>
  fs.existsSync(path.join(root, d)) ? walk(path.join(root, d)).filter((f) => f.endsWith(".md")) : [],
);
let blocks = 0;
let typed = 0;
for (const f of docs) {
  const text = fs.readFileSync(f, "utf8");
  const re = /(?:<!--\s*schema:\s*([a-z0-9./-]+)(?:\s*;[^>]*)?\s*-->\s*\n)?```json\n([\s\S]*?)\n```/g;
  for (const m of text.matchAll(re)) {
    blocks++;
    const rel = path.relative(root, f);
    let obj;
    try { obj = JSON.parse(m[2]); } catch (e) { fail(`${rel}: JSON block does not parse: ${e.message}`); continue; }
    if (m[1]) { typed++; mustPass(m[1], obj, `${rel} block ${m[1]}`); } else pass();
  }
}
console.log(`documents: ${blocks} JSON blocks, ${typed} checked against a schema`);
console.log(`${passes} checks passed, ${failures} failed`);
process.exit(failures ? 1 : 0);
