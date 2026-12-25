---
name: analyze-agent-failure
description: Analyze a confirmed agent defect and verify a targeted prevention measure.
---

Invoke `$analyze-agent-failure` in Codex or `/analyze-agent-failure` in Claude Code with a reproducible failure, requirement and responsible revision.

1. Compare the original example against `git show REVISION`, the module instructions available then, and the expected behavior. Separate confirmed observations from hypotheses.
2. Classify the gap as missing context, ambiguous contract, faulty assumption, architecture or missing check. Prefer a regression assertion over a broad new instruction.
3. Coordinate a minimal correction with the owner. Run the new check before and after, then the relevant owner gate and `make check-contracts` for wire changes.
4. Update docs/agent-failures.md with failure, impact, root cause, resolution, prevention and verification. Exclude private transcripts and customer data.

Deliver the reproducible example and prevention diff. Finish after an independent recheck, or explicitly mark verification pending.
