# Verification record

The integrated product at `1329f16` passed `make verify`. A fresh local clone on different ports also passed setup, startup, verification and shutdown. The primary run used Python 3.13.5. The fresh clone resolved Python 3.14.0 for host checks. Containers used Python 3.13 and PostgreSQL 17. Other local tools included uv 0.14.0, Node 22.14.0, pnpm 10.18.2 and Docker Compose 5.6.1.

## Evidence

| Gate | Observed result |
| --- | --- |
| Setup and data | Fresh PostgreSQL migration and 18 records in five languages across all categories and states. Explicit reseeding preserved the count. The backend owner checked downgrade and upgrade in a disposable database and ran Alembic drift detection. |
| Static checks | Ruff lint and formatting, strict mypy for both Python projects, ESLint, Prettier and TypeScript passed. |
| Backend | 38 pytest cases passed, including concurrent writers, rollback, status protection and exact sample sets. |
| Browser components | 17 Vitest cases passed across two files, including three new review regressions. |
| MCP | 26 pytest cases passed, including protocol discovery. A live SDK client exercised all eight tools against the API, checked refusal to archive a pending review and removed the sample. |
| Contracts | OpenAPI and generated TypeScript matched fresh outputs. Nine MCP contract cases ran again and are already counted in the 26. |
| Build | Vite production build and all three project images built. The local and containerized MCP processes each discovered eight tools and returned three approved English examples. |
| End to end | One Chromium journey created, previewed, saved, searched, edited, submitted and checked history, then rejected, revised and deleted the test record. No HTTP mocks in this journey. |
| Operational checks | All three Compose services healthy. Synthetic search marker absent from the web and API logs. |
| Review | Fresh reviewer independently rechecked [four corrections](review-findings.md) using controlled browser responses and live log probes. |
| Instructions | Five skills passed structural validation and were discovered by the Codex app server. Parsed TOML, JSON and Markdown frontmatter. The index check accepted examples and caught root and nested local env files in a temporary Git repository. |

## Visual checks

Playwright captured the [dashboard](../../screenshots/dashboard.png), [editor](../../screenshots/editor.png), [preview](../../screenshots/preview.png) and [activity history](../../screenshots/activity.png) from the running application. An early narrow view wrapped time labels awkwardly. The frontend owner simplified mobile rows and compacted filters. The final dashboard, editor and activity views had no document-level horizontal overflow at 320, 390, 768, 1024, 1280 and 1440 CSS pixels. Desktop and narrow layouts were inspected visually.

## Boundaries

- CI configuration was checked locally with actionlint. Hosted Actions was not run. There was no push.
- The installed Codex CLI accepted MCP registration in an isolated temporary profile. That profile discovered skills but left untrusted project hooks and agent settings disabled. The hook script was tested directly. Claude Code was unavailable. Neither client's custom role selection, automatic hooks nor conversational MCP calls were exercised.
- pnpm skipped an esbuild install script. Vite removed optimizer comments it could not interpret in a dependency. Both production builds and the browser checks succeeded. No cross-browser, load or accessibility certification was performed.
- The [isolated evaluation](../../../evaluations/results.md) has its own baseline, agent and scoring. Its tests are excluded from these product counts.

For reproduction, see [quality gates](../../quality-gates.md).

The clean checkout used different host ports and a separate Compose project to avoid depending on state in the primary workspace. Its successful shutdown retained the named volume as designed.
