# Implementation plan

1. Inspect the empty checkout, available runtimes, official guides and concurrency limits. Define [acceptance](requirements.md), [architecture](../../architecture.md), [contract](../../api.md) and [ownership](agent-assignments.md).
2. Start three disjoint implementation tasks. Publish the schema early. Build client screens and adapter tests against the written contract while the API is in progress.
3. Assign infrastructure as a worker slot opens. Integrate the generated bindings, scripts and container defaults. Keep orchestration files and independent evaluation checks separate from product code.
4. Run real migrations, seed, connect both clients, exercise stale writes and inspect the rendered application. Give a fresh reviewer the requirements and actual implementation.
5. Reproduce confirmed defects with owners, add targeted checks, fix, request independent recheck and rerun gates. Record outcomes, limitations and instruction changes.

```mermaid
flowchart TD
  Orchestrator --> Contract
  Contract --> Backend & Frontend & MCP
  Backend --> OpenAPI --> Frontend
  Contract --> Infrastructure
  Orchestrator --> Instructions
  Backend & Frontend & MCP & Infrastructure & Instructions --> Integration
  Integration --> Reviewer --> Corrections --> Recheck --> Verification
```
