# What changed after failures

These examples occurred during implementation and review. Each record connects a symptom to a check an owner can repeat. See the [review record](case-studies/template-management/review-findings.md) for locations and severity.

## Optional fields advertised invalid writes

### Failure

The initial REST PATCH definition advertised null for omitted fields. The validator rejected explicit null. The MCP changes object also advertised an empty object and null values that the tool refused.

### Impact

A caller relying on the schema could submit an invalid change even with a generated client.

### Root cause

The initial models used nullable defaults to express optional input. Happy-path request examples never tested what a client learned from discovery.

### Resolution

The API omits null from the exposed field types, requires at least two properties including version and validates changes. MCP uses a non-required-key TypedDict with at least one property and forbids extra keys.

### Prevention

Backend and MCP guides now distinguish omitted, unknown and null fields. Check the generated schema and actual stdio discovery in addition to runtime validation.

### Verification

The API schema assertion and invalid PATCH cases passed. The MCP discovery regression failed on the original changes schema and passed after correction. Live update also succeeded.

## Activity retry saved a draft

### Failure

After a failed history request, Retry issued a PATCH as well as a GET when the editor contained unsaved text.

### Impact

A read action could persist an unfinished draft and advance its version.

### Root cause

A shared button inherited the native submit default inside a form that also enclosed history.

### Resolution

The form now contains only draft fields. Save explicitly targets that form. Ordinary buttons default to button type.

### Prevention

The frontend guide and a request-level regression require verifying the absence of writes from read actions.

### Verification

The original component test recorded a PATCH. The independent Chromium recheck saw only the expected history retry, preserved the unsaved text and observed one PATCH on explicit save.

## A newer message appeared in an older editor

### Failure

When a second writer changed the body while keeping the same placeholder keys, the original editor showed the newer rendered preview beside the old text.

### Impact

A user could approve the wrong wording based on an inconsistent preview.

### Root cause

A query cache key included the version, but the preview endpoint rendered the latest stored row.

### Resolution

Render the visible text locally. Compare a saved preview with the server response and surface a mismatch with explicit reload.

### Prevention

A regression supplies the same sample names with a changed server response. The UI guide requires checking the preview against the visible draft.

### Verification

The reviewer saw the original local rendering and a warning until reload. After reload the editor showed the newer message.

## An empty error looked like success

### Failure

A bodyless 503 response to DELETE produced a success notice even though the row still existed.

### Impact

Users could incorrectly believe a draft had been removed.

### Root cause

The client relied on a parsed error object. An empty response has no such object.

### Resolution

Check HTTP success independently of body parsing and provide a fallback message.

### Prevention

Exercise an empty error and a successful 204 separately. Assert the notice and subsequent requests as well as row visibility.

### Verification

The original test reproduced the false notice. Chromium confirmed the failed deletion showed an error without refetch, then a successful retry removed the row.

## Message fragments in access logs

### Failure

A synthetic search phrase appeared in the default web and API access logs.

### Impact

A search for message text could retain that text outside the database.

### Root cause

Default request logging included the query string on both sides of the proxy.

### Resolution

Disable access logs in the web container and both Uvicorn startup paths. This trades request visibility for a smaller local data footprint.

### Prevention

Run `make check-logs` during integration and keep real data out of search examples. Browser history and other proxies require separate consideration.

### Verification

The marker check failed before rebuilding. After the fix, proxied and direct searches succeeded and the reviewer found no marker in either service log.
