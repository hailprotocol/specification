#!/usr/bin/env node
// SPDX-License-Identifier: Apache-2.0
// Fills JSON blocks in the documents from vectors/, so examples in the text
// carry real hashes and signatures.
//   <!-- schema: event; vector: events.json/cases/0/finalEvent -->
//   ```json
//   ...replaced...
//   ```
//   node scripts/sync-docs.mjs          rewrite the blocks
//   node scripts/sync-docs.mjs --check  fail if a block differs from the vector

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const check = process.argv.includes("--check");
const walk = (dir) =>
  fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) =>
    d.isDirectory() ? walk(path.join(dir, d.name)) : [path.join(dir, d.name)],
  );
const docs = ["spec", "ko"].filter((d) => fs.existsSync(path.join(root, d))).flatMap((d) => walk(path.join(root, d))).filter((f) => f.endsWith(".md"));
const re = /(<!--\s*schema:\s*[a-z0-9./-]+\s*;\s*vector:\s*([a-z0-9.-]+\.json)((?:\/[A-Za-z0-9_.-]+)*)\s*-->\s*\n```json\n)([\s\S]*?)(\n```)/g;

let bad = 0;
let count = 0;
for (const f of docs) {
  const text = fs.readFileSync(f, "utf8");
  const out = text.replace(re, (all, head, file, pointer, body, tail) => {
    count++;
    let v = JSON.parse(fs.readFileSync(path.join(root, "vectors", file), "utf8"));
    for (const key of pointer.split("/").filter(Boolean)) v = v[key];
    if (v === undefined) throw new Error(`${f}: ${file}${pointer} not found`);
    const fresh = JSON.stringify(v, null, 2);
    if (fresh !== body) {
      if (check) {
        bad++;
        console.error(`${path.relative(root, f)}: block from ${file}${pointer} is out of date`);
      }
    }
    return head + fresh + tail;
  });
  if (!check && out !== text) fs.writeFileSync(f, out);
}
console.log(`${count} vector blocks ${check ? "checked" : "synced"}`);
process.exit(bad ? 1 : 0);
