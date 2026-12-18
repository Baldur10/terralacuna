# Adapter architecture | Gate 1

Plan for the reusable ingestion runtime. Contract **1.0.0** stays frozen. This note adds no schema, lockfile, or runtime change. Implementation follows the task split below. Base for this plan: `feat/b1-b3-beki-outputs` at `03e2bfe9af3cb0be586bfe6e2aa7b956104924b8620dbbb414dcd97ec49c5f6a`.

**Outcome.** One local adapter runtime can register the reviewed GFM archival layers and a second synthetic adapter, drop either one, and keep the other case and `apps/web` readable. Real survey, transport, survey-context, and route-exposure data stay in Quarter 2 and plug into this runtime later.

**Allowed paths when implementing.** `packages/registry/`, `packages/connections/engine.py`, `adapters/gfm/`, a new `adapters/fixture-transect/`, `pipeline/publish/demo.py`, the shared sanitizer call in `pipeline/observations/beki.py`, the acceptance tests named below, and the unavailable-panel branch in `apps/web/atlas.js`. Regenerate `apps/web/data.js` only by running the publisher.

**Out of bounds.** `packages/contracts/`, `requirements.lock`, `package.json`, `package-lock.json`, raw rasters, secrets, and any live download. `adapters/surveys/` and `adapters/transport/` stay guides until Quarter 2.

**Failure.** A broken, duplicate, cyclic, disabled, or removed adapter is quarantined with a `Gap`. Dependent rules return one `Edge` and one `Gap` with `status: "unavailable"`. Independent adapters, the synthetic atlas, and the web shell keep running.

**Proof.** The removal drill in the T06 section. A passing fixture proves only that fixture.

## What the checkout does today

| Behaviour | Location |
|---|---|
| `Registry.install` rejects every `Layer` whose `sensitivity` is not `"public"`, so Beki's `"derived-counts"` layers cannot register | `packages/registry/registry.py` |
| `join` indexes `reg.modules[rule]`, `reg.modules[left]`, and `reg.modules[right]` and raises `KeyError` when one is gone | `packages/connections/engine.py`; `tests/acceptance/integration_test.py` `test_retired_rule` |
| GFM reads reviewed tables already on disk and refuses a remote asset | `adapters/gfm/adapter.py` |
| Archival `Source`, `Layer`, `Observation`, `Coverage`, `Gap`, and `Run` records, plus the browser payload, live beside the classifier | `pipeline/observations/beki.py` |
| The publisher imports `public_counts` by name | `pipeline/publish/demo.py` |
| The shell requires `atlas.beki` with `synthetic === false` and paints `atlas.beki.passes` | `apps/web/atlas.js` |
| Record shapes, id pattern `^[a-z][a-z0-9._-]*$`, and version pattern `^1\.[0-9]+\.[0-9]+$` are fixed | `packages/contracts/contracts.py` |

`packages/contracts.check()` returns `None` for a valid batch and `{code, index}` for the first invalid or repeated record. Extra fields are already accepted inside major 1. `Edge.status`, `Gap.status`, and `Layer.sensitivity` are free strings, so `"unavailable"` and `"derived-counts"` need no schema change.

`Layer.sensitivity` values the registry will accept are `"public"` and `"derived-counts"`. `"private"` and every other value still raise `ValueError('restricted')` on a direct `install`, which is what `tests/acceptance/engine_test.py` `test_plugins` already requires.

## Two-stage ingestion boundary

External fetchers run outside the observatory build. The build, the publisher, and the browser read immutable reviewed files and their SHA-256 digests.

```
Stage 1  audited CLI, outside publish and outside the browser
         STAC/GFM fetch, later survey CSV jobs, later transport/OSM jobs
         → reviewed artifacts + SHA-256 evidence manifest

Stage 2  observatory
         Registry.discover("adapters/")
           → open(config) → records / read_anchors / public_view
           → packages.contracts.check
           → packages/connections/engine.py
           → pipeline/publish → apps/web
```

Stage 1 for Beki is the reviewed tree under `cases/beki/reviewed/`, including `fetch_gfm.py` and `data/manifest.json`. That CLI is an audited job. `pipeline.publish` and `apps/web` do not import it and do not open a network socket. A future survey or transport fetcher follows the same shape: write files, write a digest list `{path, sha256, bytes}`, stop. Quarter 2 adds those jobs. Gate 1 does not run them.

`open(config)` receives a dict. The only path key is `artifact_root`, a local directory. For GFM the default remains `cases/beki/reviewed`. A value that starts with `http://` or `https://` fails `open` and the adapter is quarantined. `open` recomputes SHA-256 over the evidence files and returns those digests. A mismatch fails `open`.

The evidence manifest and the adapter `manifest.json` are different files. The first lists artifact bytes. The second declares the plugin.

## Adapter manifest and protocol

Each plugin is a directory `adapters/<name>/` with `manifest.json` and a Python module `adapter.py`. Directories with no `manifest.json`, including today's `adapters/surveys/` and `adapters/transport/`, are skipped. They are not errors.

```json
{
  "id": "gfm",
  "version": "1.0.0",
  "contract": "1.0.0",
  "kind": "adapter",
  "capabilities": ["categorical-raster", "archival-counts"],
  "needs": [],
  "access": "derived-counts"
}
```

| Field | Rule |
|---|---|
| `id` | Stable adapter id. Matches the contract id pattern. Equals the directory name. |
| `version` | Adapter package version. Pattern `^1\.[0-9]+\.[0-9]+$` for this gate. |
| `contract` | Must be `"1.0.0"`. Any other value quarantines the adapter. |
| `kind` | Must be `"adapter"`. |
| `capabilities` | Strings the registry stores. An unknown capability stays available as a generic table. It does not crash discovery. |
| `needs` | Adapter ids that must already be active. Empty for both Gate 1 adapters. |
| `access` | `"public"`, `"derived-counts"`, or `"disabled"`. |

`manifest.json` is a plugin descriptor. It is not a `v1.0.0` record, and `check()` is not called on it. `check()` is called on the batch `records()` returns.

`adapter.py` implements this protocol. Names match the methods the registry calls.

```python
class AdapterProtocol:
    def open(self, config: dict) -> dict:
        """Verification report. Includes scientific_clearance, blockers, digests."""

    def records(self, report: dict) -> list:
        """v1.0.0 Source, Layer, Observation, Coverage, Gap, and Run records."""

    def read_anchors(self, layer_id: str, report: dict):
        """(anchor_key, value) pairs, or {'status': 'unavailable', 'reason': ...}."""

    def public_view(self, report: dict) -> dict:
        """Browser payload. Must pass the shared sanitizer before it returns."""
```

This is the same boundary DESIGN §5 already names, with the jobs split so the engine can stream anchors:

| Existing port | Protocol method |
|---|---|
| Verification that `describe` and `read_batches` already require | `open` |
| Validated observations after the adapter | `records` |
| Bounded reader of a projected cell id and a value (`packages/contracts/README.md`) | `read_anchors` |
| Browser projection the publisher writes | `public_view` |

`records()` emits only existing record types and existing fields.

| Record | Required fields besides `id`, `revision`, `version`, `type` |
|---|---|
| `Source` | `publisher url retrievedAt validity licence notice checksum access contact productVersion` |
| `Layer` | `sourceRef description kind phenomenon extent crs start end resolution units method nodata quality provenance licence sensitivity operations` |
| `Observation` | `layerRef featureRef time geometryRef raw unit value flags reason uncertainty lineage access tag` |
| `Coverage` | `targetRef scope method opportunity numerator denominator exclusions reason` |
| `Gap` | `subjectRef facet status reason evidence next time where supported prohibited impact` |
| `Run` | `code environment inputsHash parameters rules outputHash warnings time` |

`Observation.tag` is one of `Data`, `Interpretation`, `Situated knowledge`, `Speculation`. Counts keep a denominator. An empty denominator stays null on the record and is described as unavailable. A missing code stays a reason. It is not stored as zero.

### Anchors

`read_anchors` returns either an iterator of `(anchor_key, value)` pairs or one dict:

```python
{"status": "unavailable", "reason": "cell_grid_not_cleared"}
```

The engine must recognise that dict before it iterates. Iterating it would invent anchors. An empty iterator means the grid was read and contained no anchors. Archival Beki uses the dict, because `grid_status` is `origin_unrecorded` and `read_batches` sets `cells` to `None`. Uncleared cell grids stay out of the join.

### Shared public sanitizer

One function, `packages.registry.sanitize.assert_public`, replaces the private copy `_assert_public` in `pipeline/observations/beki.py`. Every `public_view` calls it, and the publisher calls it again on the payload it writes. The check serialises the view to JSON, lowercases the text, and rejects these tokens, which are the tokens the Beki view already rejects:

`latitude`, `longitude`, `authorization`, `password`, `https://`, `.tif`, `href`

A hit raises `ValueError`. Discovery quarantines that adapter. Contract records may still carry `Source.url`, because that record is not the browser payload. The archival public view may keep the rectangle's `west`, `south`, `east`, and `north` numbers. The token list is unchanged.

### Clearance, blockers, attribution

`open` returns `scientific_clearance`, `blockers`, and `digests`.

The honest archival report has `scientific_clearance: false`, the blocker list from `cases/beki/case.py`, and the SHA-256 digests `verify()` already computes. `open` keeps the current refusal in `adapters/gfm/adapter.py`: an inconsistent report, or a report that sets `scientific_clearance` true, raises. Clearance is an external decision. An adapter does not grant it. Discovery quarantines a self-cleared or inconsistent adapter. The public view keeps `scientificClearance: false` and the sentence that clearance is not granted.

Blockers stay visible on the report and on the public view. A blocker is a limit of observation.

The public view copies the CEMS notice verbatim from `cases/beki/case.py`:

`Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025`

The four epistemic tags stay separate. Situated knowledge and speculation stay "not collected". Their absence is not a count of zero. The view states no flood advice, no dry-ground claim, and no safety claim.

## C1b — discovery, sensitivity, quarantine

Owner: Prototype Builder. Requires C1. Outcomes A1. Tests T06, plus the registry cases below. Code: `packages/registry/registry.py` and `packages/registry/sanitize.py`.

`Registry.discover(root="adapters/")` scans one directory level for `manifest.json`. It never imports a path found inside an evidence file. It never loads code from a URL.

Order:

1. Read each manifest. Quarantine a file that is not an object or that omits a required field. Reason `invalid_manifest`.
2. Quarantine unless `kind == "adapter"` and `contract == "1.0.0"`. Reason `incompatible_contract`.
3. Quarantine `access == "disabled"` without importing. Reason `disabled`.
4. If two manifests share an `id`, quarantine every adapter that declared it and install none of them. Reason `duplicate_id`.
5. On the `needs` graph, quarantine every member of a cycle. Reason `dependency_cycle`.
6. Quarantine an adapter whose need is missing or already quarantined. Repeat until the set is stable. Reason `missing_dependency`.
7. Import `adapters.<name>.adapter` in dependency order. An import error, a missing method, or an exception from `open` quarantines that adapter only.
8. Call `records(report)` and `packages.contracts.check` on the batch. A thrown error or a `check` result quarantines the adapter. No partial batch is installed.
9. `install` each `Layer`. Roll back that adapter's new modules if any layer is rejected, then quarantine it.
10. Keep the protocol, manifest, and report for `active_adapters()`.

Each quarantine appends one `Gap` and stores the entry on `reg.quarantined` keyed by adapter id:

```python
reg.quarantined[adapter_id] = {
    "reason": "duplicate_id",
    "path": "adapters/gfm",
    "gap": gap_record,
}
```

The `Gap` uses the frozen fields. `status` is `"unavailable"`. `facet` is `"provenance"`. `subjectRef` is `adapter.<id>` when that string matches the id pattern, otherwise `adapter.quarantine`. `evidence` includes `registry.discover`. `prohibited` says a quarantined layer is not a zero, a dry reading, or an absence in the world. `impact` says this adapter's layers and views are dropped and other adapters stay active. `next` says to repair or remove the adapter and rerun discovery. `time` is the discovery clock in UTC, not a sensing time.

`active_adapters()` returns the adapters that completed step 10. Quarantined ids are absent there. `discover` returns the registry and does not raise for a bad sibling. An empty `adapters/` directory yields an empty active set and an empty quarantine.

### Sensitivity

```python
if record["type"] == "Layer" and record["sensitivity"] not in {"public", "derived-counts"}:
    raise ValueError("restricted")
```

`"derived-counts"` is how archival Beki layers describe aggregates without a cleared cell grid. `"public"` stays the synthetic-fixture class. `"private"` still raises on `install`, so the existing acceptance test stays valid. Inside `discover`, that raise is caught, the adapter's layers from this pass are removed, and the adapter is quarantined with reason `restricted`. A direct `install` of `"private"` still raises, because callers of `install` are asking for one record.

Layer ids emitted by a quarantined adapter are recorded on the quarantine entry when `records()` produced them, so the engine can say `quarantined` rather than `missing_module`.

## Unavailable edges

Owner: the same C1b change, in `packages/connections/engine.py`. Requires the registry map above.

`join(reg, rule, left, right, run)` today raises `KeyError` as soon as a key is missing. After C1b, a missing or quarantined rule or endpoint returns a two-record batch and does not raise.

```python
{
    "id": "next.effort.unavailable",
    "type": "Edge",
    "version": "1.0.0",
    "revision": "1",
    "ruleRef": "effort",
    "endpoints": ["flood", "birds"],
    "anchor": "unavailable",
    "status": "unavailable",
    "metrics": None,
    "numerator": None,
    "denominator": None,
    "reason": "missing_module",
    "evidence": ["registry"],
    "runRef": "next",
    "limits": "No mortality, closure, safety or causation. The comparison is unavailable because a required module is missing or quarantined."
}
```

`reason` is `"quarantined"` when the missing id is listed on a quarantine entry, and `"missing_module"` otherwise. `numerator` and `denominator` stay null. The denominator is not zero. `limits` keeps the mortality, closure, safety, and causation refusal.

The paired `Gap` uses `packages.gaps.facets` for the relational wording. `id` is `gap.` plus the edge id. `status` is `"unavailable"`. `facet` is `"relational"`. `next` is `Document the missing link`. `subjectRef` is the edge id. `impact` says this anchor has no comparison and other cases stay readable. `time` is the surviving endpoint's `start` when one endpoint is still installed, otherwise the discovery clock.

`check(batch + reg.history)` still runs. A contract failure of this builder raises `ValueError('invalid_or_repeated_output')`. That raise means the engine built a bad record. It is not the signal for a missing plugin. After a passing check, the batch is appended the way a matched join is appended. Earlier history stays in front, unchanged.

`read_anchors` returning `status: "unavailable"` is the same edge shape, with `reason` copied from the adapter (`cell_grid_not_cleared` for archival Beki). The adapter itself stays active, because its aggregate records and public view are valid. Only the cell join is unavailable.

`tests/acceptance/integration_test.py` `test_retired_rule` must expect this batch instead of `KeyError`, and must show that the history recorded before the removal is still the prefix.

## B2b — GFM retrofit and the second adapter

Owner: Prototype Builder. Requires B2, B3, and C1b. Outcomes A1 and A2. Tests T01, T02, and T06.

`adapters/gfm/manifest.json` is the manifest in the protocol section. `adapters/gfm/adapter.py` grows the four methods and keeps the current functions as the internals they call.

| Method | Behaviour |
|---|---|
| `open` | Calls the current case verifier. Returns the report. Refuses an inconsistent or self-cleared report. |
| `records` | Returns the batch `pipeline.observations.beki.records` already validates, including `Source`, `Layer`, `Observation`, `Coverage`, `Gap`, and `Run`. Classification stays in `pipeline/observations`. |
| `read_anchors` | Returns `{"status": "unavailable", "reason": "cell_grid_not_cleared"}` while `grid_status` is `origin_unrecorded`. |
| `public_view` | Returns the current `public_counts` payload and passes `assert_public`. |

Beki layers keep `sensitivity: "derived-counts"`. C1b is what allows them to install. The CEMS notice, the blocker list, and `scientificClearance: false` stay on the public view.

### Synthetic second adapter

`adapters/fixture-transect/` is the second plugin. It is a fixture, not a second river and not an E1 or E2 dataset. It uses the five synthetic cells already described in `examples/corridor.json` and `connections/synthetic.py`. Licence text is MIT. Access is `"public"`. `needs` is empty. `read_anchors` streams `(anchor_key, value)` pairs for those cells. `public_view` contains no place name, no species count, and no trip. `records` emits a small valid `Source`, `Layer`, `Coverage`, `Gap`, and `Run` batch at contract `1.0.0`.

Discovery with both directories present yields two active adapters. A rule that joins two `fixture-transect` layers matches anchors. A rule that asks GFM for cell anchors receives `reason: "cell_grid_not_cleared"`. Neither result suppresses the other.

## P1 — catalog-driven publisher

Owner: Prototype Builder. Requires B3, C1, C1b, B2b, and C3. The publisher change lands with B2b so the registry has something to publish. Outcomes M1 and A2. Tests T09 and T10.

`pipeline/publish/demo.py` stops importing `pipeline.observations.beki.public_counts`. `make()` calls `Registry.discover("adapters/")` and reads `active_adapters()`.

- Each active `public_view` is stored under its adapter id in `atlas.adapters`.
- `atlas.beki` stays the GFM public view. `apps/web/atlas.js` requires that key and requires `atlas.beki.synthetic === false`.
- The local synthetic grid, its classes, and its passes stay generated in `make()`. They are the teaching atlas. They are not an adapter output.
- When GFM is absent or quarantined, `atlas.beki` is still present so the shell guard passes. Shape:

```python
{
    "kind": "unavailable",
    "synthetic": False,
    "contract": "1.0.0",
    "status": "unavailable",
    "reason": "adapter_missing",
    "case": "beki",
    "notice": "Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025",
    "scientificClearance": False,
    "passes": [],
    "blockers": [{"id": "adapter", "status": "blocked", "detail": "The GFM adapter is missing or quarantined."}],
    "focus": None,
    "julyResidual": None,
    "tags": {
        "Data": "No archival counts are loaded.",
        "Interpretation": "A missing adapter is not a dry reading and is not a flood measurement.",
        "Situated knowledge": "None collected.",
        "Speculation": "None collected.",
    },
}
```

`assert_public` runs on this object too. `reason` is `"quarantined"` when GFM sits in `reg.quarantined`.

`paintBeki` in `apps/web/atlas.js` currently assumes `passes` contains the focused row. The T06 shell edit is the branch at the top of `paintBeki`: when `status === "unavailable"`, show the notice, the reason, the clearance line, and the four tags, and skip pass arithmetic. The paired maps, the synthetic transect, and grid export keep working. That is the only `apps/web` edit this plan allows.

Regenerate `apps/web/data.js` by running `.venv/bin/python -m pipeline.publish.demo` after the publisher change. The acceptance bundle test compares that file with `make()`.

## T06 — removal proof

Removing or disabling any one `adapters/<name>/` drops that adapter's layers and views. Dependent rules emit the unavailable `Edge` and `Gap`. The other adapter, the synthetic atlas, and `apps/web` still load.

Drill, from a clean checkout of the implementation:

1. Discover `adapters/` with `gfm` and `fixture-transect` active. Record both public views and one matched fixture edge.
2. Remove `adapters/gfm/`, or set its `access` to `"disabled"`, and discover again.
3. `fixture-transect` is still active. Its matched edge is unchanged.
4. A join that names a GFM layer returns `status: "unavailable"` and a `Gap`, and raises nothing.
5. `atlas.synthetic` is true. `atlas.beki.status` is `"unavailable"` and `atlas.beki.synthetic` is false. Opening the page runs the paired maps. Opening Beki counts shows the notice.
6. Restore `adapters/gfm/` and discover again. The archival view and the CEMS notice return. Clearance is still false.
7. Repeat steps 2–6 with `adapters/fixture-transect/` removed instead. The GFM archival view stays. The fixture rule returns `unavailable`. The synthetic grid stays.

`disabled` and a missing directory are the same outcome for dependents. `disabled` also leaves the provenance `Gap` on `reg.quarantined` even when no rule named the adapter.

## Tests that move with the code

This plan does not edit tests. The implementation does, in the same change as the behaviour:

| Test | Expected result |
|---|---|
| `engine_test.py` `test_plugins` | `"private"` still raises `ValueError`. A new assertion installs `"derived-counts"`. |
| `integration_test.py` `test_retired_rule` | The retired rule returns an unavailable `Edge` and `Gap`. History recorded before removal is the prefix. |
| New registry test | Duplicate ids, a two-node `needs` cycle, a manifest with `contract: "9.0.0"`, and a module that raises in `open` each quarantine one adapter and leave a healthy sibling active. |
| New adapter test | Both Gate 1 adapters discover. GFM `read_anchors` is `cell_grid_not_cleared`. The fixture streams five pairs. `assert_public` rejects a payload that contains `https://`. |
| `integration_test.py` `test_offline_bundle` | Still compares `apps/web/data.js` with `make()` after regeneration. |
| GFM science tests | T01 and T02 stay on the current oracle. The retrofit does not reclassify. |

Commands for the implementation, from the repository root:

```sh
.venv/bin/python -m unittest discover -s tests/acceptance -p '*_test.py'
git diff --exit-code -- packages/contracts
```

The contract diff must be empty.

## Guardrails

- Desk-only honesty. The adapter reports `scientific_clearance: false` and lists blockers. It does not clear itself.
- A missing measurement stays missing. Anchors that were not read, empty denominators, and removed modules are `unavailable`. They are not zeros.
- CEMS attribution stays on every Beki public view, including the unavailable notice.
- Contract `1.0.0` stays the record language. New behaviour uses fields and free strings the schema already allows.
- The synthetic grid and the archival counts stay labelled as different evidence.
- No operational flood advice, no ground-truth claim, no community endorsement, and no assumed host adoption.
- Stage 1 jobs stay outside publish and outside the browser.
- E1 surveys, E2 transport, E3 survey-context, and E4 route-exposure stay in Quarter 2. Gate 1 is the runtime they plug into.
- Registry discovery reads reviewed local directories only. Evidence files are data. They are not executed.

## Task split

| ID | Deliverable | Depends on | Done when |
|---|---|---|---|
| C1b | `discover`, quarantine `Gap`s, `"derived-counts"`, shared `assert_public`, unavailable `join` | C1 | A private layer still raises on `install`. A derived-counts layer registers. A broken sibling is quarantined. A missing module returns `unavailable` and preserves prior history. |
| B2b | `adapters/gfm/manifest.json`, protocol methods, `adapters/fixture-transect/` | B2, B3, C1b | Both adapters discover. GFM anchors are `cell_grid_not_cleared`. The fixture streams pairs. T01 and T02 still pass. |
| P1 | `demo.py` reads `active_adapters()`; `atlas.beki` stays compatible; shell renders the unavailable notice | B2b, C3 | Removing either adapter directory matches the T06 drill. `git diff --exit-code -- packages/contracts` is empty. |

Rollback of an implementation branch is to return to the previous tip. There is no data migration. This document's own rollback is to revert the docs commit that added it.
