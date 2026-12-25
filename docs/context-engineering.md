# Context by task

The root guide supplies invariants that matter everywhere. The nearest module guide supplies commands and implementation constraints. A skill supplies a procedure only when the task calls for it. The [case study](case-studies/template-management/implementation-plan.md) records a particular change and is unnecessary for routine edits.

| Task | Open next | Keep out of the initial prompt |
| --- | --- | --- |
| Template validation | [Backend guide](../backend/AGENTS.md), domain parser, validation tests | UI layout and container setup |
| Form recovery | [Frontend guide](../frontend/AGENTS.md), editor and mutation tests, conflict envelope | Migration history |
| New tool argument | [MCP guide](../mcp-server/AGENTS.md), relevant operation and contract test | Database connection settings |
| Independent review | User-visible requirements, diff base, [contract](api.md) | Implementer's conclusions |

## Example handoff

> Own backend/ only. A draft read at version 2 has just been submitted in another tab. Prove a PATCH with version 2 returns 409 and leaves the submitted version and its activity intact. Read the module guide. Run make test-backend. Report the test, exact outcome and any required client work.

The handoff identifies the mutation and the invariant. It gives the owner room to choose a test fixture. When a handoff changes the wire contract, the coordinator updates the example before downstream owners regenerate types. Exchange observations and failing cases, never private reasoning or credentials.
