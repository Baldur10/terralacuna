# G2 • services/review

Prototype Builder owns this subtree only. Read root AGENTS.md and docs/MEMORY.md before acting. Read docs/DESIGN.md §7 and ROADMAP.md. Follow CONTRIBUTING.md. Outcomes L4 M2. Dependencies S0 G1. Confirm agreed base revision and contract version with Grok Bot.

## Assignment

Implement private storage, transitions, access checks, audit history, moderation queue, appeals, withdrawal propagation and export gates.

## Boundary

Authenticated commands → versioned decisions and sanitized public projections.

Use synthetic inputs until real inputs pass source and rights review. Keep tests and module fixtures inside this subtree. Request interface changes through Grok Bot. Do not edit sibling directories, global locks or shared status.

## Acceptance

Mock identities for tests. Deny self-review and replayed writes. Restore from backup and prove withdrawal persists before opening public reads.

Applicable evidence T08 T09 T12. Run the relevant cases in docs/DESIGN.md §8. Return exact commands, inputs, observed output, skipped checks and rollback to Grok Bot. A dependency may be mocked for isolated work. Block integration if its contract or evidence is missing. No self-approval.
