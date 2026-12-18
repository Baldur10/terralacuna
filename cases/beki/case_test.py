"""Independent expected table for the reviewed Beki counts. T03 descriptive checks."""
import unittest

from cases.beki.case import FOCUS, verify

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
