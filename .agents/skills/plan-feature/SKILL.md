---
name: plan-feature
description: Turn a MessageKit feature request into a dependency-ordered plan before parallel changes.
---

Invoke `$plan-feature` in Codex or `/plan-feature` in Claude Code with the feature description and affected user journey.

1. Read AGENTS.md and docs/architecture.md. Locate actual callers and tests with `git grep -n` and note any work already present via `git status --short`.
2. Compare docs/api.md to the proposed successful and failing requests. Specify compatibility, stale-write behavior, migration and rollback if relevant.
3. Split by exclusive directory. Assign the schema to backend, generated types to frontend and adapter checks to MCP. Identify which tasks wait for a contract or fixture.
4. Map each acceptance criterion to a command or observable browser outcome. Include a reviewer who did not implement the change.

Return a dependency graph, owner table and checkable acceptance list. End when consumers can implement without guessing wire semantics.
