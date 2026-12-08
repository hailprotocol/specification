#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Runs every check. Needs node (with `npm ci` done) and either uv or a Python
# with the packages cryptography and jsonschema.
set -eu
cd "$(dirname "$0")/.."

if command -v uv >/dev/null 2>&1; then
  PY="uv run --quiet --with cryptography --with jsonschema python"
else
  PY="python3"
fi

step() { printf '\n== %s\n' "$1"; }

step "vectors: rebuild with Node and compare"
node scripts/gen-vectors.mjs --check

step "vectors: verify with Python"
out=$($PY scripts/verify_vectors.py) || { printf '%s\n' "$out" | grep -v '^ok'; exit 1; }
printf '%s\n' "$out" | tail -n 1

step "documents: JSON blocks copied from vectors"
node scripts/sync-docs.mjs --check

step "schemas: Ajv"
node scripts/check-schemas.mjs

step "schemas: Python jsonschema"
$PY scripts/check_schemas.py

step "documents: characters, Korean edition, links, spec and schema agreement"
$PY scripts/check_docs.py

printf '\nall checks passed\n'
