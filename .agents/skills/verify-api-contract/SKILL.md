---
name: verify-api-contract
description: Detect OpenAPI drift or breaking MessageKit changes across REST, TypeScript and MCP.
---

Invoke `$verify-api-contract` in Codex or `/verify-api-contract` in Claude Code with a candidate revision, its compatibility baseline and installed dependencies.

1. From the root run `make check-contracts` to export the live app schema, compare committed artifacts and check both clients. Preserve differences before regenerating.
2. Inspect `git diff BASE -- backend/openapi.json frontend/src/api/generated.ts`. Check removed fields, new required inputs, enum changes, nullability, action paths and error shapes against docs/api.md. A clean generation check alone cannot prove compatibility.
3. Trace changed operations through the HTTP adapter. Run `make test-mcp`, `make typecheck` and affected frontend tests. Verify new runtime semantics against the API.
4. Report intentional breaking changes to the coordinator with a rollout order.

Return operation-level mismatches and command results. Complete when both generated files reproduce and all affected callers are accounted for, or report the exact blocker.
