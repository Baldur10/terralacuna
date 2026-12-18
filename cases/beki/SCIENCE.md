# Synthetic profile 1 · 29 June 2024 ascending

From repository root run uv venv --python 3.12 then uv pip sync requirements.lock and .venv/bin/python -m unittest discover -s tests/acceptance -p '*_test.py'. Never run the archive installer. No network needed after setup.

Archival item pattern ENSEMBLE_FLOOD_20240629T{115651,115716,115741}_VV_AS020M_E039N024T3. No pixels included. Preserve source hashes and product version before a real run. The synthetic oracle in examples is independent of the new implementation. It assumes E exclusion, F flood, W observed water, binary values and 255 missing. Masked values are missing. F implies W only under this profile. Water-only does not establish reference water. Unknown acquisition cannot establish outside. Supply an independent footprint and separately reviewed reference vintage. Conflicting overlaps are quarantined. Cross-tabs count representative tuples, never merged values. Native 20 m counts govern. A modal 100 m block may hide minorities.

[Copernicus GFM](https://global-flood.emergency.copernicus.eu/technical-information/glofas-gfm/) documents flood relative to reference, radar water, exclusions, uncertainty and viewer layers. This project adds a traceable reading of zeros with denominators and explicit unresolved evidence. Default visibility and exact archive codebook remain unverified. Check [access terms](https://european-flood.emergency.copernicus.eu/sites/default/files/documents/EFAS_Condition_of_Access_final_Nov2023.pdf), source-specific rights and modified CEMS attribution with year before distribution. No live warning or accuracy claim. Block real processing until version, masks, independent coverage, geometry and hashes are reviewed. Six-pass recount and July residual remain open.

## Reviewed tables wired 2026-12-18

`reviewed/` holds the 17 Dec 2026 implementation and derived tables. It is not a clearance, and the observatory must not run `run.sh` or `fetch_gfm.py`.

Descriptive checks that close: 18 STAC items, four layer entries each, shared 4312×4702 window, EPSG:27703, nodata 255. The 29 June 2024 item names match the pattern above. Excluded among flood zeros that day is 9,867,037 / 17,662,801. State labels sum to 20,275,024 on every pass. Three reference-mask files are present in the manifest, with filename vintages, and the state counts did not use them. One 29 June slice has no valid exclusion cells in the window; that is an empty overlap.

Still blocked: the product manual was not obtained, so codes 0, 1 and 255 stay inferred. Raw rasters are not in the tree, so digests, unexpected codes and a half-cell shift were not recomputed. Affine origin is unrecorded. Water-layer overlap conflicts were not recorded; do not read that as zero. The demo classifier can label a missing flood or water code as observed dry, which the conservative table does not. Provider viewer defaults are unknown. Independent coverage is absent. For 8 July 2025 the mixed-denominator remainder is 291,551 and is unexplained. It is not the excluded-among-unflooded count 753,495 / 2,151,758. Nominal 20 m areas are not a surveyed area.

The synthetic oracle in `examples/` stays independent of these tables. Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025. No flood advice follows.
