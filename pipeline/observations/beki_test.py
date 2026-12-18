"""T01 and T04 for reviewed Beki inputs, plus the public/synthetic split."""
import json
import unittest
from pathlib import Path

from packages.contracts.contracts import check
from pipeline.observations.beki import archival_state, divergent_from_truth_table, public_counts, records
from pipeline.observations.science import classify, display


class BekiObservations(unittest.TestCase):
    def test_t01_missing_is_not_dry(self):
        self.assertIsNone(classify(0, 255, 0)[0])
        self.assertEqual(classify(255, 255, 255, 0)[0], "not_acquired")
        self.assertIsNone(classify(0, 0, 0, 0)[0])
        self.assertEqual(archival_state(2, 0, 0), ("unresolved", "invalid_code"))
        self.assertEqual(archival_state(255, 0, 0)[0], "not_acquired")
        gap = divergent_from_truth_table()
        self.assertTrue(gap["disagrees"])
        self.assertEqual(gap["demo"], ("observed_dry", "demo_labels_missing_as_dry"))
        self.assertIsNone(gap["conservative"][0])

    def test_t04_native_counts_and_ties(self):
        rows = [dict(cell=divmod(i, 5), state=s) for i, s in enumerate("a" * 10 + "b" * 9 + "c" * 6 + "ab")]
        minority, tie = display(rows)
        self.assertEqual((minority["mode"], minority["n"], minority["counts"]["a"]), ("a", 25, 10))
        self.assertLess(minority["counts"]["a"], minority["n"] / 2)
        self.assertEqual((tie["mode"], tie["n"]), ("mixed", 2))
        view = public_counts()
        self.assertFalse(view["synthetic"])
        self.assertFalse(view["scientificClearance"])
        focus = next(row for row in view["passes"] if row["id"] == view["focus"])
        self.assertEqual(focus["excludedAmongUnflooded"], 9867037)
        self.assertEqual(focus["publishedUnflooded"], 17662801)
        self.assertIsNone(focus["overlapWater"])
        self.assertTrue(all(row.get("cells") is None for row in view["passes"]))
        blob = json.dumps(view).lower()
        for token in ("latitude", "longitude", "authorization", "password", "https://", ".tif"):
            self.assertNotIn(token, blob)

    def test_contract_records_keep_four_tags(self):
        rows = records()
        self.assertIsNone(check(rows))
        tags = [row["tag"] for row in rows if row["type"] == "Observation"]
        self.assertEqual(tags.count("Data"), 6)
        self.assertIn("Interpretation", tags)
        self.assertIn("Situated knowledge", tags)
        self.assertIn("Speculation", tags)
        absent = [row for row in rows if row["id"] in ("beki.obs.situated", "beki.obs.speculation")]
        self.assertTrue(all(row["value"] is None and row["raw"] is None for row in absent))
        data = next(row for row in rows if row["id"] == "beki.obs.2024-06-29.data")
        self.assertIsNone(data["value"])
        self.assertEqual(data["raw"]["excludedAmongUnflooded"], 9867037)
        self.assertEqual(data["raw"]["publishedUnflooded"], 17662801)
        guide = Path("apps/web/guide.html").read_text()
        self.assertIn("9,867,037", guide)
        self.assertIn("17,662,801", guide)
        self.assertIn("291,551", guide)
        self.assertIn("Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025", guide)
