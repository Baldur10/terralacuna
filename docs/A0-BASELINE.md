# TerraLacuna v0.1 · A0 implementation baseline

Audited main at `26e32fdf3784e5d8d6512765ef3531c548d372801a9639b398a87c58af81dad6` (PR #1). This branch records one planning decision and the evidence for starting work. No implementation or release approval.

## Responsibility and sequence

For the pre-handoff programme only, Rahil assigns Astra foundational implementation including S0 in packages/contracts, superseding the Grok-only assignment there and in the [roadmap](../ROADMAP.md). Pochita retains product memory and roadmap ownership. Rahil retains scope, consent and release decisions. Grok retains subsequent fleet coordination and integration, with formal ownership returned at A5. No concurrent writers. Independent QA remains separate.

The roadmap gates integrated B1 on S0. A1 may test isolated scientific functions and synthetic fixtures against provisional local types. Defer shared interfaces, registry edits and integrated B1 acceptance until A2 starts with S0. Each milestone requires separate activation. Use the accepted predecessor revision on an isolated branch.

## Evidence and risks

- MIT LICENSE plus 32 handoff files including 23 instructions, design, memory, status, roadmap and examples. No runnable engine, schemas, app, tests, CI or installed project environment in this tree. Examples are provisional. See [status](STATUS.md).
- Private desk experiment inspected separately. Six passes, 18 slices, manifest, CSV/JSON, figure and 36 reported internal checks. No raster bytes in the bundle. No independent accuracy or participant evidence. Keep private material out of Git.
- Archived classify logic agrees with 9 of 27 proposed state labels. Differences comprise five missing inputs, one water union conflict, three exclusion conflicts and nine unknown footprints. With exclusion 0, flood 0 and water 255 it reports dry. The fixture expects unresolved. These are logical combinations, not pixel frequencies. Product-version semantics and an independent oracle remain open.
- The archive infers coverage from exclusion, infers reference water from a current layer, checks shape and mosaics separately by layer. Require independent coverage and dated reference evidence, full CRS/grid/affine/bounds/mask checks, same-slice tuples and retained conflicts. Keep 20 m analysis separate from 100 m majority display. Clean setup bypasses the lock. Verify pins, checksums, versions and deterministic reruns.
- Preserve MIT copyright and permission notices. Check each source and derivative separately, including applicable year, modification notice and redistribution terms. Check the actual GFM viewer defaults before comparative claims. Until cleared, use synthetic public fixtures and keep archival results separate. No operational advice, local validation, partnership, adoption or impact claims.

## Milestone gates and proposed stack

1. **A1** Start with 29 June 2024. Use locked Python, NumPy and Rasterio for native grid processing. Verify matching GFM documentation before freezing the oracle. Pass T01 and synthetic alignment, overlap and display tests. Keep real T02–T03 pending where inputs are unavailable. Unknown never means dry.
2. **A2** Freeze versioned JSON Schema with Python and TypeScript parity, identifiers and errors. Then integrate Beki and prove T06–T07 with removable survey, corridor and second-case fixtures. Retain incompatible history. Intersection alone establishes neither mortality nor disruption.
3. **A3** Verify Emil skill provenance and Apple guidance when activated. Specify ten screens, tokens, patterns, non-map equivalents, reduced motion and opaque fallbacks. Target WCAG 2.2 AA. Obtain design approval before A4.
4. **A4** Serve immutable manifests to TypeScript, MapLibre and semantic HTML for offline inspection without a database. Keep classification out of the UI. Verify linked evidence, time, gaps and export across four requested viewports and fallback modes.
5. **A5** Review [DESIGN §8](DESIGN.md) T01–T12 with explicit skips, privacy and rights checks, offline rollback and independent QA status. Defer shared intake and server infrastructure until governance is ready.

## Traceability

The [Mozilla brief, pp. 6–8](https://assets.mofoprod.net/network/documents/PUBLIC_2027_2028_Fellowship_RFP-3.pdf#page=6) gives the challenge and selection context. The responses below are project choices. See [outcome ledger](MEMORY.md).

| Brief theme | Proposed proof, all pending |
| --- | --- |
| LAS sensing limits and exclusions | L1 linked views, acquisition and resolution evidence, inspectable unknowns |
| LAS distinctions and collective inquiry | L2–L3 preserve Data, Interpretation, Situated knowledge and Speculation through export. Allow alternative questions and disagreement |
| LAS governance and continuity | L4 private review, consent, appeal, withdrawal and stewardship rehearsal |
| Mozilla community involvement and feasible delivery | M1–M4 accessible offline prototype, reusable methods, consented feedback log and maintenance handoff |

Print A4 landscape at actual size in greyscale. Check patterns, 10 pt minimum captions, source, denominator, date and limits against HTML and CSV. After authorization and consent, alternate map-first and table-first with at least two readers. Ask what zero means, whether a mask proves safety, which denominator applies and what remains unknown. Redesign and retest on any unsafe inference. Comprehension remains untested.

## Reproduce the A0 comparison

From the audited tree, this transcription compares state labels only. It does not run the private archive or qualify as T01.

```sh
git rev-parse HEAD
git ls-tree -r --name-only HEAD
awk -F, 'NR>1 {s=$1==255?"not_acquired":($1==1?"unreadable_or_masked":(($2==1||$3==1)?"observed_water":"observed_dry")); if(s!=$4) bad[$5]++; else ok++} END {print "agree",ok; for(r in bad) print r,bad[r]}' examples/beki-truth-table.csv
```
