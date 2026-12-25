#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
docker compose exec -T backend python -m messagekit.seed
