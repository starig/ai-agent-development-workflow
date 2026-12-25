# Architecture

```mermaid
flowchart LR
  Browser[React + Query] -->|same-origin /api| Proxy[Vite or web container]
  Client[AI client] <-->|stdio| Adapter[FastMCP + HTTPX]
  Proxy --> API[FastAPI]
  Adapter -->|REST v1| API
  API --> Services[Application services]
  Services --> Domain[Validation + lifecycle]
  Services --> Repository[SQLAlchemy async]
  Repository --> Database[(PostgreSQL)]
  Alembic --> Database
  API -. OpenAPI .-> Types[Generated TypeScript]
  Types -.-> Browser
```

Only the API owns writes. Route handlers validate request shape, services coordinate business rules and transactions, and repositories isolate persistence. PostgreSQL enforces name/language uniqueness even across racing requests. Version checks must be atomic with writes. Activity belongs to the same transaction. A local provider simulates review decisions.

The browser owns unsaved input and sample values. TanStack Query owns fetched state. Local preview is immediate and the REST preview is authoritative for saved content. A stdio process adapts typed tool calls to HTTP with bounded timeouts. It has no database credentials. See the [API contract](api.md) and [decision record](decisions/001-boundaries.md).
