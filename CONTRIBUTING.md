# Fleet contribution policy

Proposed workflow for an authorized checkout. No live repository settings are assumed. One issue per branch. Use <type>/<issue-id>-<short-slug> with docs, feat, fix, chore, test, data or review. Treat main as protected and integrate through reviewed pull requests. If issue creation is unavailable, use local task IDs during preparation and record the eventual mapping.

Issue body includes outcome IDs, component, base, scope, non-goals, dependencies, fixture, acceptance, stop condition and accountable reviewer. Use type, phase, area and owner labels from the project taxonomy. Keep private evidence out of issues.

## Review checklist

- [ ] Linked task, authorized scope, owner, base and schema versions match.
- [ ] Exact commands and results supplied. Skips, regressions and rollback explicit.
- [ ] Counts have denominators, dates, units, versions, source and coverage caveats.
- [ ] Missing data remains distinct from zero. No unsupported claim or implied partner.
- [ ] Rights and privacy checked. Visual changes include keyboard, print and greyscale proof.
- [ ] Independent QA and Docs Auditor reports attached. No self-approval.
- [ ] Coordinator updates docs/STATUS.md. Pochita reviews proposed requirement changes.

Grok Bot should establish reproducible local targets for contract validation, fixture checks, case rebuild, web tests, integration, export audit and release audit in S0. Record actual commands and tool versions. This design package contains no working app commands.
