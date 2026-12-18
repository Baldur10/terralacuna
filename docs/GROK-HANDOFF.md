# TerraLacuna v0.1 · synthetic reference handoff

Grok Bot resumes integration and assignment. Pin the tip of review/a5-grok-handoff, compare against main, protect local changes and review the cumulative diff once. Do not merge the five branches independently. They form a chain. No release approval or independent signoff. Rahil owns release, consent and scope. Pochita owns decisions and product memory.

## Start here

Open apps/web/index.html locally. No server or network required. The paired maps show generated teaching cells only. Try row 14 column 10 on 29 June. The flood code is zero, yet the cell is excluded. The separate five-cell transect is independent of the selected pass. Neither case measures damage or disruption. The local Canvas and plain JS implementation avoids shipping a map service for a fictional rectangle. Use a projected renderer only after real geometry review.

From repository root with Python 3.12, uv and Node 24:

```sh
uv venv --python 3.12
uv pip sync requirements.lock
npm ci --ignore-scripts --no-audit --no-fund
.venv/bin/python packages/contracts/contracts.py
.venv/bin/python -m pipeline.publish.demo
git diff --exit-code -- packages/contracts apps/web/data.js
.venv/bin/python -m unittest discover -s tests/acceptance -p '*_test.py'
node --check apps/web/atlas.js
```

Optional visual QA uses a separate Python with Playwright 1.62.0 and a compatible Chromium. Run python3 -m playwright install chromium --only-shell or set CHROMIUM to an installed executable. Actual browser command was CHROMIUM=/tmp/chromium python3 tests/acceptance/browser.py with temporary @sparticuz/chromium 141.0.0 after the system executable and default download failed. Inspect ignored shots and run pdfinfo shots/print.pdf. Rebuild hash 50f4db466962ba40a82cb5616c96ca34e25ca861c65623ef56e86e6c94e96748 covers compact sorted fixture JSON.

## Receipt chain from A0 233f21857193

| Stage and branch | Result and files | Checks and limits |
|---|---|---|
| A1 feat/a1-science | a53756ad9e4e · science.py, SCIENCE.md, science_test.py, requirements.lock, ignore rules | 3 groups passed. T01 provisional 27 rows, T02 bounded GeoTIFFs, T04 tie and minority. T03 blocked |
| A2 feat/a2-engine | 1b15b07b258f · packages/contracts, registry, connections, gaps, connections/synthetic.py, npm manifests, engine_test.py | 5 cumulative groups passed after fixing a duplicate argument. 55 parity vectors, synthetic T06 and partial T07. Duplicated keys tested, polygon union pending |
| A3 docs/a3-field-atlas | 5e068313e134 · VISUAL.md, shell tokens and guide | Ten screen definitions. Prototype direction approved. Independent design and accessibility review outstanding |
| A4 feat/a4-observatory | 8adfa78231c1 · apps/web HTML, CSS, JS, pipeline/publish/demo.py and browser.py | T04 export and partial T05. 20 captures, mobile tools, keyboard, dates, zoom, masks, three rules, CSV and JSON. Drawer test updated after control moved. Single-page digital A4 proof |
| A5 review/a5-grok-handoff | This revision · integration_test.py, root and component guides, project records and handoff | 7 groups passed, regenerated artifacts unchanged. T09 limited to synthetic payload and tracked filenames. T10 local load only. No independent QA |

Run git diff --name-status HEAD^ HEAD for exact changes on each branch. To roll back, return to the previous branch in a clean worktree. No data migrations, remote deployment or main changes.

## Frozen reference and boundaries

Freeze [v1.0.0](../packages/contracts/README.md) for fixture interchange. Eleven structural record shapes, batch errors, major compatibility and additive fields. Domain validation, complete cross-record references, semantic version migration and secure ingest are separate gates. Schema pass alone never authorizes publication. Historical records persist within the registry instance. Serialize before shutdown. The offline atlas is a compact derived artifact, not a generic loader. Its synthetic transect uses the registered rule engine. The display consumes preclassified states. Keep the source profile and generated fixtures separate.

## Queue in dependency order

1. Grok locks packages/contracts and root lockfiles. QA in tests/acceptance independently challenges masks, 255 semantics, profile-specific truth table, invalid dates and units, unsupported causal statements and sensitive content. Reject unknown references and typed failures across both validators before external ingestion. Raw missing plugin currently raises KeyError. Handle with a typed unavailable result.
2. B1–B3 builders in cases/beki, adapters/gfm and pipeline/observations verify original 18 assets, coverage and dated reference, masks, digests, viewer defaults, rights and July residual. Start with 29 June. Stop on unsupported codes, mismatch or absent independent coverage. Require T01–T04 on reviewed inputs. No live downloads from the app.
3. C1–C4 and E1–E4 builders in packages/registry, packages/connections, packages/gaps, adapters and connections add real support geometry, overlap union, interval uncertainty, distance and network eligibility, durable history, missing-plugin reports and qualified facet review. Require T06–T07. Do not assume exposure is impact.
4. U1–U4 and P1 in apps/web and pipeline/publish implement catalog-driven screens, dynamic rule controls, permalink restoration, failed-layer isolation and complete non-map workflow. See [visual spec](VISUAL.md). Current UI has fixed choices and native grid only. Check 400% reflow, assistive tech, physical greyscale, performance budgets and T05/T10 rollback.
5. G1/G2 remain unimplemented. No intake until stewardship, access review, withdrawal, appeal and restore pass T08. Docs Auditor in docs/review verifies allowlist, MIT and source-specific notices under T09. Rahil authorizes participation before T11. Second maintainer performs T12. No live species locations.

## Public-value review

Use [A0 mapping](A0-BASELINE.md) and [memory](MEMORY.md) against [Mozilla / LAS pp. 6–8](https://assets.mofoprod.net/network/documents/PUBLIC_2027_2028_Fellowship_RFP-3.pdf#page=6). L1 is illustrated by linked codes and exclusions. L2 is structural for four tags, with Data and Interpretation visible. L3 and L4 lack genuine participation and governance. M1 has an offline MIT demonstration, M3 a reproducible checkpoint, M4 a reusable method. M2 participation and public benefit remain untested. No host adoption, partner, ground-truth accuracy or reader outcome. If rights block publication, retain only the reviewed synthetic route. Independent review is required before release.
