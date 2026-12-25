# Working with several agents

I give each owner a concrete example, a path boundary and a check that could prove their implementation wrong. I keep decisions about the public API and integration in one place. Independent review starts from the requirement and the code.

## A repeatable change

Suppose a user needs to find messages without variables. This is a planning example. The shipped filters are in [REST v1](api.md).

1. Run `$plan-feature` in Codex or `/plan-feature` in Claude Code with the desired result, including whether the filter applies before pagination. Record what an omitted or invalid value means.
2. Write the wire change and its acceptance examples first. Assign a backend migration or query and export to the backend owner. Assign frontend controls and generated bindings to the UI owner. Assign the tool input and HTTP mapping to the MCP owner. Let owners prepare fixtures in parallel.
3. Give each owner `implement-feature` with its paths. Use a branch per worktree for longer tasks. A shared checkout is useful for schema generation if only one writer owns each file. Workers must report boundary changes to the coordinator.
4. Once the schema lands, run `verify-api-contract`. Inspect semantic changes even when every file regenerates cleanly. Review the diff for incidental lockfile or generated churn.
5. Give a fresh reviewer `review-code`, the base commit and acceptance criteria. Ask for prioritised, reproducible findings. Reproduce them with the owner, add a regression test, fix and ask the reviewer to retry.
6. Run `make verify`. Use `analyze-agent-failure` for a confirmed mistake. Record the smallest instruction, test or tool change that prevents recurrence. Never publish a transcript.

## Project configuration

| Purpose | Codex | Claude Code |
| --- | --- | --- |
| Project instructions | [AGENTS.md](../AGENTS.md) | [CLAUDE.md](../CLAUDE.md) imports the shared guide |
| Role definitions | [TOML files](../.codex/agents/) | [Markdown agents](../.claude/agents/) |
| Reusable procedures | [Canonical skills](../.agents/skills/) | [Directory symlinks](../.claude/skills/) |
| Lightweight checks | [hooks.json](../.codex/hooks.json) | [settings.json](../.claude/settings.json) |

Inspect configuration before trusting a checkout. Review project hooks in `/hooks`. A post-tool command inspects the Git index after shell commands or edits. It flags staged whitespace and tracked environment files, including nested ones. It cannot prevent an already executed commit or detect every secret. Run `scripts/check-index.sh` manually before committing. The [Codex project settings](../.codex/config.toml) cap concurrent specialist threads at three. No permission overrides are required.

## Format references

Codex documents [project instructions](https://developers.openai.com/codex/guides/agents-md/), [custom agents](https://developers.openai.com/codex/subagents/), [repository skills](https://developers.openai.com/codex/skills/), [hooks](https://developers.openai.com/codex/hooks/) and [MCP](https://developers.openai.com/codex/mcp/). Claude Code documents [imports](https://code.claude.com/docs/en/memory), [subagents](https://code.claude.com/docs/en/sub-agents), [skill symlinks](https://code.claude.com/docs/en/skills), [hooks](https://code.claude.com/docs/en/hooks) and [stdio registration](https://code.claude.com/docs/en/mcp). Check these references when upgrading either client.
