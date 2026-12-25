#!/bin/sh
set -eu
cd "$(dirname "$0")/.."

address=$(docker compose port frontend 80)
marker="messagekit_probe_$(python3 -c 'import secrets; print(secrets.token_hex(12))')"
response=$(curl --fail --silent --show-error --max-time 10 \
  "http://$address/api/v1/templates?q=$marker")
printf '%s' "$response" | python3 -c '
import json
import sys

page = json.load(sys.stdin)
if page["items"] != [] or page["total"] != 0:
    sys.exit("Expected a healthy search response with no matches.")
'

# Allow Docker to collect both access streams before inspecting the request.
sleep 1
logs=$(docker compose logs --no-color --since 1m frontend backend 2>&1)
case "$logs" in
  *"$marker"*) echo "Search text appeared in Compose logs." >&2; exit 1 ;;
esac
echo "Search succeeded and the marker was absent from frontend and backend logs."
