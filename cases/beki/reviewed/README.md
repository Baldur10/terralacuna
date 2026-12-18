# Beki observation-state demo (local prototype)

**Archived evidence.** This copy lives at `cases/beki/reviewed`. It is the 17 Dec 2026 desk run, kept for inspection. It is not a scientific clearance. The observatory does not execute these scripts and does not download rasters.

Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025.

**Status:** local desk prototype, 17 Dec 2026. Not published and not shared with anyone. Nothing in it has been checked against conditions on the ground.

![Observation states over the Beki box](output/beki_observation_states.png)

## The problem
Copernicus GFM publishes a flood-extent raster for every Sentinel-1 pass. In that raster, a pixel that the radar **could not read reliably** (flagged in GFM's own *exclusion mask*) is stored as **0 = "unflooded"**. GFM documents this rule: "all other pixels of the Sentinel-1 footprint are classified as unflooded". So anyone who uses the flood-extent layer by itself, as a download, an export or a derived map, sees "the satellite could not tell" as "dry".

The LAS Art Foundation brief for the Mozilla Embedded Fellowship asks how to make absence and uncertainty in environmental sensing visible. This demo is one concrete case. It gives every pixel one of three observation states, plus a fourth for areas the satellite never imaged:

| State | Rule (GFM layers) |
|---|---|
| `observed_water` | exclusion = 0 and (flood = 1 or observed-water = 1). This includes GFM reference/permanent water such as the Brahmaputra, which the flood-extent layer itself stores as 0. The CSV splits it into `observed_water_flood` and `observed_water_reference`. |
| `observed_dry` | exclusion = 0 and no water seen |
| `unreadable_or_masked` | exclusion = 1 |
| `not_acquired` | exclusion = 255 (outside the Sentinel-1 footprint) |

The **false-"dry" gap** counts pixels where exclusion = 1 **and** flood extent = 0. The demo reports it as a share of everything the published layer calls "unflooded".

## Results (6 monsoon passes, Beki box 90.5–91.4°E, 26.2–26.95°N, 20 m pixels)
| Pass (UTC date) | Box pixels | In S1 footprint | Observed water (of which flood) | Observed dry | Unreadable (share of footprint) | Published "unflooded" | False-dry pixels (share of "unflooded") | False-dry km² |
|---|---|---|---|---|---|---|---|---|
| 27 Sep 2022 | 20,275,024 | 20,255,484 (100%) | 1,284,859 (82,224) | 8,447,902 | 10,522,723 (51.9%) | 20,173,189 | 10,522,700 (52.2%) | 4,209.1 |
| 29 Jun 2024 | 20,275,024 | 18,302,657 (90%) | 1,527,943 (639,232) | 6,907,561 | 9,867,153 (53.9%) | 17,662,801 | 9,867,037 (55.9%) | 3,946.8 |
| 4 Jul 2024 | 20,275,024 | 13,032,774 (64%) | 1,520,598 (308,363) | 4,441,453 | 7,070,723 (54.2%) | 12,717,993 | 7,067,513 (55.6%) | 2,827.0 |
| 29 Jun 2025 | 20,275,024 | 13,018,084 (64%) | 1,028,050 (121,554) | 5,046,043 | 6,943,991 (53.3%) | 12,896,530 | 6,943,991 (53.8%) | 2,777.6 |
| 6 Jul 2025 | 20,275,024 | 18,318,124 (90%) | 1,267,126 (49,431) | 7,473,715 | 9,577,283 (52.3%) | 18,264,788 | 9,575,710 (52.4%) | 3,830.3 |
| 8 Jul 2025 | 20,275,024 | 2,799,189 (14%) | 162,165 (18,188) | 1,545,837 | 1,091,187 (39.0%) | 2,151,758 | 753,495 (35.0%) | 301.4 |

Key readings:
- On 5 of 6 passes, **52–56% of the pixels the published layer calls "unflooded" were flagged unreadable by GFM itself**. On the sixth (8 Jul 2025, only 14% of the box imaged) the figure is 35%.
- **No pixel is both excluded and flooded** on any pass. Every excluded pixel is stored as "unflooded" or as nodata. Nodata is rare except on 8 Jul 2025, where 337,692 excluded pixels are nodata.
- The per-slice counts reproduce the 16 Dec 2026 desk check (`../phase6_defence.md` §1) to within 0.1%, and the excluded share matches to the second decimal. The small differences come from windowing: that check read a fractional, sub-pixel window, and this demo reads a pixel-aligned one. A one-off read using the desk check's own method reproduced its 4 Jul 2024 row exactly (13,033,262 valid, 7,069,043 excluded).

Full numbers: `output/observation_states.csv` (per pass), `output/slice_stats.csv` (per GFM slice), `output/summary.json`. Per-pixel state rasters: `output/state_<pass>.tif` (codes 0–3 as in the table above).

## Data sources
- **Copernicus Emergency Management Service, Global Flood Monitoring (GFM)**, ensemble products on Equi7Grid tile AS020M E039N024T3 (20 m). Layers: `exclusion_mask`, `ensemble_flood_extent`, `ensemble_water_extent` and `reference_water_mask` (the last is fetched for reference but not used in the classification). They are read from the public EODC STAC at https://stac.eodc.eu/api/v1/collections/GFM, with no sign-in. Every asset URL, STAC item id and sha256 is recorded in `data/manifest.json`.
- **Licence:** Copernicus CEMS terms, https://global-flood.emergency.copernicus.eu/terms-of-service/ (not re-read for this demo; read them before publishing). Citations listed in the collection: doi:10.1109/IGARSS47720.2021.9554214, doi:10.3390/rs14153673.
- Each pass consists of three ~25-second GFM slices, which are mosaicked (the first valid value wins). On every pass the slices have 0 conflicting overlap pixels.

## Caveats (read before using any number)
1. **The box is not the Beki basin.** It is a lon/lat rectangle that includes Brahmaputra floodplain, Manas/Beki channels and, along the northern edge, hilly Bhutan foothill terrain. Much of the exclusion is probably terrain-related (radar shadow/layover, steep slopes) in areas where floods are unlikely. A large false-dry share therefore does **not** mean hidden floods. It means the published layer gives no way to tell. Clipping to a real basin or floodplain polygon is the next step and has not been done.
2. **Class coding is inferred.** The GFM Product User Manual could not be downloaded (HTTP 403 on 16 Dec 2026). The coding used here (exclusion 1 = excluded, flood 0 = unflooded, 255 = nodata) comes from the STAC asset titles and from the data pattern: exclusion = 1 never coincides with flood = 1.
3. **Exclusion reasons are not separated.** GFM's exclusion mask combines several causes (e.g. radar shadow, layover, permanent low backscatter, urban areas). This demo treats them as one "unreadable" class.
4. **No ground truth.** Nothing here says where it actually flooded. These are observation-state counts, not flood accuracy. There is no community input or reader test and no benefit claim.
5. **Sample, not survey.** The six passes are the ones from the 16 Dec desk check, not a systematic monsoon archive. Coverage of the box differs per pass (14–100%).
6. **Viewer behaviour unknown.** The demo shows how the *downloadable raster* encodes exclusion. Whether the GFM/GloFAS web viewer overlays the exclusion mask by default was not checked.
7. **Display only:** the map panels are aggregated to 100 m by majority class. All counts use full 20 m resolution.

## Rerun locally
```bash
cd cases/beki/reviewed
./run.sh            # makes .venv, fetches/caches rasters (skips cached), analyses, verifies
# or step by step:
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python fetch_gfm.py   # needs internet; ~10 min first time, ~9 MB cached in data/
.venv/bin/python analyze.py     # writes output/
.venv/bin/python verify.py      # 36 checks; exit code 0 = all pass
```
Exact package versions are listed in `requirements.lock.txt`. To change the passes or the box, edit `config.py`.

## Files
- `config.py`: box, passes, layer names
- `fetch_gfm.py`: STAC search, then clipped GeoTIFFs in `data/` plus `manifest.json`
- `analyze.py`: mosaic, classify, count, write the CSV, JSON and state rasters
- `figure.py`: the PNG
- `verify.py`: checksums, an independent recount, a cross-check against the desk check, and output checks (writes `output/verification.md`)

## What remains unverified
- How GFM codes exclusion (manual not obtained) and whether the viewer shows exclusion.
- Whether excluded pixels inside the floodplain actually flooded on these dates (no independent reference).
- A basin-polygon clip, a per-reason exclusion breakdown, and greyscale/colour-blind checks of the PNG beyond the hatch pattern.
- Copernicus licence terms for redistribution of derived rasters.
