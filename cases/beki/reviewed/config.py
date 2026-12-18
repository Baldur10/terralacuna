"""Shared configuration for the Beki observation-state demo."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")
OUT_DIR = os.path.join(HERE, "output")

# Beki AOI (lon/lat) - the same box used in the 16 Dec 2026 desk check
# (phase6_defence.md section 1), so results can be cross-checked against it.
AOI = (90.5, 26.2, 91.4, 26.95)

STAC_SEARCH = "https://stac.eodc.eu/api/v1/search"

# GFM asset keys -> short names. Coding (per GFM STAC titles + observed pattern;
# the GFM Product User Manual could not be downloaded, so coding is inferred):
#   exclusion: 0 not excluded, 1 excluded, 255 nodata (outside S1 footprint)
#   flood:     0 "unflooded", 1 flooded, 255 nodata
#   obswater:  0 no water, 1 observed water (flood + reference water), 255 nodata
#   reference_water: GFM reference (permanent/seasonal) water mask, static per tile
LAYERS = {
    "exclusion": "exclusion_mask",
    "flood": "ensemble_flood_extent",
    "obswater": "ensemble_water_extent",
    "reference_water": "reference_water_mask",
}

# Sentinel-1 passes over Beki that the 16 Dec desk check sampled. Each pass is
# split by GFM into several ~25 s slices on tile E039N024T3; we mosaic them.
PASSES = [
    {"id": "2022-09-27_desc", "day": "2022-09-27", "start": "2022-09-27T23:50", "end": "2022-09-27T23:59:59", "label": "27 Sep 2022"},
    {"id": "2024-06-29_asc", "day": "2024-06-29", "start": "2024-06-29T11:50", "end": "2024-06-29T12:00", "label": "29 Jun 2024"},
    {"id": "2024-07-04_asc", "day": "2024-07-04", "start": "2024-07-04T12:00", "end": "2024-07-04T12:10", "label": "4 Jul 2024"},
    {"id": "2025-06-29_asc", "day": "2025-06-29", "start": "2025-06-29T12:00", "end": "2025-06-29T12:10", "label": "29 Jun 2025"},
    {"id": "2025-07-06_asc", "day": "2025-07-06", "start": "2025-07-06T11:50", "end": "2025-07-06T12:00", "label": "6 Jul 2025"},
    {"id": "2025-07-08_desc", "day": "2025-07-08", "start": "2025-07-08T23:40", "end": "2025-07-08T23:59:59", "label": "8 Jul 2025"},
]
# Passes drawn as maps in the figure (all passes appear in the bar chart).
MAP_PASSES = ["2022-09-27_desc", "2024-07-04_asc", "2025-06-29_asc"]
