"""The offline atlas keeps the synthetic grid and the archival table apart."""
import json
import unittest
from pathlib import Path

from pipeline.publish.demo import make


class PublishBeki(unittest.TestCase):
    def test_bundle_splits_evidence(self):
        data = make()
        self.assertTrue(data["synthetic"])
        self.assertFalse(data["beki"]["synthetic"])
        self.assertEqual(data["beki"]["focus"], "2024-06-29_asc")
        self.assertEqual(len(data["passes"]), 2)
        self.assertEqual(len(data["beki"]["passes"]), 6)
        self.assertEqual(set(data["adapters"]), {"gfm", "fixture-transect"})
        self.assertEqual(data["beki"], data["adapters"]["gfm"])
        self.assertTrue(data["adapters"]["fixture-transect"]["synthetic"])
        self.assertEqual(data["adapters"]["fixture-transect"]["cells"], 5)
        self.assertEqual({row["id"] for row in data["catalog"]["active"]}, {"gfm", "fixture-transect"})
        self.assertEqual(data["catalog"]["quarantined"], [])
        for row in data["catalog"]["active"]:
            self.assertFalse(row["path"].startswith("/"))
            self.assertTrue(row["path"].startswith("adapters/"))
        focus = next(row for row in data["beki"]["passes"] if row["id"] == data["beki"]["focus"])
        self.assertEqual(focus["excludedAmongUnflooded"], 9867037)
        self.assertEqual(focus["publishedUnflooded"], 17662801)
        july = data["beki"]["julyResidual"]
        self.assertEqual(july["remainder"], 291551)
        self.assertEqual(july["excludedAmongUnflooded"], 753495)
        self.assertNotEqual(july["remainder"], july["excludedAmongUnflooded"])
        payload = json.dumps(data, sort_keys=True, separators=(",", ":"))
        self.assertFalse(any(token in payload.lower() for token in (
            "latitude", "longitude", "authorization", "password", "https://",
        )))
        on_disk = Path("apps/web/data.js").read_text().removeprefix("const atlas=")
        self.assertEqual(json.loads(on_disk), data)
