# Isolated budget attempt

The coordinator assigned one fresh coding agent the eight-distinct-placeholder exercise in a Git worktree based on `198159d`. The agent was restricted to backend/ and received the expected behavior, including preservation of existing reads. The coordinator retained the evaluator and reviewed the diff.

| Probe | Unchanged base | Candidate 10a9ee3 |
| --- | --- | --- |
| Eight distinct names and a repeat | Pass | Pass |
| Reject a ninth name on create without storing it | Fail | Pass |
| Reject a ninth name on edit without advancing history | Fail | Pass |

The agent added write validation, described the input limit in the schema and kept reads and previews compatible with existing records. It added regression tests and reported 41 passing backend tests. The coordinator independently ran the external probes in fresh temporary copies with disposable PostgreSQL. The attempt earned **3/3** for this one task. It does not measure general agent performance.

The local `evaluation/budget` branch contains the candidate. It is intentionally separate from the product. Reproduce from a checkout containing both commits with `make evaluate TASK=budget REVISION=198159d` and `make evaluate TASK=budget REVISION=10a9ee3`. The baseline exits nonzero as expected. A clone containing only main can run a new attempt using the [brief](README.md). The filter and withdrawal tasks have no recorded agent attempts.

As a harness check, the coordinator also ran the filter and withdrawal probes on the unchanged base. Each rejected the baseline in all three cases, as expected for absent features. No agent score was assigned to either run.
