---
name: review-code
description: Review an actual MessageKit change independently for correctness and missing coverage.
---

Invoke `$review-code` in Codex or `/review-code` in Claude Code with a requirement, a diff base and the candidate checkout.

1. Read the acceptance criteria first. Run `git diff --stat BASE...HEAD`, `git diff BASE...HEAD`, `git diff HEAD` and `git status --short` with the agreed base. Inspect untracked source separately.
2. Trace one valid and one rejected write through all affected callers. Check transaction boundaries, duplicate names, stale versions, placeholder literals, schema drift and error disclosure.
3. Test assumptions against source and test assertions. Look for a case that passes current tests yet breaks the requirement. Reproduce safely in disposable state if permitted.
4. Return findings ordered by impact. Do not change production files or treat an untested suspicion as a finding.

Give severity, file and line, trigger, user impact, correction and regression method per finding. If none, identify inspected paths and residual gaps. Finish after covering success, rejection and recovery.
