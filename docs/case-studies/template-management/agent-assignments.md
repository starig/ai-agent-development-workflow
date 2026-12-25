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
