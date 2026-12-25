#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
temporary=$(mktemp -d)
trap 'rm -f "$temporary/openapi.json" "$temporary/generated.ts"; rmdir "$temporary"' EXIT

(cd backend && uv run --locked python -m messagekit.export_openapi) > "$temporary/openapi.json"
diff -u backend/openapi.json "$temporary/openapi.json"
pnpm --dir frontend exec openapi-typescript ../backend/openapi.json -o "$temporary/generated.ts"
diff -u frontend/src/api/generated.ts "$temporary/generated.ts"
pnpm --dir frontend typecheck
(cd mcp-server && uv run --locked pytest -q tests/test_contract.py)
