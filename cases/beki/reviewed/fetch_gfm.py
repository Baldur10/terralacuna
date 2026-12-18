#!/usr/bin/env python3
"""Fetch real Copernicus CEMS GFM rasters for the Beki AOI and cache them locally.

Reads windows of public Cloud-Optimised GeoTIFFs listed in the EODC GFM STAC
catalogue (https://stac.eodc.eu/api/v1/collections/GFM). No sign-in needed.
Writes clipped GeoTIFFs + data/manifest.json (source hrefs, item ids, sha256).

Usage: .venv/bin/python fetch_gfm.py   (idempotent: skips files already cached)
"""
import hashlib, json, os, sys, urllib.request, datetime as dt
import rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds

from config import AOI, PASSES, LAYERS, STAC_SEARCH, DATA_DIR


def stac_items(day):
    body = json.dumps({"collections": ["GFM"], "bbox": list(AOI),
                       "datetime": f"{day}T00:00:00Z/{day}T23:59:59Z", "limit": 100}).encode()
    req = urllib.request.Request(STAC_SEARCH, data=body, headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=120))["features"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_to(href, out):
    with rasterio.open(href) as ds:
        b = transform_bounds("EPSG:4326", ds.crs, *AOI)
        w = from_bounds(*b, transform=ds.transform).round_offsets().round_lengths()
        arr = ds.read(1, window=w, boundless=True, fill_value=ds.nodata if ds.nodata is not None else 255)
        prof = ds.profile.copy()
        prof.update(width=arr.shape[1], height=arr.shape[0], transform=ds.window_transform(w),
                    compress="deflate", tiled=True, blockxsize=512, blockysize=512, driver="GTiff")
        prof.pop("photometric", None)
        with rasterio.open(out, "w", **prof) as dst:
            dst.write(arr, 1)
        return {"crs": str(ds.crs), "nodata": ds.nodata, "dtype": ds.dtypes[0], "shape": list(arr.shape)}


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    mpath = os.path.join(DATA_DIR, "manifest.json")
    manifest = json.load(open(mpath)) if os.path.exists(mpath) else {"passes": {}}
    manifest.update({"aoi_lonlat": list(AOI), "stac_search": STAC_SEARCH,
                     "licence": "Copernicus CEMS terms: https://global-flood.emergency.copernicus.eu/terms-of-service/"})
    for p in PASSES:
        items = [f for f in stac_items(p["day"]) if p["start"] <= f["properties"]["datetime"] <= p["end"]]
        items.sort(key=lambda f: f["properties"]["datetime"])
        if not items:
            print(f"[SOURCE_FAILED: GFM STAC {p['id']}] no items", file=sys.stderr); sys.exit(2)
        rec = {"label": p["label"], "slices": []}
        for f in items:
            srec = {"item_id": f["id"], "datetime": f["properties"]["datetime"], "layers": {}}
            for key, asset in LAYERS.items():
                href = f["assets"][asset]["href"]
                out = os.path.join(DATA_DIR, f"{f['id']}__{key}.tif")
                if key == "reference_water":  # static per tile; share one file
                    out = os.path.join(DATA_DIR, os.path.basename(href).replace(".tif", "__aoi.tif"))
                if not os.path.exists(out):
                    print("fetch", key, f["id"], flush=True)
                    meta = clip_to(href, out)
                else:
                    with rasterio.open(out) as ds:
                        meta = {"crs": str(ds.crs), "nodata": ds.nodata, "dtype": ds.dtypes[0], "shape": [ds.height, ds.width]}
                srec["layers"][key] = {"href": href, "file": os.path.relpath(out, DATA_DIR), "sha256": sha256(out), **meta}
            rec["slices"].append(srec)
        manifest["passes"][p["id"]] = rec
    manifest["fetched_at_utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    json.dump(manifest, open(mpath, "w"), indent=1)
    print("manifest ->", mpath)


if __name__ == "__main__":
    main()
