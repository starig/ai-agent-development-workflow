# Template management from contract to review

A customer message can be edited in a browser while a coding client submits it for review. That made a shared state machine and explicit version checks the first design decisions. The harder failures appeared where independent parts met, especially when the browser displayed a newer response beside older input.

1. [Requirements and acceptance criteria](requirements.md)
2. [Plan and dependency graph](implementation-plan.md)
3. [Agent assignments and evidence](agent-assignments.md)
4. [Reproductions and review corrections](review-findings.md)
5. [Verification and limits](verification.md)

## How the work ran

```mermaid
flowchart TD
    Start[Coordinator wrote requirements and REST contract] --> API[Backend agent]
    Start --> UI[Frontend agent]
    Start --> Tools[MCP agent]
    Start --> Workflow[Coordinator built instructions and evaluation harness]
    API --> Schema[OpenAPI export]
    Schema --> UI
    Schema --> Tools
    Tools -->|Worker slot released| Ops[Infrastructure agent]
    API & UI & Tools & Ops & Workflow --> Integration[Coordinator ran live clients and Compose]
    Integration --> Review[Fresh read-only reviewer]
    Review --> UIRepair[UI owner corrected three defects]
    Review --> OpsRepair[Infrastructure owner removed query logging]
    UIRepair & OpsRepair --> Recheck[Reviewer repeated reproductions]
    Recheck --> Gates[Full verification and clean checkout]
    API -. Isolated branch .-> Exercise[Separate evaluation agent]
    Exercise --> Scoring[Coordinator ran independent probes]
```

## Integration lessons

- **Two writers need two protections.** A version supplied by a stale client fails immediately. For a closer race, the [test](../../../backend/tests/test_templates.py) holds both writers after reading version 1. The mapper's version predicate allows one write. The losing request gets 409, and the event list contains only one update. The [decision record](../../decisions/001-boundaries.md) explains the flush order.
- **A clean export can still describe the wrong input.** The initial PATCH definition and tool discovery suggested clients could send null. Runtime validation disagreed. We tightened the schemas and tested omissions, nulls and empty objects separately.
- **Happy paths miss unintended writes.** Playwright passed the create-to-review flow. A fresh reviewer forced a history error while a draft was dirty. Retry saved the draft. The regression now checks which requests actually left the editor.
- **Ownership can change explicitly.** The logging fix affected the web proxy, Compose command and backend container. The coordinator assigned those deployment files together for the correction while the frontend owner worked on the React code.

The [failure log](../../agent-failures.md) records how these observations changed tests and operating instructions.
