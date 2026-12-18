# Delivery plan and dispatch matrix

## Dispatch to Grok Bot

Read AGENTS.md explicitly. Inspect the actual checkout and preserve existing changes. Record the base revision and any conflicting guidance. Assign S0 first. Freeze the contract before parallelizing. Release B1, C1, U1, Q1 and D1 to isolated workers once S0 is accepted. Supply each worker the issue, component guide, output paths, permitted fixtures, contract version and required tests. Collect receipts before advancing. Roles can be reused sequentially if only one builder is available. No public release is authorized by this file.

## Gates and sequencing

1. **First review artifact**. S0 → B1 → B2 → B3 for 29 June 2024 while C1 → C1b → C2 and U1 proceed. B2b follows B2, B3 and C1b, and P1 publishes from that registry. Integrate C3, C4, U2, U3, P1, U4 and the local-only G1 walkthrough in dependency order. Adapter discovery, quarantine and the GFM retrofit are specified in [docs/ADAPTER-ARCHITECTURE.md](docs/ADAPTER-ARCHITECTURE.md). Q1 and D1 review throughout. Q2 activates on a failure only. Require T01–T05 for this pass, the adapter removal proof in that note, T09–T10 and a documented reader-test status. If scientific clearance fails, show synthetic evidence and archival counts separately. No live intake.
2. **Quarter 1 if funded**. Review the question with LAS and invited participants if available. Confirm governance and pilot boundaries. Extend the first gate to six passes and run T03 in full. Complete T11 with consent or keep comprehension unknown.
3. **Quarter 2**. E1 through E4, synthetic second case, T06–T07. Gate 1 establishes the reusable adapter runtime these datasets plug into; surveys, transport feeds, survey-context and route-exposure stay in this quarter. Add one rights-cleared environmental source if feasible. Demonstrate module removal for those real modules. Habitat coverage, trade links and network scenarios are separate future rules using the same component template. Do not block the initial proof on real freight data.
4. **Quarter 3**. Run G2 privately. Test appeals and withdrawal, then decide whether to open a small consented pilot. No accountable steward means no intake. Prioritize revisions driven by reader and participant decisions.
5. **Quarter 4**. Rehearse rebuild, retirement, offline display and maintenance transfer with T12. Share an approved extension tutorial, anonymized lessons and openly licensed original outputs. Archive safely if continued stewardship is unavailable.

These quarters are planning assumptions. Reconcile them with host priorities and available resources. No commitment by an external organization is implied.

## Parallel ownership

| ID | Path | Owner | Requires | Outcomes | Tests |
|---|---|---|---|---|---|
| S0 | [packages/contracts](packages/contracts/AGENTS.md) | Grok Bot | - | A1 A2 | T01 T06 |
| B1 | [cases/beki](cases/beki/AGENTS.md) | Prototype Builder | S0 | A2 L1 | T02 T03 |
| B2 | [adapters/gfm](adapters/gfm/AGENTS.md) | Prototype Builder | B1 | A2 | T01 T02 |
| B3 | [pipeline/observations](pipeline/observations/AGENTS.md) | Prototype Builder | B2 | A2 L1 | T01 T02 T03 T04 |
| B2b | [adapters/gfm](adapters/gfm/AGENTS.md), [docs/ADAPTER-ARCHITECTURE.md](docs/ADAPTER-ARCHITECTURE.md) | Prototype Builder | B2 B3 C1b | A1 A2 | T01 T02 T06 |
| C1 | [packages/registry](packages/registry/AGENTS.md) | Prototype Builder | S0 | A1 | T06 |
| C1b | [packages/registry](packages/registry/AGENTS.md), [docs/ADAPTER-ARCHITECTURE.md](docs/ADAPTER-ARCHITECTURE.md) | Prototype Builder | C1 | A1 | T06 |
| C2 | [packages/connections](packages/connections/AGENTS.md) | Prototype Builder | C1 C1b | A1 L1 | T06 T07 |
| C3 | [connections/flood-exclusion](connections/flood-exclusion/AGENTS.md) | Prototype Builder | C2 B3 | A2 | T03 T04 |
| C4 | [packages/gaps](packages/gaps/AGENTS.md) | Prototype Builder | C2 | L1 L3 | T06 T07 |
| U1 | [apps/web/shell](apps/web/shell/AGENTS.md) | Prototype Builder | S0 | M1 L1 | T05 T10 |
| U2 | [apps/web/compare](apps/web/compare/AGENTS.md) | Prototype Builder | U1 C1 | L1 | T04 T05 |
| U3 | [apps/web/evidence](apps/web/evidence/AGENTS.md) | Prototype Builder | U1 C4 | L1 L2 L3 | T04 T05 T07 |
| P1 | [pipeline/publish](pipeline/publish/AGENTS.md) | Prototype Builder | B3 C1 C1b B2b C3 | M1 A2 | T09 T10 |
| U4 | [apps/web/export](apps/web/export/AGENTS.md) | Prototype Builder | U2 U3 P1 | M1 L1 | T04 T05 T09 |
| E1 | [adapters/surveys](adapters/surveys/AGENTS.md) | Prototype Builder | C1 C1b | A1 L1 | T06 T07 |
| E2 | [adapters/transport](adapters/transport/AGENTS.md) | Prototype Builder | C1 C1b | A1 L1 | T06 T07 |
| E3 | [connections/survey-context](connections/survey-context/AGENTS.md) | Prototype Builder | E1 C2 | A1 L3 | T06 T07 |
| E4 | [connections/route-exposure](connections/route-exposure/AGENTS.md) | Prototype Builder | E2 C2 | A1 L3 | T06 T07 |
| G1 | [apps/web/contributions](apps/web/contributions/AGENTS.md) | Prototype Builder | U3 | L2 L3 M2 | T05 T08 |
| G2 | [services/review](services/review/AGENTS.md) | Prototype Builder | S0 G1 | L4 M2 | T08 T09 T12 |
| Q1 | [tests/acceptance](tests/acceptance/AGENTS.md) | QA Bot | S0 | A2 M1 M3 | T01 T02 T03 T04 T05 T06 T07 T08 T09 T10 T11 T12 |
| Q2 | [tests/reproductions](tests/reproductions/AGENTS.md) | Bug Reproduction | Q1 | A2 | T01 T02 T08 |
| D1 | [docs/review](docs/review/AGENTS.md) | Docs Auditor | S0 | M1 M2 M3 M4 L4 | T09 T11 T12 |

## Future component template

Allocate a new ID and directory. Record owner, dependencies, outcome IDs, allowed files, upstream and downstream contract, failure behavior, privacy risks, positive and negative fixtures, acceptance tests and evidence receipt in its AGENTS.md. Add a dispatch row and recheck the dependency graph before assignment.

## A5 dispatch override

Use docs/GROK-HANDOFF.md for current sequencing. Start with independent S0 review and Beki evidence clearance. The original matrix remains the target. Synthetic implementation is partial evidence only.
