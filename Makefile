# Prefer installed tools. Docker Desktop may expose its CLI only inside the app.
export PATH := $(PATH):$(CURDIR)/.tools/bin:/Applications/Docker.app/Contents/Resources/bin:/Applications/Docker.app/Contents/Resources/cli-plugins

.PHONY: setup dev stop seed verify evaluate build check-contracts format
.PHONY: lint lint-backend lint-mcp lint-frontend typecheck typecheck-backend typecheck-mcp typecheck-frontend
.PHONY: check-logs test test-backend test-mcp test-frontend test-e2e test-mcp-live

setup:
	./scripts/setup.sh

dev:
	env docker compose up --build --wait
	@echo "Dashboard http://$$(docker compose port frontend 80)"
	@echo "REST docs http://$$(docker compose port backend 8000)/docs"

stop:
	env docker compose down

seed:
	./scripts/seed.sh

lint: lint-backend lint-mcp lint-frontend
	./scripts/check-index.sh

lint-backend:
	cd backend && uv run --locked ruff check && uv run --locked ruff format --check
	env uv run --directory backend --locked ruff check ../evaluations
	env uv run --directory backend --locked ruff format --check ../evaluations

lint-mcp:
	cd mcp-server && uv run --locked ruff check && uv run --locked ruff format --check

lint-frontend:
	pnpm --dir frontend lint
	pnpm --dir frontend format:check

format:
	cd backend && uv run --locked ruff format . ../evaluations
	cd mcp-server && uv run --locked ruff format
	pnpm --dir frontend format

typecheck: typecheck-backend typecheck-mcp typecheck-frontend

typecheck-backend:
	cd backend && uv run --locked mypy src tests

typecheck-mcp:
	cd mcp-server && uv run --locked mypy src tests

typecheck-frontend:
	pnpm --dir frontend typecheck

test: test-backend test-frontend test-mcp

test-backend:
	./scripts/test-backend.sh

test-frontend:
	pnpm --dir frontend test

test-mcp:
	cd mcp-server && uv run --locked pytest

test-e2e:
	@export BASE_URL="$${BASE_URL:-http://$$(docker compose port frontend 80)}"; pnpm --dir frontend test:e2e

test-mcp-live:
	@export API_URL="$${API_URL:-http://$$(docker compose port backend 8000)}"; cd mcp-server && uv run --locked python tests/live_smoke.py

build:
	pnpm --dir frontend build

check-logs:
	./scripts/check-logs.sh

check-contracts:
	./scripts/check-contracts.sh

verify:
	./scripts/verify.sh

REVISION ?= HEAD
export TASK REVISION
evaluate:
	@if [ -n "$$TASK" ]; then python3 evaluations/run.py --task "$$TASK" --revision "$$REVISION"; else python3 evaluations/run.py; fi
