#!/usr/bin/env python3
"""Classify Beki GFM pixels into observation states and measure the false-"dry" gap.

Input : cached GFM rasters in data/ (run fetch_gfm.py first) + data/manifest.json
Output: output/observation_states.csv   one row per Sentinel-1 pass
        output/slice_stats.csv          raw per-slice counts (for cross-checking)
        output/summary.json             same numbers, machine-readable
        output/state_<pass>.tif         per-pixel state raster (codes below)
        output/beki_observation_states.png

State codes (output rasters):
  1 observed_water        GFM did not exclude the pixel and saw water: flood = 1, or observed-water = 1
                          (the latter includes GFM reference/permanent water, e.g. the Brahmaputra,
                          which the flood-extent layer itself stores as 0; split out in the CSV)
  2 observed_dry          GFM did not exclude the pixel and saw no water
  3 unreadable_or_masked  GFM exclusion mask = 1 (radar could not be read reliably)
  0 not_acquired          outside the Sentinel-1 footprint (exclusion = 255)

"False dry" = pixels with exclusion = 1 that the published flood-extent layer
stores as 0 ("unflooded"). A reader who uses the flood-extent layer alone sees
these as dry ground, although the satellite could not tell.
"""
import csv, json, os
import numpy as np
import rasterio

from config import DATA_DIR, OUT_DIR, PASSES, MAP_PASSES

NODATA = 255
STATE = {"not_acquired": 0, "observed_water": 1, "observed_dry": 2, "unreadable_or_masked": 3}


def read(rel):
    with rasterio.open(os.path.join(DATA_DIR, rel)) as ds:
        return ds.read(1), ds.profile


def mosaic(slices, key):
    """First valid (non-255) value wins, slices in time order. Returns array + overlap conflicts."""
    out, prof, conflicts = None, None, 0
    for s in slices:
        a, p = read(s["layers"][key]["file"])
        if out is None:
            out, prof = a.copy(), p
            continue
        assert a.shape == out.shape, "slice windows differ"
        both = (out != NODATA) & (a != NODATA)
        conflicts += int(np.count_nonzero(both & (out != a)))
        fill = (out == NODATA) & (a != NODATA)
        out[fill] = a[fill]
    return out, prof, conflicts


def classify(excl, flood, obsw):
    state = np.full(excl.shape, STATE["not_acquired"], np.uint8)
    readable = excl == 0
    water = readable & ((flood == 1) | (obsw == 1))
    state[water] = STATE["observed_water"]
    state[readable & ~water] = STATE["observed_dry"]
    state[excl == 1] = STATE["unreadable_or_masked"]
    return state


def pass_stats(pid, rec):
    sl = rec["slices"]
    excl, prof, c_ex = mosaic(sl, "exclusion")
    flood, _, c_fl = mosaic(sl, "flood")
    obsw, _, _ = mosaic(sl, "obswater")
    state = classify(excl, flood, obsw)
    n = lambda m: int(np.count_nonzero(m))
    total = excl.size
    in_fp = n(excl != NODATA)
    st = {k: n(state == v) for k, v in STATE.items()}
    std_dry = n(flood == 0)
    flood_water = n((excl == 0) & (flood == 1))
    ref_water = n((excl == 0) & (obsw == 1) & (flood != 1))
    false_dry = n((excl == 1) & (flood == 0))
    row = {
        "pass_id": pid, "label": rec["label"],
        "slices": len(sl), "first_slice_utc": sl[0]["datetime"], "last_slice_utc": sl[-1]["datetime"],
        "aoi_pixels": total, "in_footprint_pixels": in_fp, **st,
        "observed_water_flood": flood_water, "observed_water_reference": ref_water,
        "share_unreadable_of_footprint": round(st["unreadable_or_masked"] / in_fp, 4) if in_fp else None,
        "standard_map_flooded": n(flood == 1), "standard_map_unflooded": std_dry,
        "false_dry_pixels": false_dry,
        "false_dry_share_of_unflooded": round(false_dry / std_dry, 4) if std_dry else None,
        "excluded_stored_as_nodata": n((excl == 1) & (flood == NODATA)),
        "excluded_and_flooded": n((excl == 1) & (flood == 1)),
        "false_dry_km2": round(false_dry * 20 * 20 / 1e6, 1),
        "overlap_conflicts_exclusion": c_ex, "overlap_conflicts_flood": c_fl,
    }
    assert sum(st.values()) == total and flood_water + ref_water == st["observed_water"]
    prof.update(dtype="uint8", nodata=None, compress="deflate")
    with rasterio.open(os.path.join(OUT_DIR, f"state_{pid}.tif"), "w", **prof) as dst:
        dst.write(state, 1)
        dst.update_tags(codes=json.dumps(STATE))
    return row, state, flood, obsw


def slice_stats(pid, rec):
    rows = []
    for s in rec["slices"]:
        ex, _ = read(s["layers"]["exclusion"]["file"])
        fl, _ = read(s["layers"]["flood"]["file"])
        rows.append({"pass_id": pid, "item_id": s["item_id"], "datetime": s["datetime"],
                     "valid_pixels": int(np.count_nonzero(ex != NODATA)),
                     "excluded": int(np.count_nonzero(ex == 1)),
                     "excluded_as_unflooded": int(np.count_nonzero((ex == 1) & (fl == 0))),
                     "excluded_as_nodata": int(np.count_nonzero((ex == 1) & (fl == NODATA))),
                     "flooded": int(np.count_nonzero(fl == 1))})
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    man = json.load(open(os.path.join(DATA_DIR, "manifest.json")))
    rows, srows, maps = [], [], {}
    for p in PASSES:
        rec = man["passes"][p["id"]]
        row, state, flood, obsw = pass_stats(p["id"], rec)
        rows.append(row); srows += slice_stats(p["id"], rec)
        if p["id"] in MAP_PASSES:
            maps[p["id"]] = (state, flood, obsw)
        print(f"{row['label']:>12}: unreadable {row['share_unreadable_of_footprint']:.1%} of footprint; "
              f"false-dry {row['false_dry_share_of_unflooded']:.1%} of 'unflooded' ({row['false_dry_km2']} km2)")
    write_csv(os.path.join(OUT_DIR, "observation_states.csv"), rows)
    write_csv(os.path.join(OUT_DIR, "slice_stats.csv"), srows)
    json.dump({"source": "Copernicus CEMS Global Flood Monitoring (GFM), EODC STAC", "aoi_lonlat": man["aoi_lonlat"],
               "pixel_size_m": 20, "state_codes": STATE, "passes": rows, "slices": srows},
              open(os.path.join(OUT_DIR, "summary.json"), "w"), indent=1)
    import figure
    figure.make(rows, maps, os.path.join(OUT_DIR, "beki_observation_states.png"))


if __name__ == "__main__":
    main()
