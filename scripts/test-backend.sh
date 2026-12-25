#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ -z "${TEST_DATABASE_URL:-}" ]; then
  address=$(docker compose port db 5432)
  password=$(docker compose exec -T db printenv POSTGRES_PASSWORD)
  export TEST_DATABASE_URL="postgresql+psycopg://postgres:$password@$address/messagekit_test"
fi
cd backend
uv run --locked pytest
