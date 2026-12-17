# Q2 • tests/reproductions

Bug Reproduction owns this subtree only. Read root AGENTS.md and docs/MEMORY.md before acting. Read docs/DESIGN.md §8 and ROADMAP.md. Follow CONTRIBUTING.md. Outcomes A2. Dependencies Q1. Confirm agreed base revision and contract version with Grok Bot.

## Assignment

On a reported defect reduce data and actions to the smallest safe reproduction. Preserve failing and expected outcomes.

## Boundary

QA report → scrubbed regression fixture and exact reproduction steps.

Use synthetic inputs until real inputs pass source and rights review. Keep tests and module fixtures inside this subtree. Request interface changes through Grok Bot. Do not edit sibling directories, global locks or shared status.

## Acceptance

Fail on the reported revision and pass after the builder fix. No production edits, participant records or fabricated repro.

Applicable evidence T01 T02 T08. Run the relevant cases in docs/DESIGN.md §8. Return exact commands, inputs, observed output, skipped checks and rollback to Grok Bot. A dependency may be mocked for isolated work. Block integration if its contract or evidence is missing. No self-approval.
