#!/usr/bin/env python3
"""End-to-end verification of the Beki demo outputs. Exit code 0 = all checks pass.

1. Every cached raster matches the sha256 recorded in data/manifest.json.
2. Independent recount (different mosaicking code path) reproduces every number
   in output/observation_states.csv exactly.
3. output/state_<pass>.tif rasters reproduce the CSV state counts.
4. summary.json == CSV; state counts sum to AOI pixels.
5. Per-slice counts are compared with the 16 Dec 2026 desk check table
   (../phase6_defence.md section 1), matched by acquisition date + valid-pixel count.
6. The PNG exists, opens, and is a sensible size.
Writes output/verification.md.
"""
import csv, hashlib, json, os, sys
import numpy as np
import rasterio
from config import DATA_DIR, OUT_DIR, PASSES

# Rows of phase6_defence.md section 1: (date, valid, excluded, excluded_as_unflooded, excluded_as_nodata)
DESK_CHECK = [
    ("2022-09-27", 12556340, 4181025, 4181002, 23), ("2022-09-27", 7699144, 6338826, 6338826, 0),
    ("2024-06-29", 10555943, 3003447, 3003447, 0), ("2024-06-29", 7746193, 6860528, 6860412, 116),
    ("2024-07-04", 13033262, 7069043, 7065835, 3208), ("2025-06-29", 13018572, 6942603, 6942603, 0),
    ("2025-07-06", 10564611, 2913515, 2912481, 1034), ("2025-07-06", 7752992, 6660539, 6660000, 539),
    ("2025-07-08", 2799843, 1091094, 753332, 337762),
]
fails, lines = [], []


def check(ok, msg):
    lines.append(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def arr(rel):
    with rasterio.open(os.path.join(DATA_DIR, rel)) as ds:
        return ds.read(1)


man = json.load(open(os.path.join(DATA_DIR, "manifest.json")))
rows = {r["pass_id"]: r for r in csv.DictReader(open(os.path.join(OUT_DIR, "observation_states.csv")))}
summary = json.load(open(os.path.join(OUT_DIR, "summary.json")))

# 1 checksums
bad = [l["file"] for p in man["passes"].values() for s in p["slices"] for l in s["layers"].values()
       if sha(os.path.join(DATA_DIR, l["file"])) != l["sha256"]]
check(not bad, f"sha256 of cached rasters match manifest ({len(bad)} mismatches)")

# 2 independent recount: priority = earliest slice with a valid exclusion value
for p in PASSES:
    pid, r = p["id"], rows[p["id"]]
    sl = man["passes"][pid]["slices"]
    ex = np.stack([arr(s["layers"]["exclusion"]["file"]) for s in sl])
    fl = np.stack([arr(s["layers"]["flood"]["file"]) for s in sl])
    ow = np.stack([arr(s["layers"]["obswater"]["file"]) for s in sl])

    def pick(stack):
        valid = stack != 255
        idx = np.where(valid.any(0), valid.argmax(0), 0)
        v = np.take_along_axis(stack, idx[None], 0)[0]
        return np.where(valid.any(0), v, 255)

    E, F, W = pick(ex), pick(fl), pick(ow)
    got = {
        "in_footprint_pixels": int((E != 255).sum()),
        "observed_water": int(((E == 0) & ((F == 1) | (W == 1))).sum()),
        "observed_dry": int(((E == 0) & (F != 1) & (W != 1)).sum()),
        "unreadable_or_masked": int((E == 1).sum()),
        "not_acquired": int((E == 255).sum()),
        "standard_map_unflooded": int((F == 0).sum()),
        "standard_map_flooded": int((F == 1).sum()),
        "false_dry_pixels": int(((E == 1) & (F == 0)).sum()),
    }
    diff = {k: (v, int(r[k])) for k, v in got.items() if v != int(r[k])}
    check(not diff, f"{pid}: independent recount matches CSV {diff if diff else ''}")
    check(sum(int(r[k]) for k in ("observed_water", "observed_dry", "unreadable_or_masked", "not_acquired"))
          == int(r["aoi_pixels"]), f"{pid}: state counts sum to AOI pixels ({r['aoi_pixels']})")
    share = got["false_dry_pixels"] / got["standard_map_unflooded"]
    check(abs(share - float(r["false_dry_share_of_unflooded"])) < 5e-5, f"{pid}: false-dry share {share:.4f}")
    # 3 state raster
    with rasterio.open(os.path.join(OUT_DIR, f"state_{pid}.tif")) as ds:
        s = ds.read(1)
    cnt = {k: int((s == v).sum()) for k, v in summary["state_codes"].items()}
    check(all(cnt[k] == int(r[k]) for k in cnt), f"{pid}: state_{pid}.tif counts match CSV")

# 4 summary == csv
check(all(str(sp[k]) == rows[sp["pass_id"]][k] for sp in summary["passes"] for k in sp), "summary.json matches CSV")

# 5 desk-check cross-check
slices = summary["slices"]
TOL = 0.001  # 0.1 %: the desk check read a fractional (sub-pixel) window; this demo reads a pixel-aligned one
for d, valid, exc, exc_unf, exc_nd in DESK_CHECK:
    same_day = [s for s in slices if s["datetime"].startswith(d)]
    s = min(same_day, key=lambda s: abs(s["valid_pixels"] - valid))
    rel = lambda a, b: abs(a - b) / b
    share_desk, share_here = exc / valid, s["excluded"] / s["valid_pixels"]
    ok = rel(s["valid_pixels"], valid) < TOL and rel(s["excluded"], exc) < TOL and abs(share_here - share_desk) < TOL
    check(ok, f"desk-check row {d} -> slice {s['datetime']}: valid {s['valid_pixels']:,} vs {valid:,}, "
              f"excluded {s['excluded']:,} vs {exc:,}, excluded share {share_here:.2%} vs {share_desk:.2%} (tolerance 0.1%)")

# 6 png
png = os.path.join(OUT_DIR, "beki_observation_states.png")
try:
    import matplotlib.image as mpimg
    im = mpimg.imread(png)
    check(im.shape[0] > 1000 and im.shape[1] > 1000, f"PNG opens, {im.shape[1]}x{im.shape[0]} px")
except Exception as e:
    check(False, f"PNG unreadable: {e}")

with open(os.path.join(OUT_DIR, "verification.md"), "w") as f:
    f.write(f"# Verification ({len(lines) - len(fails)}/{len(lines)} checks passed)\n\n" + "\n".join(f"- {l}" for l in lines) + "\n")
print("\n".join(lines))
print(f"\n{len(lines) - len(fails)}/{len(lines)} passed")
sys.exit(1 if fails else 0)
