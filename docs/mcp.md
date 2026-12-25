# Use MessageKit from a coding client

Start the [local application](../README.md#running-locally). From the repository root, register the server in the client you use. The absolute project path also works when the client launches from a nested directory.

```sh
make setup
codex mcp add messagekit -- "$PWD/mcp-server/.venv/bin/messagekit-mcp"
claude mcp add --transport stdio messagekit -- "$PWD/mcp-server/.venv/bin/messagekit-mcp"
```

Check the entry with `codex mcp list` or `claude mcp list` and reopen the session. To remove it use `codex mcp remove messagekit` or `claude mcp remove messagekit`. To run the stdio process directly use `mcp-server/.venv/bin/messagekit-mcp`. It waits for protocol frames. For a different API origin, pass `--env API_URL=http://127.0.0.1:8001` before the server name in the add command. The default origin is `http://127.0.0.1:8000`. Set `MCP_TIMEOUT_SECONDS` for the HTTP timeout (default 10). No database connection or provider key is needed.

## Try a request

| Ask | Tool and arguments |
| --- | --- |
| Show me all approved English templates. | `list_templates({"status":"APPROVED","language":"en"})` and advance page until total |
| Create an order confirmation template with customer name and order ID variables. | `create_template({"name":"order_receipt","category":"UTILITY","language":"en","body":"Hello {{customer_name}}, order {{order_id}} is confirmed."})` |
| Preview this template using sample customer data. | `preview_template({"template_id":"<uuid>","values":{"customer_name":"Ada","order_id":"A-123"}})` |
| Show me the activity history of this template. | `get_template_activity({"template_id":"<uuid>"})` |

Use the returned UUID. Read the record with `get_template` before modifying it. Send `update_template` the template_id, observed version and a changes object. Both `submit_template_for_review` and `archive_template` take template_id and version. Archiving is terminal. After a timeout, inspect the record before retrying. After a conflict, reconcile the latest version with local edits.

`make test-mcp` runs the adapter tests. Run `make test-mcp-live` only against disposable data because it exercises writes. The [REST contract](api.md) documents the remaining actions available in the browser or API.

## Container transport

With the stack running, build the optional profile once and launch the same stdio entry point. Disable TTY allocation to preserve protocol framing.

```sh
docker compose --profile tools build mcp
docker compose run --rm -T --no-deps mcp
```
