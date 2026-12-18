"""B2b and P1. Both Gate 1 adapters discover, and T06 removes either one."""
import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from connections.synthetic import rule
from packages.connections.engine import join
from packages.registry.registry import Registry
from packages.registry.sanitize import assert_public
from pipeline.publish.demo import make

NOTICE = "Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025"
CELLS = (
    ("0", "mapped_flood"),
    ("1", "excluded"),
    ("2", "excluded"),
    ("3", "no_mapped_water"),
    ("4", "unresolved"),
)


def coincide(reg):
    if "coincide" in reg.modules:
        return
    reg.install(rule("coincide", "raster"), lambda left, right: ({"same": left == right}, None))


def matched_edges(reg):
    coincide(reg)
    batch = join(reg, "coincide", "fixture-transect.state", "fixture-transect.repeat", "keep")
    return [row for row in batch if row["type"] == "Edge"]


class GateAdapters(unittest.TestCase):
    def test_both_adapters_discover_and_keep_archival_numbers(self):
        reg = Registry.discover("adapters")
        self.assertEqual(set(reg.active_adapters()), {"gfm", "fixture-transect"})
        gfm = reg.active_adapters()["gfm"]
        fixture = reg.active_adapters()["fixture-transect"]
        self.assertIs(gfm["report"]["scientific_clearance"], False)
        self.assertFalse(gfm["view"]["scientificClearance"])
        self.assertFalse(gfm["view"]["synthetic"])
        self.assertEqual(gfm["view"]["notice"], NOTICE)
        focus = next(row for row in gfm["view"]["passes"] if row["id"] == gfm["view"]["focus"])
        self.assertEqual(focus["excludedAmongUnflooded"], 9867037)
        self.assertEqual(focus["publishedUnflooded"], 17662801)
        july = gfm["view"]["julyResidual"]
        self.assertEqual(july["remainder"], 291551)
        self.assertEqual(july["excludedAmongUnflooded"], 753495)
        self.assertEqual(july["publishedUnflooded"], 2151758)
        self.assertNotEqual(july["remainder"], july["excludedAmongUnflooded"])
        anchors = gfm["protocol"].read_anchors("beki.layer.flood", gfm["report"])
        self.assertEqual(anchors, {"status": "unavailable", "reason": "cell_grid_not_cleared"})
        self.assertIs(fixture["view"]["scientificClearance"], False)
        self.assertTrue(fixture["view"]["synthetic"])
        self.assertEqual(fixture["view"]["licence"], "MIT")
        self.assertNotIn("species", json.dumps(fixture["view"]).lower())
        pairs = fixture["protocol"].read_anchors("fixture-transect.state", fixture["report"])
        self.assertEqual(tuple(pairs), CELLS)
        self.assertEqual(
            tuple(fixture["protocol"].read_anchors("fixture-transect.repeat", fixture["report"])),
            CELLS,
        )
        with self.assertRaises(ValueError):
            assert_public({"note": "https://example.test"})
        kinds = {row["type"] for row in fixture["records"]}
        self.assertTrue({"Source", "Layer", "Coverage", "Gap", "Run"} <= kinds)
        coincide(reg)
        grid = join(reg, "coincide", "beki.layer.flood", "beki.layer.exclusion", "cells")
        self.assertEqual(grid[0]["status"], "unavailable")
        self.assertEqual(grid[0]["reason"], "cell_grid_not_cleared")
        self.assertIsNone(grid[0]["numerator"])
        self.assertIsNone(grid[0]["denominator"])
        self.assertNotEqual(grid[0]["denominator"], 0)
        self.assertEqual(grid[1]["type"], "Gap")
        self.assertEqual(grid[1]["status"], "unavailable")
        edges = matched_edges(reg)
        self.assertEqual(len(edges), 5)
        self.assertTrue(all(row["status"] == "matched" for row in edges))
        self.assertIn("gfm", reg.active_adapters())

    def test_t06_removing_either_adapter_leaves_the_other_atlas(self):
        live = Registry.discover("adapters")
        saved = json.loads(json.dumps(matched_edges(live)))
        gfm_view = json.loads(json.dumps(live.active_adapters()["gfm"]["view"]))
        fixture_view = json.loads(json.dumps(live.active_adapters()["fixture-transect"]["view"]))
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "adapters"
            shutil.copytree("adapters", root)
            shutil.rmtree(root / "gfm")
            again = Registry.discover(root)
            self.assertEqual(set(again.active_adapters()), {"fixture-transect"})
            self.assertNotIn("gfm", again.quarantined)
            self.assertEqual(again.active_adapters()["fixture-transect"]["view"], fixture_view)
            self.assertEqual(json.loads(json.dumps(matched_edges(again))), saved)
            missing = join(again, "coincide", "fixture-transect.state", "beki.layer.flood", "drop")
            self.assertEqual([row["type"] for row in missing], ["Edge", "Gap"])
            self.assertEqual(missing[0]["status"], "unavailable")
            self.assertEqual(missing[0]["reason"], "missing_module")
            self.assertIsNone(missing[0]["denominator"])
            self.assertEqual(missing[1]["status"], "unavailable")
            atlas = make(root)
            self.assertTrue(atlas["synthetic"])
            self.assertEqual(len(atlas["passes"]), 2)
            self.assertTrue(atlas["edges"])
            self.assertEqual(atlas["beki"]["status"], "unavailable")
            self.assertFalse(atlas["beki"]["synthetic"])
            self.assertEqual(atlas["beki"]["reason"], "adapter_missing")
            self.assertEqual(atlas["beki"]["notice"], NOTICE)
            self.assertIs(atlas["beki"]["scientificClearance"], False)
            self.assertEqual(set(atlas["adapters"]), {"fixture-transect"})
            self.assertEqual(atlas["catalog"]["quarantined"], [])
            quiet = json.loads((Path("adapters") / "gfm" / "manifest.json").read_text())
            quiet["access"] = "disabled"
            restored = Path(tmp) / "disabled"
            shutil.copytree("adapters", restored)
            (restored / "gfm" / "manifest.json").write_text(json.dumps(quiet))
            disabled = Registry.discover(restored)
            self.assertEqual(set(disabled.active_adapters()), {"fixture-transect"})
            self.assertEqual(disabled.quarantined["gfm"]["reason"], "disabled")
            self.assertEqual(disabled.quarantined["gfm"]["gap"]["status"], "unavailable")
            self.assertEqual(disabled.quarantined["gfm"]["gap"]["facet"], "provenance")
            self.assertIn("not a zero", disabled.quarantined["gfm"]["gap"]["prohibited"])
            off = join(disabled, "coincide", "fixture-transect.state", "beki.layer.flood", "off")
            self.assertEqual(off[0]["status"], "unavailable")
            self.assertIsNone(off[0]["denominator"])
            held = make(restored)
            self.assertEqual(held["beki"]["status"], "unavailable")
            self.assertEqual(held["beki"]["reason"], "quarantined")
            self.assertEqual(held["beki"]["notice"], NOTICE)
            self.assertFalse(held["beki"]["synthetic"])
            self.assertEqual(held["catalog"]["quarantined"][0]["gap"]["status"], "unavailable")
            self.assertIn("fixture-transect", held["adapters"])
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "adapters"
            shutil.copytree("adapters", root)
            shutil.rmtree(root / "fixture-transect")
            again = Registry.discover(root)
            self.assertEqual(set(again.active_adapters()), {"gfm"})
            self.assertEqual(again.active_adapters()["gfm"]["view"], gfm_view)
            self.assertIs(again.active_adapters()["gfm"]["view"]["scientificClearance"], False)
            coincide(again)
            missing = join(again, "coincide", "fixture-transect.state", "fixture-transect.repeat", "drop")
            self.assertEqual(missing[0]["status"], "unavailable")
            self.assertEqual(missing[0]["reason"], "missing_module")
            self.assertEqual(missing[1]["type"], "Gap")
            self.assertIsNone(missing[0]["denominator"])
            atlas = make(root)
            self.assertTrue(atlas["synthetic"])
            self.assertEqual(len(atlas["passes"]), 2)
            self.assertFalse(atlas["beki"]["synthetic"])
            self.assertNotEqual(atlas["beki"].get("status"), "unavailable")
            self.assertEqual(atlas["beki"]["notice"], NOTICE)
            self.assertEqual(atlas["beki"]["focus"], "2024-06-29_asc")
            focus = next(row for row in atlas["beki"]["passes"] if row["id"] == "2024-06-29_asc")
            self.assertEqual(focus["excludedAmongUnflooded"], 9867037)
            self.assertEqual(set(atlas["adapters"]), {"gfm"})
            quiet_fixture = {
                "id": "fixture-transect",
                "version": "1.0.0",
                "contract": "1.0.0",
                "kind": "adapter",
                "capabilities": ["synthetic-cells"],
                "needs": [],
                "access": "disabled",
            }
            folder = root / "fixture-transect"
            folder.mkdir()
            (folder / "manifest.json").write_text(json.dumps(quiet_fixture))
            (folder / "adapter.py").write_text("raise SystemExit('must not import')\n")
            disabled = Registry.discover(root)
            self.assertIn("gfm", disabled.active_adapters())
            self.assertEqual(disabled.quarantined["fixture-transect"]["reason"], "disabled")
            self.assertNotIn("must not import", json.dumps(disabled.quarantined))
            self.assertEqual(disabled.active_adapters()["gfm"]["view"]["notice"], NOTICE)
