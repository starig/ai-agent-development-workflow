#!/bin/sh
set -eu
cd "$(dirname "$0")/.."

export PATH="$PATH:$PWD/.tools/bin"
if ! command -v uv >/dev/null; then
  python3 -m venv .tools
  .tools/bin/python -m pip install uv==0.14.0
fi

python3 - <<'PY'
import os
import secrets
from pathlib import Path

settings = Path(".env")
lines = (settings if settings.exists() else Path(".env.example")).read_text().splitlines()
password_key = "POSTGRES_PASSWORD="
if not any(line.startswith(password_key) for line in lines):
    lines.append(password_key)
if password_key in lines:
    lines[lines.index(password_key)] += secrets.token_hex(24)
    os.umask(0o077)
    settings.write_text("\n".join(lines) + "\n")
    settings.chmod(0o600)
PY

docker compose config --quiet
uv sync --directory backend --locked
uv sync --directory mcp-server --locked
pnpm --dir frontend install --frozen-lockfile
pnpm --dir frontend exec playwright install chromium
