# Ownership and handoffs

The coordinator owns the product boundary, dependency choices, contract, integration, final verification and commits. Use a shared checkout for immediate schema handoff, with exclusive write paths. Stop at a boundary and send the coordinator any proposed cross-module change.

| Assignment | Exclusive paths | Required evidence |
| --- | --- | --- |
| Backend | backend/ including migration, schema and image | Migrated database, concurrency and REST tests |
| Frontend | frontend/ including generated types, image and browser test | Lint, strict check, unit tests and build |
| MCP | mcp-server/ including image | Real client discovery and execution, HTTP failures |
| Infrastructure | compose.yaml, .env.example, Makefile, scripts for setup, seed, verification and contract checks, CI workflow | Reproducible commands and services |
| Independent reviewer | Read only | Severity, location, reproduction, impact, correction and regression check |
| Coordinator | Remaining paths and coordinated integration fixes | Contract, integrated checks, screenshots and review record |

Each worker receives the requirements, shared contract, runtime constraints and its path-specific deliverables. The reviewer starts with fresh context and reads the files directly.

## Execution record

Three implementation agents started in parallel. They shared the checkout so the backend could expose OpenAPI before its database suite was complete. Each agent wrote only its assigned directory. Infrastructure took the first released slot. The coordinator committed reviewed groups of files locally. The reusable role files were authored during the work. These assignments used the host's native delegation capability.

- Backend delivered the schema, domain functions, migration, 18 examples, tests and runtime image. It corrected PATCH optionality before the final client export.
- Frontend generated bindings, built the routes and browser test, inspected small screens and fixed the three review reproductions.
- MCP exercised a real SDK subprocess against loopback HTTP, then corrected the discovered changes schema and automated successful smoke cleanup.
- Infrastructure connected commands and CI. During review it also owned the three server launch and proxy files for the logging fix.
- The independent reviewer started with a fresh context, read the requirements and implementation, and returned four findings. It later repeated all four reproductions against the corrections.
- A separate agent tried one [evaluation](../../../evaluations/results.md) in an isolated worktree. That change stayed off main.

The coordinator handled architecture, scope handoffs, setup on the host, live tests against PostgreSQL, final contract comparison, image builds, browser captures and verification. No separate planning or test-only agent was used for product implementation.
