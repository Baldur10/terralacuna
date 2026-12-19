"""T09. Public artifacts keep rights, notices and a sensitive-token scan."""
import json
import unittest
from pathlib import Path

from pipeline.publish.demo import make

NOTICE = "Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025"
PAYLOAD_TOKENS = ("latitude", "longitude", "authorization", "password", "https://", ".tif", "href")
PAGE_TOKENS = ("latitude", "longitude", "authorization", "password", "https://")
PUBLIC = (
    Path("apps/web/data.js"),
    Path("apps/web/index.html"),
    Path("apps/web/guide.html"),
    Path("apps/web/atlas.js"),
    Path("apps/web/contributions/index.html"),
    Path("apps/web/contributions/walkthrough.js"),
)


class PublicRights(unittest.TestCase):
    def test_code_licence_and_source_notice_stay_separate(self):
        licence = Path("LICENSE").read_text()
        self.assertIn("MIT License", licence)
        data = make()
        self.assertEqual(data["beki"]["notice"], NOTICE)
        self.assertIs(data["beki"]["scientificClearance"], False)
        self.assertEqual(data["adapters"]["fixture-transect"]["licence"], "MIT")
        self.assertIs(data["adapters"]["gfm"]["scientificClearance"], False)
        self.assertEqual(data["adapters"]["gfm"]["notice"], NOTICE)
        payload = Path("apps/web/data.js").read_text()
        self.assertIn(NOTICE, payload)
        self.assertIn('"scientificClearance":false', payload.replace(" ", ""))

    def test_public_files_omit_sensitive_tokens_and_host_paths(self):
        data = make()
        payload = json.dumps(data, sort_keys=True).lower()
        for token in PAYLOAD_TOKENS:
            self.assertNotIn(token, payload, token)
        pages = "\n".join(path.read_text() for path in PUBLIC if path.name != "data.js").lower()
        for token in PAGE_TOKENS:
            self.assertNotIn(token, pages, token)
        joined = payload + "\n" + pages
        for row in data["catalog"]["active"] + data["catalog"]["quarantined"]:
            self.assertFalse(Path(row["path"]).is_absolute(), row["path"])
            self.assertNotIn("/home/", row["path"])
            self.assertNotIn("/tmp/", row["path"])
        self.assertNotIn("/home/", joined)
        focus = next(row for row in data["beki"]["passes"] if row["id"] == "2024-06-29_asc")
        self.assertEqual(focus["excludedAmongUnflooded"], 9867037)
        self.assertEqual(focus["publishedUnflooded"], 17662801)
        july = data["beki"]["julyResidual"]
        self.assertEqual(july["remainder"], 291551)
        self.assertEqual(july["excludedAmongUnflooded"], 753495)
        self.assertEqual(july["publishedUnflooded"], 2151758)
