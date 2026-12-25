# Contributing

Start with the [quick start](README.md#running-locally) and [owner guide](AGENTS.md). Describe a concrete user outcome, failure cases and affected clients before implementation. Work on a branch, make focused Conventional Commits and keep generated artifacts with their source changes.

Use `make format` before review. Run the [quality gates](docs/quality-gates.md) and include actual results and skipped checks in the pull request. Use synthetic data for reproductions. Never attach a local environment file, session transcript or real message. Reviewers should try a failing input or stale write independently and report severity, location, impact, fix and verification method.
