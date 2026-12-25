# Independent review

A fresh read-only reviewer inspected the implementation, user-visible requirements, [REST contract](../../api.md), error behavior, concurrency and tests. The browser reproductions used real rendered UI with controlled HTTP responses. The search probe used running services. Locations below refer to the code before correction.

| Severity and location | Reproduction and user impact | Recommended change and applied correction | Independent recheck |
| --- | --- | --- | --- |
| High · [Shared.tsx](../../../frontend/src/components/Shared.tsx) line 67 and [Editor.tsx](../../../frontend/src/Editor.tsx) line 182 at 80c9ad8 | Edit a draft, fail the activity GET and click Retry. A PATCH silently persists the user's unfinished changes. | Give retry an explicit button type and narrow the form boundary. Save now targets only the draft form. | History retried with GET alone, text survived and Save issued one PATCH. |
| Medium · [Preview.tsx](../../../frontend/src/components/Preview.tsx) lines 70–85 at 80c9ad8 | Change the saved message elsewhere while keeping the same sample keys. The editor and preview show different versions. | Render visible input locally. Compare with the server, warn on divergence and offer reload. | The visible text won until explicit reload fetched the new version. |
| Medium · [client.ts](../../../frontend/src/api/client.ts) lines 25–42 at 80c9ad8 | Return an empty HTTP 503 from DELETE. A success toast appears for a row that still exists. | Check the response status independently of the parsed error and retain a safe fallback. | No success message or refetch on 503. A subsequent 204 removed the draft. |
| Medium · [nginx.conf](../../../frontend/nginx.conf) lines 1–8, [Compose](../../../compose.yaml) backend command and [backend image](../../../backend/Dockerfile) at 487318d | Search a synthetic phrase. Both access logs contain it, potentially retaining customer message fragments. | Disable default access logs and add a marker probe in CI. | Direct and proxied requests succeeded. Neither log contained the marker. |

The UI owner reproduced three failing tests before fixing them in `08802f9`. The infrastructure owner reproduced the log failure before `1329f16`. The reviewer repeated all four checks on the rebuilt stack and found no new regression in the touched paths.

The coordinator separately flagged nullable update inputs during integration. See [failure analysis](../../agent-failures.md) for the distinction between contract checks and review findings.
