"""B1 · read the reviewed Beki tables and stop on an internal mismatch.

The reviewed tree is evidence. This module does not download, does not open
rasters, and does not grant scientific clearance.
"""
import csv
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "reviewed"
WINDOW_ROWS = 4312
WINDOW_COLS = 4702
NODATA = 255
FOCUS = "2024-06-29_asc"
VINTAGE = re.compile(r"_(\d{8})T\d{6}_(\d{8})T\d{6}_.*?_(V\d+)")
SLICE_TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
LAYERS = ("exclusion", "flood", "obswater", "reference_water")
NOTICE = (
    "Contains modified Copernicus Emergency Management Service information "
    "2022, 2024 and 2025"
)

BLOCKERS = (
    {
        "id": "codes",
        "status": "blocked",
        "detail": (
            "Product manual was not obtained. Codes 0, 1 and 255 are inferred, "
            "not confirmed."
        ),
    },
    {
        "id": "rasters",
        "status": "blocked",
        "detail": "Raw rasters are absent. Recorded raster digests were not recomputed.",
    },
    {
        "id": "independent_coverage",
        "status": "blocked",
        "detail": "No independent coverage is in the reviewed tables.",
    },
    {
        "id": "viewer_defaults",
        "status": "blocked",
        "detail": "Provider viewer defaults were not checked.",
    },
    {
        "id": "july_residual",
        "status": "blocked",
        "detail": (
            "July remainder is an arithmetic difference across mixed denominators "
            "and is not a class count."
        ),
    },
    {
        "id": "design_table",
        "status": "blocked",
        "detail": "Archival state labels do not implement the conservative truth table.",
    },
    {
        "id": "affine",
        "status": "blocked",
        "detail": (
            "Layer records share shape, CRS, dtype and nodata. Affine origin is unrecorded."
        ),
    },
    {
        "id": "water_overlap",
        "status": "blocked",
        "detail": (
            "Exclusion and flood overlap conflicts are archived counts. "
            "Water-layer overlap conflicts were not recorded."
        ),
    },
)


class CaseError(RuntimeError):
    """The reviewed tables disagree with themselves. Do not publish them."""


def _sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def _num(text):
    dumped = json.dumps(text)
    if dumped.startswith('"'):
        raise CaseError("non-numeric value")
    return dumped


def _date(token):
    return f"{token[0:4]}-{token[4:6]}-{token[6:8]}"


def _vintage(name):
    match = VINTAGE.search(name)
    if not match:
        raise CaseError(f"unreadable reference vintage: {name}")
    return {
        "start": _date(match.group(1)),
        "end": _date(match.group(2)),
        "version": match.group(3),
    }


def layer_nodata(layer):
    """Missing nodata is a ValueError. A present but unexpected code stays a case error."""
    if "nodata" not in layer:
        raise ValueError("missing nodata")
    value = layer["nodata"]
    if value == NODATA or value == float(NODATA):
        return NODATA
    raise CaseError(f"unexpected nodata {value}")


def slice_time(value):
    if not isinstance(value, str) or SLICE_TIME.fullmatch(value) is None:
        raise ValueError(f"malformed slice datetime: {value}")
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise ValueError(f"malformed slice datetime: {value}") from exc
    return value


def pixel_size(summary):
    size = summary.get("pixel_size_m")
    if isinstance(size, bool) or not isinstance(size, (int, float)) or size != 20:
        raise ValueError(f"invalid pixel_size_m: {size}")
    return 20


def slice_occupancy(valid, excluded):
    if valid == 0 and excluded > 0:
        raise ValueError("empty slice reports excluded cells")
    return valid, excluded


def _ints(row, skip):
    out = {}
    for key, value in row.items():
        if key in skip:
            out[key] = value
        else:
            out[key] = int(value)
    return out


def _require(condition, message):
    if not condition:
        raise CaseError(message)


def verify():
    """Return a clearance report. Raise CaseError when the tables do not add up."""
    raster_hits = list(ROOT.rglob("*.tif")) + list(ROOT.rglob("*.tiff"))
    _require(not raster_hits, "raw rasters must not be stored in the case tree")

    manifest = json.loads((ROOT / "data" / "manifest.json").read_text())
    summary = json.loads((ROOT / "output" / "summary.json").read_text())
    states = _rows(ROOT / "output" / "observation_states.csv")
    slices = _rows(ROOT / "output" / "slice_stats.csv")
    text_skip = {
        "pass_id", "label", "first_slice_utc", "last_slice_utc",
        "share_unreadable_of_footprint", "false_dry_share_of_unflooded",
        "false_dry_km2",
    }
    states = [_ints(row, text_skip) for row in states]
    slices = [_ints(row, {"pass_id", "item_id", "datetime"}) for row in slices]
    pixel_size(summary)

    _require(list(manifest["passes"]) == [row["pass_id"] for row in states], "pass order mismatch")
    _require(len(states) == 6 and len(slices) == 18, "expected 6 passes and 18 slices")
    for left, right in zip(summary["passes"], states):
        _require(all(str(left[key]) == str(right[key]) for key in left), "summary disagrees with csv")
    for left, right in zip(summary["slices"], slices):
        _require(all(str(left[key]) == str(right[key]) for key in left), "slice summary disagrees with csv")

    window = WINDOW_ROWS * WINDOW_COLS
    _require(window == 20275024, "window denominator changed")
    rectangle = manifest["aoi_lonlat"]
    _require(len(rectangle) == 4, "study rectangle is missing")

    passes = []
    layer_entries = []
    reference_files = {}
    for state in states:
        rec = manifest["passes"][state["pass_id"]]
        man_slices = rec["slices"]
        got = [row for row in slices if row["pass_id"] == state["pass_id"]]
        _require(len(man_slices) == 3 and len(got) == 3, f"{state['pass_id']} does not have 3 slices")
        _require(
            [row["item_id"] for row in got] == [item["item_id"] for item in man_slices],
            f"{state['pass_id']} slice order mismatch",
        )
        vintages = set()
        public_slices = []
        for item, counts in zip(man_slices, got):
            _require(set(item["layers"]) == set(LAYERS), f"missing layer on {item['item_id']}")
            for name in LAYERS:
                layer = item["layers"][name]
                digest = layer.get("sha256") or ""
                _require(len(digest) == 64 and layer.get("file"), f"missing digest on {item['item_id']} {name}")
                _require(layer_nodata(layer) == NODATA, "nodata mismatch")
                _require(tuple(layer["shape"]) == (WINDOW_ROWS, WINDOW_COLS), "shape mismatch")
                _require(layer["crs"] == "EPSG:27703" and layer["dtype"] == "uint8", "grid mismatch")
                _require("transform" not in layer, "unexpected transform in reviewed manifest")
                layer_entries.append({"item": item["item_id"], "layer": name, "sha256": digest})
                if name == "reference_water":
                    vintages.add((layer["file"], digest))
            _require(counts["valid_pixels"] >= 0, "negative valid count")
            slice_time(item["datetime"])
            slice_time(counts["datetime"])
            slice_occupancy(counts["valid_pixels"], counts["excluded"])
            public_slices.append({
                "item": item["item_id"],
                "time": item["datetime"],
                "valid": counts["valid_pixels"],
                "excluded": counts["excluded"],
                "excludedUnflooded": counts["excluded_as_unflooded"],
                "excludedNodata": counts["excluded_as_nodata"],
                "flooded": counts["flooded"],
                "emptyOverlap": counts["valid_pixels"] == 0,
                "assetRecorded": True,
            })
        _require(len(vintages) == 1, f"{state['pass_id']} has mixed reference files")
        filename, digest = next(iter(vintages))
        reference_files.setdefault(filename, digest)
        vintage = _vintage(filename)
        slice_time(state["first_slice_utc"])
        slice_time(state["last_slice_utc"])
        _check_pass(state, window)
        orbit = "ascending" if state["pass_id"].endswith("_asc") else "descending"
        _require(state["pass_id"].endswith(("_asc", "_desc")), "unknown orbit")
        passes.append({
            "id": state["pass_id"],
            "date": state["pass_id"][:10],
            "label": state["label"],
            "orbit": orbit,
            "start": state["first_slice_utc"],
            "end": state["last_slice_utc"],
            "window": state["aoi_pixels"],
            "inFootprint": state["in_footprint_pixels"],
            "notAcquired": state["not_acquired"],
            "observedWater": state["observed_water"],
            "waterWithFloodCode": state["observed_water_flood"],
            "waterLayerOnly": state["observed_water_reference"],
            "observedDry": state["observed_dry"],
            "unreadable": state["unreadable_or_masked"],
            "publishedFlooded": state["standard_map_flooded"],
            "publishedUnflooded": state["standard_map_unflooded"],
            "excludedAmongUnflooded": state["false_dry_pixels"],
            "excludedShareRounded": state["false_dry_share_of_unflooded"],
            "unreadableShareRounded": state["share_unreadable_of_footprint"],
            "excludedNodata": state["excluded_stored_as_nodata"],
            "excludedAndFlooded": state["excluded_and_flooded"],
            "overlapExclusion": state["overlap_conflicts_exclusion"],
            "overlapFlood": state["overlap_conflicts_flood"],
            "overlapWater": None,
            "nominalKm2": state["false_dry_km2"],
            "referenceVintage": f"{vintage['start']}/{vintage['end']}",
            "referenceVersion": vintage["version"],
            "referenceUsedInStates": False,
            "ensembleProductVersion": "unconfirmed",
            "slices": public_slices,
        })

    july = next(row for row in passes if row["id"] == "2025-07-08_desc")
    remainder = (
        july["inFootprint"]
        - july["publishedUnflooded"]
        - july["publishedFlooded"]
        - july["excludedNodata"]
    )
    return {
        "consistent": True,
        "scientific_clearance": False,
        "focus_pass": FOCUS,
        "items": 18,
        "layer_entries": len(layer_entries),
        "unique_reference_files": len(reference_files),
        "rasters_present": False,
        "figure_published": False,
        "viewer_defaults": "unknown",
        "codebook": "inferred-unconfirmed",
        "window": {
            "rows": WINDOW_ROWS,
            "cols": WINDOW_COLS,
            "cells": window,
            "crs": "EPSG:27703",
            "nodata": NODATA,
            "dtype": "uint8",
            "metres": 20,
        },
        "rectangle": {
            "west": _num(rectangle[0]),
            "south": _num(rectangle[1]),
            "east": _num(rectangle[2]),
            "north": _num(rectangle[3]),
            "crs": "EPSG:4326",
        },
        "retrieved_at": manifest["fetched_at_utc"].replace("+00:00", "Z"),
        "source_url": manifest["stac_search"],
        "digests": {
            "manifest": _sha256(ROOT / "data" / "manifest.json"),
            "observation_states": _sha256(ROOT / "output" / "observation_states.csv"),
            "slice_stats": _sha256(ROOT / "output" / "slice_stats.csv"),
            "summary": _sha256(ROOT / "output" / "summary.json"),
        },
        "rights": {
            "notice": NOTICE,
            "redistribution": "rasters are not included and terms were not re-cleared here",
        },
        "july_residual": {
            "pass": july["id"],
            "expression": "inFootprint - publishedUnflooded - publishedFlooded - excludedNodata",
            "inFootprint": july["inFootprint"],
            "publishedUnflooded": july["publishedUnflooded"],
            "publishedFlooded": july["publishedFlooded"],
            "excludedNodata": july["excludedNodata"],
            "remainder": remainder,
            "explained": False,
            "excludedAmongUnflooded": july["excludedAmongUnflooded"],
            "note": (
                "These terms do not share one denominator. The remainder is not a "
                "class count and is not the excluded-among-unflooded count."
            ),
        },
        "blockers": [dict(row) for row in BLOCKERS],
        "passes": passes,
        "layer_digests": layer_entries,
    }


def _check_pass(state, window):
    pid = state["pass_id"]
    parts = (
        state["not_acquired"] + state["observed_water"]
        + state["observed_dry"] + state["unreadable_or_masked"]
    )
    _require(parts == state["aoi_pixels"] == window, f"{pid} states do not sum to the window")
    _require(
        state["in_footprint_pixels"] + state["not_acquired"] == window,
        f"{pid} footprint does not partition the window",
    )
    _require(
        state["observed_water_flood"] + state["observed_water_reference"] == state["observed_water"],
        f"{pid} water split disagrees",
    )
    _require(
        state["false_dry_pixels"] + state["excluded_and_flooded"] + state["excluded_stored_as_nodata"]
        == state["unreadable_or_masked"],
        f"{pid} exclusion split disagrees",
    )
    _require(
        state["in_footprint_pixels"]
        == state["observed_water"] + state["observed_dry"] + state["unreadable_or_masked"],
        f"{pid} footprint disagrees with state labels",
    )
    if state["standard_map_unflooded"]:
        share = f"{state['false_dry_pixels'] / state['standard_map_unflooded']:.4f}"
        _require(share == state["false_dry_share_of_unflooded"], f"{pid} excluded share mismatch")
    else:
        raise CaseError(f"{pid} has an empty flood-zero denominator")
    if state["in_footprint_pixels"]:
        share = f"{state['unreadable_or_masked'] / state['in_footprint_pixels']:.4f}"
        _require(share == state["share_unreadable_of_footprint"], f"{pid} unreadable share mismatch")
    else:
        raise CaseError(f"{pid} has an empty footprint denominator")
