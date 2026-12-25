# Browser work

- Run commands from `frontend/` with Node 22.14+ and pnpm 10.18.2. Use `pnpm install --frozen-lockfile`. Vite proxies /api to API_URL (default http://127.0.0.1:8000).
- Read ../docs/api.md. Change the API upstream and run `pnpm generate` after export. Never edit src/api/generated.ts manually.
- Query owns server data. Preserve the version the user actually edited until they reload or save. No automatic mutation retries. Keep preview samples in memory only.
- Keep read-only controls outside the draft form. Check retry requests for unintended writes. Derive the preview from the visible body and compare server output before trusting it. Exercise bodyless HTTP failures as well as JSON errors.
- Pair keyboard and small-screen checks with each UI change. Use labelled controls and announced errors. Keep validation and interpolation in src/draft.ts.
- Run `pnpm format && pnpm lint && pnpm typecheck && pnpm test && pnpm build`. For the lifecycle, run `BASE_URL=http://127.0.0.1:5173 pnpm test:e2e` with a running test stack. The browser test creates a real record and deletes it after revision. Use disposable data in case of interruption. Scope list locators by accessible name so notifications cannot satisfy activity assertions.
