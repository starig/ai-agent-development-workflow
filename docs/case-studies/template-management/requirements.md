# Template management

A team can prepare reusable customer messages in a browser and manage the same records through a local AI client. All demo data stays local. No delivery, authentication, provider account or external inference is required.

## Acceptance criteria

- Migrate a clean PostgreSQL database, seed at least 15 multilingual records across all categories and states, and safely repeat setup.
- Search, combine filters and paginate. Create, preview with repeated variables, edit, submit and inspect the resulting event sequence in the real browser. Confirm before deleting a draft. Show recovery options on errors and stale writes.
- Reject invalid names, duplicate language/name pairs, invalid placeholders, missing and extra samples, forbidden transitions and edits to approved records. Two writes with the same version cannot both win.
- Discover eight tools and call a tool using the official MCP client over stdio. REST validation and outages produce useful bounded errors. No database dependency in the adapter.
- Compare exported OpenAPI and generated TypeScript with committed files. Run lint, type checks, tests, production build and browser journey. Inspect desktop and narrow layouts.
- Record ownership, independent findings, fixes, reruns and limits. Provide reviewable project instructions, skills, hooks, automation and separately runnable evaluation tasks.

The [wire contract](../../api.md) specifies exact behavior. See [verification](verification.md) for evidence.
