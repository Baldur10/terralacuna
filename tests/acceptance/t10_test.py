"""T10. Offline bundle, failed-adapter isolation, relative catalog paths, rollback."""
import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pipeline.publish.demo import _public_adapter_path, make

NOTICE = "Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025"


def catalog_paths(atlas):
    rows = list(atlas["catalog"]["active"]) + list(atlas["catalog"]["quarantined"])
    paths = [row["path"] for row in rows]
    paths.extend(row["gap"]["where"] for row in atlas["catalog"]["quarantined"] if row.get("gap"))
    return paths


class OfflineCatalog(unittest.TestCase):
    def test_bundle_matches_publisher_and_stays_relative(self):
        atlas = make()
        on_disk = json.loads(Path("apps/web/data.js").read_text().removeprefix("const atlas="))
        self.assertEqual(on_disk, atlas)
        self.assertEqual({row["id"] for row in atlas["catalog"]["active"]}, {"gfm", "fixture-transect"})
        self.assertEqual(set(atlas["adapters"]), {"gfm", "fixture-transect"})
        for path in catalog_paths(atlas):
            self.assertFalse(Path(path).is_absolute(), path)
            self.assertTrue(path.startswith("adapters/"), path)
        html = Path("apps/web/index.html").read_text()
        self.assertIn('src="data.js"', html)
        self.assertIn('src="atlas.js"', html)
        self.assertNotIn("https://", html)

    def test_absolute_discovery_root_does_not_leak_host_paths(self):
        root = Path("adapters").resolve()
        self.assertTrue(root.is_absolute())
        atlas = make(str(root))
        blob = json.dumps(atlas["catalog"])
        self.assertNotIn(str(root), blob)
        self.assertNotIn(str(Path.cwd()), blob)
        for path in catalog_paths(atlas):
            self.assertFalse(Path(path).is_absolute(), path)
            self.assertNotIn("/home/", path)
            self.assertTrue(path.startswith("adapters/"), path)
        self.assertEqual(atlas["beki"]["notice"], NOTICE)
        self.assertIs(atlas["beki"]["scientificClearance"], False)
        self.assertEqual(_public_adapter_path("./adapters/gfm", "gfm"), "adapters/gfm")
        self.assertEqual(_public_adapter_path("...adapters/gfm", "gfm"), "...adapters/gfm")

    def test_failed_adapter_leaves_maps_and_the_other_view(self):
        baseline = make()
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "adapters"
            shutil.copytree("adapters", root)
            shutil.rmtree(root / "gfm")
            missing = make(str(root.resolve()))
            self.assertTrue(missing["synthetic"])
            self.assertEqual(len(missing["passes"]), 2)
            self.assertTrue(missing["edges"])
            self.assertEqual(missing["beki"]["status"], "unavailable")
            self.assertEqual(missing["beki"]["reason"], "adapter_missing")
            self.assertEqual(missing["beki"]["notice"], NOTICE)
            self.assertIs(missing["beki"]["scientificClearance"], False)
            self.assertEqual(set(missing["adapters"]), {"fixture-transect"})
            self.assertEqual({row["id"] for row in missing["catalog"]["active"]}, {"fixture-transect"})
            for path in catalog_paths(missing):
                self.assertFalse(Path(path).is_absolute(), path)
            quiet = json.loads((Path("adapters") / "gfm" / "manifest.json").read_text())
            quiet["access"] = "disabled"
            held_root = Path(tmp) / "disabled"
            shutil.copytree("adapters", held_root)
            (held_root / "gfm" / "manifest.json").write_text(json.dumps(quiet))
            held = make(str(held_root.resolve()))
            self.assertEqual(held["beki"]["reason"], "quarantined")
            self.assertEqual(held["catalog"]["quarantined"][0]["id"], "gfm")
            self.assertEqual(held["catalog"]["quarantined"][0]["gap"]["status"], "unavailable")
            self.assertIn("fixture-transect", held["adapters"])
            self.assertTrue(held["synthetic"])
            for path in catalog_paths(held):
                self.assertFalse(Path(path).is_absolute(), path)
        restored = make()
        self.assertEqual(restored["catalog"], baseline["catalog"])
        self.assertEqual(restored["beki"]["notice"], NOTICE)
        self.assertEqual(restored["adapters"]["gfm"]["focus"], "2024-06-29_asc")
        focus = next(row for row in restored["beki"]["passes"] if row["id"] == "2024-06-29_asc")
        self.assertEqual(focus["excludedAmongUnflooded"], 9867037)
        self.assertEqual(focus["publishedUnflooded"], 17662801)
