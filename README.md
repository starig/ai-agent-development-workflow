# AI-Native Development Workflow

A practical example of building and maintaining software with coordinated AI coding agents, reusable skills, explicit architectural constraints and automated verification.

## Overview

I use **MessageKit**, a working template manager, to show how I split engineering work across coding agents and check the result. A browser and an MCP client can both edit the same draft. If one submits it while the other is editing, the second write must fail without losing the first change or adding a bogus history entry.

Start with the [engineering case study](docs/case-studies/template-management/README.md), [review findings](docs/case-studies/template-management/review-findings.md) or [local setup](#running-locally).

## How I build with agents

1. Turn the user journey into observable acceptance criteria, including failure cases.
2. Agree on the [REST contract](docs/api.md) before splitting client work.
3. Assign exclusive paths and identify which tasks require the schema export.
4. Run backend, frontend and MCP implementation in parallel. Bring in infrastructure when a worker slot opens.
5. Send the integrated code and requirements to a fresh reviewer. Reproduce findings with the owner.
6. Verify the corrections against PostgreSQL, a real browser and a stdio client.
7. Turn recurring risks into [specific instructions and tests](docs/agent-failures.md).

```mermaid
flowchart LR
  Requirements --> Contract
  Contract --> Backend & Frontend & MCP
  MCP -->|Slot available| Infrastructure
  Backend & Frontend & MCP & Infrastructure --> Integration
  Integration --> Review[Independent review]
  Review --> Fixes --> Recheck --> Verification
  Fixes --> Guidance[Tests and instructions]
```

## Agent responsibilities

| Agent | Responsibility | Owned files | Verification |
| --- | --- | --- | --- |
| Coordinator | Architecture, contracts and integration | docs/, agent configuration, evaluations/ | Clean checkout and full gates |
| Backend | Validation, lifecycle, activity and migrations | backend/ | PostgreSQL tests and schema export |
| Frontend | Dashboard, editor and browser journey | frontend/ | Strict types, Vitest, build and Playwright |
| MCP | Typed tools and HTTP boundary | mcp-server/ | SDK client, schema and failure checks |
| Infrastructure | Reproducible startup and shared gates | Compose, Makefile, scripts/, CI | Healthy containers and live checks |
| Reviewer | Independently challenge the implementation | Read-only | Reproductions and post-fix rechecks |

## Application preview

![MessageKit dashboard with search, filters and versioned messaging templates](docs/screenshots/dashboard.png)

![Draft editor with detected variables, sample values and a live conversation preview](docs/screenshots/editor.png)

[Rendered order confirmation](docs/screenshots/preview.png) · [Activity history](docs/screenshots/activity.png)

## Architecture

```mermaid
flowchart LR
  Web[React + TypeScript] -->|REST| API[FastAPI]
  Client[AI clients] <-->|stdio| Tools[Python MCP server]
  Tools -->|HTTPX| API
  API -->|Async SQLAlchemy| Database[(PostgreSQL)]
  API -. OpenAPI types .-> Web
```

Both clients use the same validation, lifecycle and version checks. The backend commits a template change and its activity together. The [architecture guide](docs/architecture.md) explains the boundaries.

## AI tooling

[AGENTS.md](AGENTS.md) defines ownership and completion rules. [CLAUDE.md](CLAUDE.md) imports that guide. [Codex settings](.codex/config.toml) and [role definitions](.codex/agents/) sit alongside [Claude Code agents](.claude/agents/). Both use the [same five skills](.agents/skills/) through [shared paths](.claude/skills/).

Try `$plan-feature` in Codex or `/plan-feature` in Claude Code. [Codex hooks](.codex/hooks.json) and [Claude Code settings](.claude/settings.json) invoke a fast index check after edits or shell commands. Review hooks before enabling them. The [MCP adapter](mcp-server/) exposes application operations to either client.

## Engineering case study

The first browser journey passed. Independent review then found that retrying a failed history request could silently save an unfinished draft. The fix separated the form from read-only controls. A regression test now checks the actual requests. Read [all four findings and their rechecks](docs/case-studies/template-management/review-findings.md).

## Running locally

Use Git, Make, curl, Docker with Compose, Python 3.12+ with venv, Node 22.14+ and pnpm 10.18.2. Start Docker first. Setup installs uv locally if needed. From a fresh clone, run the following with the repository URL substituted.

```sh
git clone <repository-url>
cd ai-agent-development-workflow
cp .env.example .env
make setup
make dev
```

Open the [dashboard](http://127.0.0.1:5173) or [interactive API](http://127.0.0.1:8000/docs). Startup migrates the database and seeds 18 examples when empty. Open **summer_sale**, choose **Fill examples**, edit the body and submit for review. Use the demo controls to reject it, revise it and inspect its history.

Use `make seed` to restore missing examples and `make stop` to shut down. Keep the generated .env with the database volume. No external account or API key is needed.

## Verification

Run `make verify` with the stack running. The [verified local run](docs/case-studies/template-management/verification.md) passed 38 backend tests, 17 frontend tests, 26 MCP tests and one Playwright journey, plus contract comparison, lint, types, the production build and live checks. The [CI workflow](.github/workflows/ci.yml) reuses the [same commands](docs/quality-gates.md).

`make evaluate` lists separate agent exercises. One [recorded attempt](evaluations/results.md) used a disposable worktree and independent database probes.

## MCP integration

After setup, run the command for your client from the repository root.

```sh
codex mcp add messagekit -- "$PWD/mcp-server/.venv/bin/messagekit-mcp"
claude mcp add --transport stdio messagekit -- "$PWD/mcp-server/.venv/bin/messagekit-mcp"
```

Ask “Show me all approved English templates.” The client can call `list_templates({"status":"APPROVED","language":"en"})`. See [tool examples and container transport](docs/mcp.md).

## Engineering decisions

I chose versioned writes over silent retries, generated TypeScript over manually synchronized interfaces, and a local review simulator to keep the full workflow reproducible. The [decision record](docs/decisions/001-boundaries.md) covers the trade-offs.

## Limitations

This is a single local workspace without authentication, tenant isolation or delivery. Demo review decisions are manual. Draft deletion also deletes its history. Use synthetic data and keep services on loopback. Hosted CI and Claude Code execution remain unverified.

## Further reading

[Agent workflow](docs/agent-workflow.md) · [Context selection](docs/context-engineering.md) · [Evaluations](evaluations/README.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
