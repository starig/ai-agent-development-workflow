# MessageKit REST v1

Use JSON and UUID path parameters under `/api/v1/templates`. Times are ISO 8601 UTC. The generated [schema](../backend/openapi.json) is the machine contract. Coordinate changes here before changing a client.

## Resources

- `TemplateCreate` requires name, category, language, body. Name matches `^[a-z][a-z0-9]*(_[a-z0-9]+)*$` (max 64). Language is a lowercase two-letter code. Category is MARKETING, UTILITY or AUTHENTICATION. Body is 1–4096 characters, nonblank, without NUL characters. A name is unique per language.
- `TemplateRead` adds id, status, variables (unique string names in first occurrence order), version (integer starting at 1), created_at and updated_at. `Category` and `Status` are named enums.
- Each placeholder is exactly `{{customer_name}}` with the same grammar and length as a name. Reserve all braces. Repetition is valid. Samples must match the derived keys exactly, with nonblank string values. Render in one pass, treating samples as literal text.
- `ActivityRead` has id (UUID), action (CREATED, UPDATED, SUBMITTED, APPROVED, REJECTED, REVISED or ARCHIVED), status (resulting state), version and created_at. Draft deletion removes its activity.

## Operations

| Method and suffix | Request | Success |
| --- | --- | --- |
| GET collection | Optional q (case-insensitive literal name/body substring, max 4096 characters), status, category, language, page (default 1, max 2147483647), page_size (10, max 100), sort (updated_at or name), order (desc or asc). Stable id tie-breaker | 200 TemplatePage {items: TemplateRead[], total, page, page_size} |
| POST collection | TemplateCreate | 201 TemplateRead in DRAFT |
| GET /{id} | — | 200 TemplateRead |
| PATCH /{id} | TemplateUpdate with required version and at least one non-null create field | 200 TemplateRead, DRAFT only |
| DELETE /{id} | required query version | 204, DRAFT only |
| POST /{id}/preview | {"values":{"customer_name":"Ada"}} | 200 {"rendered":"Hello Ada"} for body "Hello {{customer_name}}" |
| GET /{id}/activity | — | 200 ActivityRead[] newest version first |
| POST /{id}/{action} | {"version":1} | 200 TemplateRead |

Actions are submit (DRAFT → IN_REVIEW), revise (REJECTED → DRAFT), archive (DRAFT, APPROVED or REJECTED → ARCHIVED), demo/approve and demo/reject (IN_REVIEW → APPROVED or REJECTED). Demo actions are local simulations. Archived is terminal. Each successful update or transition increments version and appends exactly one activity in the same transaction. Creation records version 1. No write on preview.

All errors use `{"error":{"code":"version_conflict","message":"Reload the latest template."}}`. Codes include validation_error (422), not_found (404), duplicate_name, invalid_transition and version_conflict (409). Never automatically replay a failed write. GET /health checks liveness and GET /ready checks database availability (503 on failure).
