# Working on MessageKit

MessageKit manages reusable message templates locally. There is no delivery service. Keep provider decisions in the demo boundary. Never send customer data to a third party.

## Before editing

1. Read the nearest module AGENTS.md and the requested acceptance criteria. Open [the contract](docs/api.md) for client or lifecycle work. Use [the architecture](docs/architecture.md) for boundary changes.
2. Identify the failing example, scope, owners and downstream consumers. Agree on request and response changes before splitting work.
3. For independent changes, delegate disjoint paths when available. Prefer separate worktrees for long tasks. In a shared checkout, never stage or revert another worker's files. A worker returns paths, checks and risks. The coordinator integrates and owns cross-module decisions.

| Owner | Boundary | First check |
| --- | --- | --- |
| Backend | backend/ · FastAPI, Pydantic, SQLAlchemy async, PostgreSQL, Alembic | make test-backend |
| Frontend | frontend/ · React, strict TypeScript, Query, Vite, Tailwind | make test-frontend |
| MCP | mcp-server/ · official Python SDK, HTTPX, stdio | make test-mcp |
| Infrastructure | Compose, CI, Makefile and scripts | make verify |
| Coordinator | docs, instructions, evaluations, contract decisions | make check-contracts |

## Development

- Start with `cp .env.example .env`, `make setup`, `make dev`. Use `make seed` for examples and `make stop` when done. See [quality gates](docs/quality-gates.md) before running database or browser tests.
- Use descriptive identifiers, typed Python, strict TypeScript without any, small functions and explicit errors. Keep comments for the reason behind a constraint. Use English. Keep credentials and real messages out of fixtures, logs, screenshots and commits.
- Backend services enforce transitions and validation for both clients. Keep mutations versioned and atomic with activity. Add a new Alembic migration for schema changes, test upgrade from the previous revision and inspect data preservation. Never edit an applied migration to hide drift.
- Regenerate OpenAPI and client bindings after wire changes. Update both clients and their tests in the same change. Never hand-edit generated files. Review lockfile diffs. Keep `make check-contracts` green.

## Done

Add a focused regression check and run the owner gate. Then run `make lint`, `make typecheck` and `make verify` on the integrated checkout. Exercise changed flows through the actual client. Request a fresh read-only review with requirements and a diff base. Verify reported failures before fixing and ask for a recheck. Document changed behavior, decisions, exact checks, failures and skipped work. Use focused Conventional Commits. Publish only with explicit permission.
