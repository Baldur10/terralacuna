"""Independent expected table for the reviewed Beki counts. T03 descriptive checks."""
import json
import unittest
from unittest.mock import patch

from cases.beki.case import (
    FOCUS, layer_nodata, pixel_size, slice_occupancy, slice_time, verify,
)

# DESIGN §4 archival columns: valid exclusion cells, excluded∩flood-zero, flood-zero.
DESIGN = {
    "2022-09-27_desc": (20255484, 10522700, 20173189),
    "2024-06-29_asc": (18302657, 9867037, 17662801),
    "2024-07-04_asc": (13032774, 7067513, 12717993),
    "2025-06-29_asc": (13018084, 6943991, 12896530),
    "2025-07-06_asc": (18318124, 9575710, 18264788),
    "2025-07-08_desc": (2799189, 753495, 2151758),
}
JUNE29 = (
    "ENSEMBLE_FLOOD_20240629T115651_VV_AS020M_E039N024T3",
    "ENSEMBLE_FLOOD_20240629T115716_VV_AS020M_E039N024T3",
    "ENSEMBLE_FLOOD_20240629T115741_VV_AS020M_E039N024T3",
)


class BekiCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = verify()

    def test_t03_design_baseline(self):
        report = self.report
        self.assertFalse(report["scientific_clearance"])
        self.assertEqual(report["focus_pass"], FOCUS)
        self.assertEqual(report["items"], 18)
        self.assertEqual(report["layer_entries"], 72)
        self.assertEqual(report["unique_reference_files"], 3)
        self.assertFalse(report["rasters_present"])
        self.assertEqual(report["viewer_defaults"], "unknown")
        self.assertEqual(report["codebook"], "inferred-unconfirmed")
        self.assertEqual(report["window"]["cells"], 20275024)
        self.assertEqual(
            [report["rectangle"][key] for key in ("west", "south", "east", "north")],
            ["90.5", "26.2", "91.4", "26.95"],
        )
        by_id = {row["id"]: row for row in report["passes"]}
        self.assertEqual(list(by_id), list(DESIGN))
        for key, (footprint, excluded, zeros) in DESIGN.items():
            row = by_id[key]
            self.assertEqual(
                (row["inFootprint"], row["excludedAmongUnflooded"], row["publishedUnflooded"]),
                (footprint, excluded, zeros),
            )
            self.assertEqual(
                row["notAcquired"] + row["observedWater"] + row["observedDry"] + row["unreadable"],
                20275024,
            )
        focus = by_id[FOCUS]
        self.assertEqual(tuple(item["item"] for item in focus["slices"]), JUNE29)
        self.assertTrue(focus["slices"][0]["emptyOverlap"])
        self.assertEqual(focus["slices"][0]["valid"], 0)
        self.assertFalse(focus["referenceUsedInStates"])
        self.assertEqual(focus["referenceVintage"], "2017-06-01/2021-06-28")
        self.assertEqual(focus["referenceVersion"], "V04")
        self.assertEqual(focus["ensembleProductVersion"], "unconfirmed")
        self.assertEqual(focus["waterWithFloodCode"] + focus["waterLayerOnly"], focus["observedWater"])
        self.assertIn("Copernicus Emergency Management Service information 2022, 2024 and 2025", report["rights"]["notice"])

    def test_t03_july_residual_unexplained(self):
        july = self.report["july_residual"]
        self.assertEqual(july["pass"], "2025-07-08_desc")
        self.assertEqual(
            july["inFootprint"] - july["publishedUnflooded"] - july["publishedFlooded"] - july["excludedNodata"],
            291551,
        )
        self.assertEqual(july["remainder"], 291551)
        self.assertFalse(july["explained"])
        self.assertEqual(july["excludedAmongUnflooded"], 753495)
        self.assertNotEqual(july["remainder"], july["excludedAmongUnflooded"])

    def test_blockers_are_explicit(self):
        found = {row["id"] for row in self.report["blockers"]}
        self.assertEqual(found, {
            "codes", "rasters", "independent_coverage", "viewer_defaults",
            "july_residual", "design_table", "affine", "water_overlap",
        })
        self.assertTrue(all(row["status"] == "blocked" for row in self.report["blockers"]))
        self.assertIsNone(self.report["passes"][0]["overlapWater"])
        self.assertEqual(len(self.report["layer_digests"]), 72)
        self.assertTrue(all(len(row["sha256"]) == 64 for row in self.report["layer_digests"]))


class Validation(unittest.TestCase):
    def test_missing_nodata_is_value_error(self):
        with self.assertRaises(ValueError) as caught:
            layer_nodata({})
        self.assertNotIsInstance(caught.exception, KeyError)
        self.assertIn("nodata", str(caught.exception))
        self.assertEqual(layer_nodata({"nodata": 255}), 255)

    def test_malformed_slice_datetime(self):
        self.assertEqual(slice_time("2024-06-29T11:56:51Z"), "2024-06-29T11:56:51Z")
        for bad in ("2024-06-29", "2024-06-29T11:56:51+00:00", "2024-13-01T00:00:00Z", ""):
            with self.assertRaises(ValueError):
                slice_time(bad)

    def test_invalid_pixel_size(self):
        self.assertEqual(pixel_size({"pixel_size_m": 20}), 20)
        for bad in ({}, {"pixel_size_m": 10}, {"pixel_size_m": 0}, {"pixel_size_m": "20"}):
            with self.assertRaises(ValueError):
                pixel_size(bad)

    def test_empty_slice_cannot_report_excluded_cells(self):
        self.assertEqual(slice_occupancy(0, 0), (0, 0))
        with self.assertRaises(ValueError):
            slice_occupancy(0, 4)

    def test_verify_rejects_mutated_inputs(self):
        real_loads = json.loads

        def drop_nodata(text, *args, **kwargs):
            data = real_loads(text, *args, **kwargs)
            if isinstance(data, dict) and isinstance(data.get("passes"), dict):
                layer = next(iter(data["passes"].values()))["slices"][0]["layers"]["exclusion"]
                del layer["nodata"]
            return data

        with patch("cases.beki.case.json.loads", side_effect=drop_nodata):
            with self.assertRaises(ValueError) as caught:
                verify()
        self.assertIn("nodata", str(caught.exception))

        def bad_size(text, *args, **kwargs):
            data = real_loads(text, *args, **kwargs)
            if isinstance(data, dict) and "pixel_size_m" in data:
                data["pixel_size_m"] = 10
            return data

        with patch("cases.beki.case.json.loads", side_effect=bad_size):
            with self.assertRaises(ValueError) as caught:
                verify()
        self.assertIn("pixel_size_m", str(caught.exception))

        def bad_time(text, *args, **kwargs):
            data = real_loads(text, *args, **kwargs)
            if isinstance(data, dict) and isinstance(data.get("passes"), dict):
                data["passes"]["2024-06-29_asc"]["slices"][0]["datetime"] = "29 June 2024"
            return data

        with patch("cases.beki.case.json.loads", side_effect=bad_time):
            with self.assertRaises(ValueError) as caught:
                verify()
        self.assertIn("datetime", str(caught.exception))

        from cases.beki import case as case_module
        original_rows = case_module._rows

        def inflated(path):
            rows = original_rows(path)
            if path.name == "slice_stats.csv":
                for row in rows:
                    if row["valid_pixels"] == "0":
                        row["excluded"] = "5"
                        break
            return rows

        def agree_summary(text, *args, **kwargs):
            data = real_loads(text, *args, **kwargs)
            if isinstance(data, dict) and "pixel_size_m" in data:
                for row in data["slices"]:
                    if row["valid_pixels"] == 0:
                        row["excluded"] = 5
                        break
            return data

        with patch("cases.beki.case._rows", side_effect=inflated), patch(
            "cases.beki.case.json.loads", side_effect=agree_summary
        ):
            with self.assertRaises(ValueError) as caught:
                verify()
        self.assertIn("empty slice", str(caught.exception))
