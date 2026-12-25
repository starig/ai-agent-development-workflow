#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
make lint typecheck test check-contracts build
make test-e2e test-mcp-live check-logs
