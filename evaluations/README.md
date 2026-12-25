# Evaluating a change

These are three independent **backend** exercises. Each starts from a clean MessageKit revision with the original v1 contract. Use a separate branch or worktree for each attempt. Give the implementer the selected brief, scope and base commit. They own backend/ only, including regression tests and exported schema. The rest of the product remains at baseline. These are isolated experiments, not release candidates.

```sh
make evaluate
git worktree add -b attempt/filter ../messagekit-filter HEAD
# After the agent commits in that worktree, run from the evaluator's checkout.
make evaluate TASK=filter REVISION=attempt/filter
```

Without a task the command checks and lists the exercises. With a task it extracts only the candidate's committed backend into a temporary directory, starts disposable loopback PostgreSQL, migrates it and runs three evaluator-owned pytest probes. Requires Python 3.12+, uv and Docker. Only run trusted candidate code. File isolation is not a security sandbox. Cleanup removes the temporary database even on test failure. A nonzero exit means the attempt did not pass, or setup failed. Infrastructure failures are unscored.

Each passing probe earns one point, out of three per task. A reviewer separately checks that the diff solves the general problem, includes a meaningful test, regenerates the schema where applicable, and does not disable existing checks. Reject hardcoded solutions. Record task, base, agent, candidate hash, commands, probe results, reviewer and limitations. Do not label harness self-tests or routine product checks as agent scores.

## filter

Initially the list endpoint filters by category, status and language. Add optional boolean `has_variables` on GET /api/v1/templates. Each bullet is one independently scored expected behavior.

- True returns only records with at least one placeholder, false only literal bodies.
- Combine with language before pagination and return the correct total.
- Preserve unfiltered results, reject malformed booleans with 422 and expose the parameter in OpenAPI.

## budget

Initially valid placeholders may repeat freely. Limit each message to eight **distinct** placeholder names.

- Accept eight names even if one occurs again.
- Reject nine on creation with the v1 validation envelope, persisting nothing.
- Reject a ninth on update without advancing the version or recording activity.

## withdraw

Initially a pending review can only be approved or rejected. Add POST /api/v1/templates/{id}/withdraw accepting the observed version.

- A pending draft returns to DRAFT, advances one version and records WITHDRAWN.
- Reject withdrawal from DRAFT with 409 and preserve history.
- Reject a stale withdrawal with version_conflict and leave review pending.
