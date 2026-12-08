// SPDX-License-Identifier: Apache-2.0
// RFC 8785 JSON Canonicalization Scheme (JCS).
// ECMAScript JSON.stringify already serializes strings and numbers the way
// RFC 8785 Section 3.2.2 requires, so this file only has to sort object
// members by their UTF-16 code units and refuse values JSON cannot carry.

export function canonicalize(value) {
  if (value === null) return "null";
  switch (typeof value) {
    case "boolean":
      return value ? "true" : "false";
    case "number":
      if (!Number.isFinite(value)) throw new TypeError("JCS: non-finite number");
      return JSON.stringify(value);
    case "string":
      return JSON.stringify(value);
    case "object": {
      if (Array.isArray(value)) {
        return "[" + value.map(canonicalize).join(",") + "]";
      }
      // Array.prototype.sort without a comparator compares UTF-16 code units,
      // which is exactly the ordering RFC 8785 Section 3.2.3 asks for.
      const keys = Object.keys(value).sort();
      const members = [];
      for (const k of keys) {
        if (value[k] === undefined) continue;
        members.push(JSON.stringify(k) + ":" + canonicalize(value[k]));
      }
      return "{" + members.join(",") + "}";
    }
    default:
      throw new TypeError("JCS: unsupported type " + typeof value);
  }
}

export function canonicalBytes(value) {
  return Buffer.from(canonicalize(value), "utf8");
}
