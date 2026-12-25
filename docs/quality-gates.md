# Local and CI checks

Use a POSIX shell, Git, Make, curl, Docker with Compose v2 or later, Python 3.12+ with venv, Node 22.14+ and pnpm 10.18.2. Start Docker before setup. The first run downloads dependencies and browser binaries. If uv is missing, setup installs a pinned copy under ignored `.tools/`. For manual uv commands, add it to the end of PATH with `export PATH="$PATH:$PWD/.tools/bin"` at the repository root. On Linux hosts missing Chromium libraries, use `pnpm --dir frontend exec playwright install-deps chromium`.

## Commands

| Command | Behavior |
| --- | --- |
| `make setup` | Generate a random local database password in .env if blank, validate Compose, install locked dependencies and Chromium |
| `make dev` | Build and start containers, wait for PostgreSQL, migrate, seed an empty catalog and serve the production web build |
| `make stop` | Stop and remove project containers, retaining the volume |
| `make seed` | Import missing name/language pairs, including deleted examples, without overwriting matching records |
| `make format` | Apply Ruff formatting to Python and Prettier to frontend sources |
| `make lint` | Ruff, ESLint, formatting checks and the Git index guard |
| `make typecheck` | Strict mypy for API and MCP plus TypeScript |
| `make test` | All three module suites |
| `make test-backend` | Migrate a unique schema in messagekit_test, run PostgreSQL tests and remove that schema |
| `make test-frontend` | Run Vitest and React Testing Library with controlled HTTP responses |
| `make test-mcp` | Test the adapter, requests and stdio client without a running API |
| `make check-contracts` | Diff fresh OpenAPI and TypeScript artifacts, type-check the UI and validate MCP calls against v1 |
| `make build` | Type-check and create the Vite production bundle |
| `make test-e2e` | Exercise a real browser against the running stack |
| `make test-mcp-live` | Discover and exercise eight tools against the running API |
| `make check-logs` | Search for a unique synthetic marker and fail if it reaches either service log |
| `make verify` | Run lint, types, tests, contracts, build, browser, live MCP and log checks |
| `make evaluate` | List [isolated agent tasks](../evaluations/README.md). Supply TASK and REVISION to run a candidate |

The component targets `lint-backend`, `lint-frontend`, `lint-mcp` and the equivalent `typecheck-*` targets allow focused iteration. Use `make dev` after source changes to rebuild the images before integration checks. For hot reload, run `pnpm --dir frontend dev --port 5174` alongside the default stack.

## Isolation and configuration

Keep .env with its volume. Changing POSTGRES_PASSWORD after initialization does not rotate the existing database password. Use URL-safe credentials. Adjust WEB_PORT, API_PORT or DB_PORT before launch for port conflicts. Set AUTO_SEED=false for a blank catalog. Containers publish only on loopback.

Browser and live MCP tests create real records. They clean up on success. A failed run may leave a uniquely named record. Use disposable data. Override BASE_URL or API_URL for these two checks or TEST_DATABASE_URL for an external test database whose name ends in `_test`. The log check inspects local Compose services.

## Contract changes

```sh
(cd backend && uv run --locked python -m messagekit.export_openapi > openapi.json)
pnpm --dir frontend generate
make check-contracts
```

Review the diff against the previous revision, including optional fields, nullability, default values and status codes. Generation checks catch drift. They cannot tell whether an intentional schema change breaks an existing caller.

## Automation

[CI](../.github/workflows/ci.yml) splits PostgreSQL backend tests, UI, MCP, contracts and integration into independent jobs with dependency caching. It invokes the Make targets above. The [index guard](../scripts/check-index.sh) checks tracked local environment files and staged whitespace without reading environment values. Hook execution depends on client trust and settings. All gates remain available from a shell.
