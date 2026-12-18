"""T02 · grid rejection and no cross-slice fill. No live fetch."""
import json
import unittest

from adapters.gfm.adapter import compose_tuples, describe, open_case, read_batches, same_grid


class GfmAdapter(unittest.TestCase):
    def test_reviewed_grid_origin_unrecorded(self):
        report = open_case()
        info = describe(report)
        self.assertEqual(info["grid_status"], "origin_unrecorded")
        self.assertFalse(info["live_fetch"])
        self.assertNotIn("https://", json.dumps(read_batches(report)))
        batches = read_batches(report)
        self.assertEqual(len(batches), 6)
        self.assertIsNone(batches[0]["cells"])
        self.assertFalse(batches[0]["reference_used"])
        self.assertIn("codes", batches[0]["warnings"])

    def test_t02_shift_and_shape(self):
        base = {"crs": "EPSG:27703", "shape": [2, 2], "dtype": "uint8", "nodata": 255.0}
        self.assertEqual(same_grid([base, dict(base)]), "origin_unrecorded")
        aligned = dict(base, transform=(20, 0, 0, -20, 0, 0))
        self.assertEqual(same_grid([aligned, dict(aligned)]), "aligned")
        with self.assertRaises(ValueError) as shifted:
            same_grid([aligned, dict(aligned, transform=(20, 0, 0, -20, 10, 0))])
        self.assertEqual(str(shifted.exception), "half_cell_shift")
        with self.assertRaises(ValueError) as shaped:
            same_grid([base, dict(base, shape=[2, 3])])
        self.assertEqual(str(shaped.exception), "incompatible_grid")

    def test_t02_no_cross_slice_fill(self):
        dry = {"item": "a", "time": "1", "e": 0, "f": 0, "w": 0}
        later = {"item": "b", "time": "2", "e": 0, "f": 0, "w": 0}
        forward = compose_tuples([later, dry])
        backward = compose_tuples([dry, later])
        self.assertEqual(forward, backward)
        self.assertEqual(forward["winner"], "a")
        self.assertEqual(forward["state"], "observed_dry")
        mixed = compose_tuples([
            {"item": "a", "time": "1", "e": 0, "f": 255, "w": 255},
            {"item": "b", "time": "2", "e": 255, "f": 0, "w": 0},
        ])
        self.assertIsNone(mixed["state"])
        self.assertEqual(mixed["reason"], "partial_only")
        conflict = compose_tuples([
            {"item": "a", "time": "1", "e": 0, "f": 0, "w": 0},
            {"item": "b", "time": "2", "e": 0, "f": 1, "w": 1},
        ])
        self.assertEqual(conflict["reason"], "overlap_conflict")
        invalid = compose_tuples([{"item": "a", "time": "1", "e": 2, "f": 0, "w": 0}])
        self.assertEqual(invalid["reason"], "invalid_code")
        self.assertIsNone(invalid["state"])
        missing = compose_tuples([{"item": "a", "time": "1", "e": 0, "f": 255, "w": 0}])
        self.assertIsNone(missing["state"])
        self.assertNotEqual(missing["reason"], "no_mapped_water")
