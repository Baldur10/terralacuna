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
        payload = json.dumps(data, sort_keys=True, separators=(",", ":"))
        self.assertFalse(any(token in payload.lower() for token in (
            "latitude", "longitude", "authorization", "password", "https://",
        )))
        on_disk = Path("apps/web/data.js").read_text().removeprefix("const atlas=")
        self.assertEqual(json.loads(on_disk), data)
