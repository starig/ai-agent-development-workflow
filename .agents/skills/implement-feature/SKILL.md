---
name: implement-feature
description: Execute an agreed MessageKit feature slice within a single owner's paths.
---

Invoke `$implement-feature` in Codex or `/implement-feature` in Claude Code with an approved plan, file boundary and contract.

1. Read AGENTS.md and the module guide. Check `git status --short` before writing. Flag overlapping edits and send contract changes to the coordinator.
2. Capture a failing example in the owner's test suite. Make the smallest complete change. Keep lifecycle enforcement in backend services and preserve client input on conflicts.
3. Run the relevant `make test-backend`, `make test-frontend` or `make test-mcp`, plus lint and type checks. For API changes coordinate regeneration and `make check-contracts`.
4. Inspect `git diff --stat` and untracked paths. Hand the feature to an independent reviewer.

List changed paths, before/after outcomes, commands and unresolved dependencies. Complete when the owner gate passes and any cross-module handoff is explicit.
