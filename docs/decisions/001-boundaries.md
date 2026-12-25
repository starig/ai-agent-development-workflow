# 001 · One write boundary for both clients

**Accepted.** Browser and MCP users can act on the same draft. The backend owns every durable rule. A separate stdio adapter keeps the database URL out of tool configuration and lets tests observe the same HTTP behavior as the browser.

## Consequences

- Pydantic and the domain parser validate content. The browser mirrors the syntax for immediate feedback. A change to placeholder rules needs client and API examples because OpenAPI alone cannot describe extraction and repeated substitution.
- PostgreSQL provides per-language uniqueness. SQLAlchemy checks the loaded version on flush. Comparing a submitted version with the loaded record handles an already stale request. The SQL predicate also protects the window between that read and the write. Flush before inserting activity so a losing update cannot produce an extra event.
- Event history is a compact view of version, action and resulting state. Deleting a draft removes its events. A compliance archive would require a separate retention design.
- Preview renders literal sample values exactly once. There is no template code execution and no delivery. Demo approval endpoints share the lifecycle service so invalid transitions fail in both paths.
- Offset pagination keeps page numbers and totals simple. Concurrent insertions can move items between requests. Large catalogs would need a search index, stable cursors and explicit consistency requirements.
- The local API has no user identity or tenant boundary. Real deployment needs authentication, authorization, audit retention, secret management and a provider integration before exposure.
