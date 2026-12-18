# TerraLacuna
## Observation-state viewer for satellite data · Case 01: Beki Basin

Product and engineering specification v1.0 • Proposed implementation baseline • Prepared for the Grok development fleet

**Product test** A reader selects a place shown as zero in a flood product, discovers whether a reliable observation was possible, compares a second sensing system, and records what would need to be observed next. Every claim survives a trip from map to paper and back to source.

### 1. Scope and people

The first artifact is an archival Beki-area investigation for public interpretation. The full product is a reusable observatory in which contributors can connect evidence across sensing systems, challenge an interpretation and propose different observations. No warning service, routing advice, inferred wildlife census, public tracking, automated causal judgement or all-purpose GIS editor.

| Reader and task | Success condition |
|---|---|
| Citizen reading a printed exhibit | Explains why an excluded pixel cannot establish safety. Finds source, time and limitations without a phone |
| Scientist reproducing an intersection | Recovers assets, slice IDs, geometry, rule version, numerator, denominator and exclusions |
| Ecologist checking a putative absence | Can distinguish habitat, occurrence, survey effort and actual non-detection |
| Artist or curator composing an inquiry | Exports a reproducible juxtaposition and frames an alternative question without editing measurements |
| Local contributor contesting a map | Chooses visibility and attribution, sees review reasons and can withdraw |
| Steward maintaining the observatory | Can retire an unsafe layer, review dependencies and restore an archived case |

**Priorities** P0 is one dependable pass, its native evidence, accessible comparison, download and an illustrative review. P1 covers all six passes and extensibility tested on synthetic environmental layers. P2 introduces consented collaboration and one reviewed external layer. P3 is transfer to another geography with documented stewardship. Full feature specifications below are targets. Progress lives in STATUS.

### 2. Information architecture and interactions

Entry / lists cases with place, time span, purpose, data status and last review. /cases/{caseId} opens the case introduction, footprint caveat and a single primary action, Compare observations. /cases/{caseId}/compare accepts version, pass, left, right, rule and view parameters validated against the public catalog. /methods/{version} exposes rules, reproducibility, rights and known gaps. /questions lists approved public questions. /review is private and only appears when moderation is enabled.

Desktop wireframe at 1280 px

    TerraLacuna       Case 01    29 Jun 2024 UTC     Methods   Print
    Beki-area rectangle • archival • no local validation
    ┌──────────────┬───────────────────┬───────────────────┬──────────────┐
    │ Layers       │ A Flood layer     │ B Observation     │ Evidence     │
    │ Time         │                   │   states          │ Source code  │
    │ Connections  │       +           │       +           │ Quality      │
    │ Coverage     │                   │                   │ Connections  │
    │ Reset        │ Scale + legend    │ Scale + legend    │ Ask / export │
    └──────────────┴───────────────────┴───────────────────┴──────────────┘
    Counts and exclusions  |  Accessible records  |  Open questions

- At ≥1200 px use 200 px controls, flexible equal maps and 296 px inspector. At 768–1199 collapse controls and dock evidence below. Below 768 switch between A/B tabs at the same extent with persistent selection, summary, legend and an expandable evidence sheet. At 320 px all core tasks remain available without horizontal page scrolling.
- Default to 2024-06-29_asc after clearance. A reproduces flood codes alone. B shows derived states. Neither purports to reproduce a vendor's default viewer. One viewport, two independent legends, synchronized cursor and focus. Allow swipe as an optional enhancement. Keyboard toggle and full text comparison remain available.
- Selecting a point pins the native grid cell, source IDs, UTC interval, code meanings, uncertainty and display mix. On a coarse view, first show block composition, then allow a native cell drill-down. Never infer a count from a rendered screenshot. Escape clears selection and returns focus. Reset restores versioned defaults. A keyboard-accessible sample list and grid row and column lookup offer equivalent evidence without a pointer.
- Pass picker shows dates, ascending or descending orbit, per-pass coverage and available assets. Keep the geographic selection across passes, recompute its evidence and announce unavailable coverage. Explicitly distinguish pass changes from time series trends. Cancel stale loads and reject responses from a previous selection.
- Layer drawer groups phenomenon, observation opportunity, context and contributions. Each card exposes native scale, time range, rights, provenance, quality, visibility and opacity. Reordering changes rendering only. Keep masks visible by default. Hiding them leaves an explicit warning. Disabled combinations give reasons and a compatible alternative.
- Connections presents compatible registered rules for the selected sources, input roles, unit, time tolerance and denominator before calculation. Selecting one highlights both endpoints, displays matched and unmatched groups, and opens the rule explanation. Filters refresh counts with scope labels. Whole-box values stay pinned separately from selected-area values.
- Inspector order is observed values, ability to observe, derived relations, disagreements, next question, sources. Expose the evidence behind every result in one action. A permalink reproduces public, versioned views only. Missing versions open a warning and a deliberate choice of a newer version. Never silently substitute.
- Loading skeletons carry text. Failed tile, missing record, unavailable service, withheld source, zero matches and empty selection get distinct messages. A failed panel retains the other panel and retry. Disable stale exports. Provide a text table and approved static figure when WebGL or scripting fails. No blank tile masquerades as dry land.

### 3. Visual and accessible design

Use the locked name and subtitle. Place “Beki-area rectangle, not a basin boundary” directly beneath the subtitle. Archival field instrument and print catalogue. Paper #F5F3EE, ink #181816, decorative 1 px hairline #D6D1C7. Grotesk UI, IBM Plex Mono for timestamps, coordinates, STAC IDs and denominators. Use locally licensed fonts with system fallbacks. Body 16/24 px, metadata 14/20, headings 24/30, case title 32/38. Spacing 4/8/12/16/24/32 px. Ink borders for controls, visible focus and legend boundaries.

| Compatibility ID | Display wording | Colour and redundant pattern |
|---|---|---|
| observed_water | Mapped water, with flood or water-only subtype | #1B5E8A white horizontal strokes, F or W marker |
| observed_dry | No mapped water in valid inputs | #E8E3D8 short ink ticks, 0 marker |
| unreadable_or_masked | Excluded from classification | #C98A2E diagonal ink hatch, X |
| not_acquired | Outside verified acquisition | #FAF9F6 dotted grid, open circle |

An unresolved record uses null state with an ink question-mark overlay and textual reason, excluded from substantive state totals and counted separately. Preserve raw observations even where unresolved. The four epistemic tags Data, Interpretation, Situated knowledge and Speculation are ink-bordered words. Tag, moderation status and scientific quality are distinct dimensions.

Target WCAG 2.2 AA. Test logical keyboard order, skip link, named controls, screen-reader summaries, focus return, reduced motion, high contrast, 200% zoom and 400% reflow. Aim for 44 px targets. Verify normal text contrast ≥4.5:1 and meaningful non-text boundaries ≥3:1. Do not rely on hairlines or colour alone. Announce deliberate selection and completed calculations, never every pointer move. Externalize strings, dates and units. Show UTC explicitly. Require speaker review before describing a translation as validated.

Print A4 landscape with synchronous extents, date, scale, north, patterns, ruler, box description, native and display resolutions, count fractions, missing categories, legend, attribution, limitations, version and stable textual source. Use an optional second sheet for claims and audit details. Test physical greyscale at actual size, 10 pt or larger captions and ordinary office margins. Offer accessible HTML and CSV alongside print.

### 4. Beki scientific baseline

Private source paths are relative to beki-demo/. Reuse the question and verified assets. Review the pipeline before importing it. Study rectangle EPSG:4326 [90.5,26.2,91.4,26.95]. Equi7 tile AS020M E039N024T3, archived CRS EPSG:27703, 20 m nominal cells. Archive reports 4312 rows × 4702 columns. Confirm projected window versus actual polygon inclusion and publish the boundary rule. Do not silently change the historical denominator.

| Pass UTC | Archived valid exclusion cells / 20,275,024 rectangular window | Archived excluded and flood-zero / all flood-zero |
|---|---:|---:|
| 2022-09-27 desc | 20,255,484 | 10,522,700 / 20,173,189 |
| 2024-06-29 asc | 18,302,657 | 9,867,037 / 17,662,801 |
| 2024-07-04 asc | 13,032,774 | 7,067,513 / 12,717,993 |
| 2025-06-29 asc | 13,018,084 | 6,943,991 / 12,896,530 |
| 2025-07-06 asc | 18,318,124 | 9,575,710 / 18,264,788 |
| 2025-07-08 desc | 2,799,189 | 753,495 / 2,151,758 |

Source output/observation_states.csv. Archived descriptive counts only. On 29 June 2024 the rounded intersection is 55.9% of flood zeros. No error rate or estimate of concealed flooding follows. The smaller footprint in July 2025 makes comparisons especially misleading. Do not average the percentages. No terrain-specific attribution without reason codes. No field validation.

**Ingestion** Freeze the 18 item IDs from data/manifest.json, three slices per pass. Resolve EODC STAC assets exclusion_mask E, ensemble_flood_extent F, ensemble_water_extent W, reference_water_mask R. Validate asset presence per item, product version, band specification, NODATA and metadata against authoritative documentation. Record actual R availability separately. Inspect source masks and acquisition polygons before boundless clipping. Baseline file hashes are immutable. Log source and clipped hashes separately. Pin Python, GDAL, PROJ and lockfile dependencies. A changed source requires a diff and new revision. Do not rewrite the expected manifest during verification.

**Alignment** Require identical CRS, affine transform, resolution, origin, rotation, window, extent, shape and pixel convention across the selected stack. Fail on half-cell shift. Document deliberate reprojection as a new artifact with nearest-neighbour categorical sampling and a validity mask. Preserve geometry. Verify tuple consistency within each item before mosaicking. Rank complete same-slice tuples by acquisition time then item ID. Keep the winning ID and all candidate counts. Quarantine disagreement between overlapping valid values. Never compose a tuple by silently filling from different slices. If no complete tuple exists keep partial evidence and flag missingness. R is matched separately by region and compatible vintage.

**Conservative truth table** Confirm code semantics per version before release. Normalize provider nodata to N, retain original codes. Apply rows in order. Independently record anomalies, including contradictory coverage. Outside verified footprint with valid signals is a conflict.

| Condition | Result |
|---|---|
| Invalid code, incompatible geometry, contradictory coverage or conflicting slices | Unresolved, retain reason. Reject entire mismatched grid |
| Independently verified outside acquisition and no contrary signals | not_acquired |
| E=N | Unresolved coverage, even if F appears valid |
| E=1, F=1 | Unresolved conflict, retain exclusion flag |
| E=1, F=0 or N, any W | unreadable_or_masked. W cannot override exclusion |
| E=0, F=N or W=N | Unresolved missing input. Display valid raw signal separately |
| E=0, F=1, W=0 | Unresolved under the documented union semantics |
| E=0, F=1, W=1 | observed_water, mapped flood subtype |
| E=0, F=0, W=1 | observed_water, water-layer only. Report R separately |
| E=0, F=0, W=0 | observed_dry, no mapped water |

Reference water can include seasonal water. R=1 is evidence of a baseline designation. Never imply current detection from R, or identify every water-only location as permanent. Verify version-specific union semantics before interpreting disagreement.

**Audit** Generate the full E×F×W cross-tab including N and unexpected categories. Four states plus unresolved must sum to window cells. Report excluded / valid E alongside intersection / F=0 and E missing among F zeros. Distinguish zero denominator from zero numerator. For 8 July 2025 reconcile 2,799,189 − 2,151,758 − 18,188 − 337,692 = 291,551 residual. Check matrix cells, F valid outside E and masks. This residual alone cannot count false dry assignments. Compare historic and corrected pipelines with transition counts and reason codes. Archive verify.py repeats the negative test from analyze.py. Use an independent expected table.

**Display** Count at native scale. Use a 5×5 modal class overview where grids permit. Report ties as mixed. Keep partial edge blocks and show valid fractions. Show missing and masked shares even when another class wins. A mode may represent less than half. Derive areas only after verifying projection and cell area method.

### 5. Modular architecture and contracts

Use a static publication pipeline first. Python, Rasterio, NumPy, GeoPandas and a locked environment produce immutable artifacts. A TypeScript application with MapLibre and a semantic HTML companion reads the same catalog. No database or signing service is required to inspect an approved case. Add FastAPI and PostGIS when shared contributions are enabled. These choices are proposed defaults. Replace an implementation behind the same contract.

    Case manifest → registry → source adapters → validated observations
                                             ↘ coverage and effort
    Observations + coverage → connection rules → evidence graph → gap facets
    Versioned catalog → map / records / inspector / print / accessible export
    Contributions → private review → approved public projection → inspector

**Package boundaries** A case selects modules by ID. Adapters own vendor quirks. Contracts define stable shapes. The engine handles common joins. Each rule defines one question. Views read descriptors and evidence. Contributions reference immutable versions. No vendor identifiers in common UI logic, no executable plug-ins loaded from remote data and no case switch in the connection engine.

#### Shared record dictionary v1

IDs are stable namespaced strings. References pin revision and identifier. Times are UTC ISO 8601 half-open intervals [start,end), with a precision field for uncertain dates. Unknown time is null with a reason. Public geometry is GeoJSON longitude, latitude in WGS84. Analysis uses a declared projected CRS and distance or area units. Retain native support geometry and horizontal uncertainty. Missing optional values carry reasons when scientifically material. Validate at ingestion and publication.

| Record | Required content and invariants |
|---|---|
| Case | id, revision, title, area geometry reference and selection rule, context, allowed passes, layers, rules, default view, limitations, rights and review owner |
| Source | id, revision, publisher, source URL, retrievedAt, validity, licence, modification notice, checksum, access class, contact role, product version |
| Layer | id, revision, sourceRef, kind, phenomenon, support, time semantics, units, resolution, effort or coverage reference or explicit unknown, processing method, compatible renderer, legend and text formatter |
| Observation | id, layerRef, featureRef, time, geometryRef, raw value, unit, normalized value or null, quality flags, reason, uncertainty, lineageRefs and access |
| Coverage | targetRef, scope, method, measured opportunity, valid fraction with denominator, exclusions and unknown reason. Survey effort retains protocol and effort units |
| Rule | id, version, typed input roles and cardinality, predicates, time window, missing-data policy, native supports, units, aggregation, interpretation limits and tests |
| Edge | id, ruleRef, ordered endpoint refs, anchor, match status, metrics, numerator, denominator, reasons, evidenceRefs, runRef and restrictions. An unmatched target is null |
| Gap | id, subjectRef, facet, status, reasons, evidenceRefs, compatible next observation, timestamp and revision |
| Contribution | id, targetRef and revision, kind, epistemic tag, text, author alias or anonymous, consent scope, attribution, precision ceiling, rights, visibility, review status and revision |
| Review | id, contributionRef, reviewer role, decision, reason, public rationale, appeal link, timestamp and superseded version. Keep private data out of public projections |
| Run | id, code revision, contract version, environment digest, input hashes, normalized parameters, rule versions, output hashes, warnings and execution time |

Kinds include categorical raster, continuous raster, point event, survey event, polygon, network edge, flow and time series. Use capability flags so a new type can supply a generic table fallback. Keep known zero, not surveyed, unavailable, withheld, incompatible and failed distinct. The most restrictive source access propagates to derived products until disclosure review. Public IDs cannot be reversible encodings of private coordinates.

**Ports** Adapter.describe supplies a descriptor. Adapter.read returns bounded native batches and coverage. Validator.check emits structured errors. Rule.supports evaluates descriptors with reasons. Rule.evaluate streams anchored results. Facet.explain returns evidence and an actionable question. Renderer.legend, Renderer.draw and Renderer.text consume the same published descriptors. Build registry from reviewed module manifests, rejecting duplicate IDs, cycles, missing inputs, unhandled major versions and unsupported required capabilities. Additive optional fields increment minor versions. Breaking changes require a reader migration, fixture and parallel old release.

**Distribution** catalog.json points to immutable cases/{case}/{revision}/manifest.json. Each manifest indexes summaries, approved samples, rules, sources, text alternatives and checksummed relative asset paths. Use chunked native queries or approved samples for exact inspection, categorical tiles for display, GeoParquet for analysis and small GeoJSON for display. Never ship full raw stacks to the browser. Cache by version and input hash. Publish assets first and atomically swap catalog last. Roll back by restoring the prior safe catalog, excluding withdrawn content.

**State and communication** A single view state holds case revision, pass, layer roles, rule, selection, extent, filters, units and request sequence. SelectionChanged, PassChanged and RuleChanged invalidate dependent evidence. DataReady carries revision and sequence. Ignore mismatches. SourceRevised invalidates derived edges and prompts re-review of pinned comments. ContributionWithdrawn purges all publication projections. Event names denote local state actions initially. No message broker needed.

### 6. Connection rules and measurable gaps

Each rule states a narrow question. Start with every anchor, preserve unmatched rows, deduplicate candidate IDs, then evaluate compatibility in order of permissions, spatial support, time, measurement opportunity and semantics. Do not treat withheld matches as absence or reveal their counts. Many-to-many joins retain edge records. Aggregate unique anchors, dissolved areas or split segments once. Log invalid geometry and failed transforms. Use exact predicates after indexed bounding-box filtering.

| Rule | Unit and method | Admissible reading and limits |
|---|---|---|
| flood.exclusion.v1 | Exact aligned native E and F. Count E=1 and F=0 over F=0 | Product coding intersection only |
| habitat.coverage.v1 | Clip union of eligible habitat polygons to study area. Intersect native cell footprints. Report excluded area and unknown area separately over in-area habitat area | Habitat model coverage. No individual count |
| survey.context.v1 | Retain all target areas. Intersect authorized survey uncertainty envelope and match survey interval against pass interval. Boundary-only ambiguity is flagged. Report suitable surveys / target areas assessed, grouped by protocol | No dated match means no comparable record. Non-detection requires adequate documented effort for target taxon |
| route.exposure.v1 | Split unique road or waterway edges at cell boundaries. Assign shared boundaries deterministically once. Sum length by evidence state over total selected length, including outside coverage | Exposure only. Geometry gives no actual trips or closure |
| trade.link.v1 | Join documented origin, destination, commodity and reporting period to compatible network or market identifiers. Keep ambiguous paths unassigned | Documented flow or modelled scenario explicitly separated. No inference of a shipment from a road |
| access.scenario.v1 | Compare feasible paths between specified nodes under stated edge exclusions. Show disconnected pairs and unknown status separately | Sensitivity exercise only. Never issue route guidance |

Default contemporaneity requires intersecting known intervals. A rule can add a separately labelled context window with ecological justification. Historical records stay historical. Coarse dates spanning an event indicate possible concurrence only. An uncertainty envelope straddling boundaries yields ambiguous membership. Preserve native pixel and feature support. A finer display adds no certainty. To compare passes, report individual coverage and any common-support denominator explicitly.

**Gap facets** For each subject show spatial coverage, timing, resolving power, instrument quality, survey effort, economic evidence, supported relationships, access restrictions and representation. Each facet returns supported, limited, unknown, conflicting or inapplicable, a reason, sources and next question. Never sum into a universal score. Filters can show multiple simultaneous limitations with logical AND or OR and an explicit eligible population. Absence of a public contribution says nothing about local knowledge.

**Worked extension test** Use a clearly synthetic 100 m corridor in five 20 m cells with classifications flood, excluded, excluded, no mapped water and unresolved. Expected lengths are 20, 40, 20 and 20 m respectively over 100 m. Add a survey event from 2018 and an event in 2024 on the other side of the boundary. For a 2024 selection neither qualifies. Keep the historic one as context. A documented annual shipment without a specified path cannot be assigned to this corridor. Show the question “What observation would establish whether travel changed?” No finding about Assam follows.

**Adding modules** Supply a layer manifest, rights, adapter or existing adapter ID, coverage semantics, legend, accessible text, test fixture and two rejection cases. Register via discovery in a new directory. For a connection supply role selectors, spatial and temporal contract, evaluator, denominator, public explanation, privacy gate and fixture. Run both old and new examples. Adding a second synthetic case must require only manifest and assets. A novel rendering primitive may add a renderer behind its port, never a forked viewer. Remove a module and verify dependent connections disable with reasons while unrelated cases work.

### 7. Participation and governance

The first release provides a local draft and a labelled fictional example. No unsolicited upload. Real contributions open only after a named accountable operator, participants and reviewers agree to terms, safeguards and resourcing. Participation includes influence over categories, display precision, retention and which questions deserve attention.

**Flow** Select a public target and revision. Choose annotation, blind spot, dispute, alternative question or proposed observation. Choose Data, Interpretation, Situated knowledge or Speculation. Enter text, evidence and context. Preview the exact audience, attribution, location precision, reuse rights, retention and withdrawal route. Save privately or submit with explicit consent. No default public checkbox. Data requires an inspectable source. Oral accounts need no forced public citation. Label modelled estimates. Review decisions never convert testimony into sensor values.

**Example, fictional** An artist selects an excluded cell and adds a Speculation asking whether seasonal access changes here. A reviewer requests removal of an identifying landmark. A revised broad-area question is approved with consent. A scientist adds an Interpretation referring to the mask. The original raster stays unchanged. A later disagreement is displayed beside both records. Withdrawal removes the question and rechecks dependent public excerpts.

**Permissions** Visitors read approved material. Contributors control their own drafts, revisions, appeals and withdrawals. Reviewers inspect assigned items and request edits, approve, reject or restrict with reasons. They recuse from their own submissions. A separate steward resolves appeals, handles takedowns and pauses intake. Maintainers operate infrastructure without editorial authority. Sensitive locations, personal data and community restrictions override open publication. Never use AI to adjudicate lived experience.

**Lifecycle** Draft → submitted → in review → changes requested → resubmitted or approved or rejected. Approved → published only after consent and disclosure checks. Published → disputed with visible context or immediately restricted for safety. Rejection or restriction can be appealed to a different reviewer. Withdrawal from any stage hides the public projection at once, invalidates caches, search, downloads under our control and derived views. Log a minimal non-identifying tombstone. Warn that third-party downloads cannot be recalled. Do not put revocable content into irreversible public releases.

**Service contract for P2** GET /v1/cases/{id}/revisions/{rev} and GET /v1/edges?anchor=&rule=&cursor= return authorized versioned views. POST /v1/contributions creates private drafts. PATCH /v1/contributions/{id} requires If-Match. POST child actions submit, review, appeal and withdraw record explicit transitions. Enforce per-object authorization, CSRF protection for cookies, idempotency keys for mutations, rate limits, sanitized plain text and no attachments initially. Reject malformed input with 422, stale revisions with 409, undisclosed resources with 404 and excessive requests with 429. Never reveal private geometry in error bodies.

**Operating proposal** Before pilot agree languages, reviewer availability, compensation, rights and retention with participants. Proposed limits are weekly review, immediate safety restriction, appeal acknowledgment within seven days, inactive private draft purge after 30 days with notice and backup expiry within 30 days. Confirm feasibility before enabling intake. Restore must replay withdrawals before serving. If nobody can operate review, close submissions and retain only the approved static scientific archive. Quarterly stewardship review covers hosting costs, broken links, licence changes, moderation burden and decisions shaped by contributors.

### 8. Acceptance, release and learning

| ID | Test and observable pass condition |
|---|---|
| T01 | Independent 27-case E/F/W oracle, unexpected code, invalid mask and independent footprint. No N becomes dry |
| T02 | Half-cell shift rejected, reversed slice ordering yields same result, cross-slice fill prohibited, conflict quarantined |
| T03 | Six cross-tabs reconcile. July residual explained. Empty denominator shown as unavailable. Independent clean rebuild matches actual data hashes and counts or documents a reviewed revision |
| T04 | 5×5 ties, modal minority, partial edges and mixed blocks retain native counts. Selected raw record matches evidence export |
| T05 | Keyboard-only, screen reader, mobile, slow network, stale selection, WebGL failure and A4 greyscale test preserve the inquiry |
| T06 | New case, survey layer and corridor rule installed and removed without shared engine or UI diffs. Preserve unmatched historical and incompatible records |
| T07 | Synthetic lengths sum to 100 m. Duplicated polygons add no area. No unjustified route, species abundance or causal claim |
| T08 | Unauthorized read denied, reviewer self-approval denied, concurrent update rejected, appeal reassigned, withdrawal absent after restore |
| T09 | Verify code and data rights separately. Compare public artifacts against allowlist, scan links, logs, metadata and exports for sensitive information |
| T10 | Reproduce an approved permalink offline from a versioned bundle. Failed layer leaves remaining evidence readable. Rollback restores the safe version |
| T11 | Run comprehension protocol and record anonymized answers, misunderstandings and revisions. No claimed benefit from a convenience sample |
| T12 | A second maintainer rebuilds the case with documented commands, retires a source and completes the stewardship drill |

**Reader protocol** After authorization, invite at least two consenting pilot readers with different backgrounds. Alternate map-first and table-first order. Ask without coaching what a zero means, whether a masked place is safe, which units and time apply, what a fraction divides by, whether a missing survey proves absence, and what they would observe next. Both must avoid the safety inference and find the denominator and uncertainty. Any unsafe reading triggers redesign and retest. Record counts over readers tested. No readers means untested. An independent environmental accuracy study would separately require dated, suitable independent evidence, sampling design, permission and reporting by stratum.

**Performance budgets, proposed** Initial compressed app shell ≤500 KiB excluding optional map runtime, fonts and data. First usable text comparison ≤3 s on a documented 4G mobile profile. Load expensive panels on demand, limit concurrent requests and provide retry. Measure five cold runs and report median and worst. No third-party tracking or external basemap by default. Publish no unreviewed URLs or user-entered HTML.

**Release packet** Include versioned source revision, installation and lock instructions, rights ledger, hashes, raw-to-derived lineage, rule definitions, tested environments, evidence counts, print proof, unresolved risks, contributor controls and rollback procedure. Separate MIT code from upstream data and independently licensed original materials. Confirm required notices, including “Contains modified Copernicus Emergency Management Service information [Year]” with applicable year or years. Do not redistribute uncertain assets. If publication is blocked, keep a private audit and offer only an explicitly synthetic example or rights-cleared table through authorized channels.

### 9. Source register

- [Mozilla RFP, LAS pp. 6–7](https://assets.mofoprod.net/network/documents/PUBLIC_2027_2028_Fellowship_RFP-3.pdf#page=6) informs outcomes and governance.
- [CEMS layer descriptions](https://confluence.ecmwf.int/spaces/CEMS/pages/242067378/Web%2BLayers) and [terms](https://global-flood.emergency.copernicus.eu/terms-of-service/) inform code interpretation and attribution. Recheck versions and exact supplier conditions.
- [Earth Engine spatial joins](https://developers.google.com/earth-engine/guides/joins_spatial) and [Foundry left intersection](https://www.palantir.com/docs/foundry/pb-functions-transform/geoIntersectionLeftJoinV1) inform relational design.
- [Global Fishing Watch](https://globalfishingwatch.org/platform-update/2024-may-data-download-portal-new-dataset-released-featuring-vessel-detections-from-sentinel-1-sar/) illustrates unmatched detections. [Map of Life](https://mol.org/resources/indicators/sii) and [GBIF](https://www.gbif.org/sampling-event-data) inform survey coverage.
- [Trase](https://trase.earth/insights/biodiversity) and [World Bank](https://blogs.worldbank.org/en/developmenttalk/mobility-and-resilience-global-assessment-flood-impacts-urban-road-networks) distinguish trade evidence and modelled access. These precedents imply no local dataset availability or project affiliation.

### v0.1 reference supplement

See VISUAL.md and GROK-HANDOFF.md. The generated local grid demonstrates the paired inquiry. It does not substitute for a georeferenced Beki analysis or participant evidence.
