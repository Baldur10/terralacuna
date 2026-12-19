"""C1b discovery, quarantine and unavailable joins. T06 without the later GFM retrofit."""
import json
import shutil
import unittest
from jsonschema import Draft7Validator
from pathlib import Path
from tempfile import TemporaryDirectory

from connections.synthetic import layer, rule
from packages.contracts.contracts import check
from packages.connections.engine import join
from packages.registry.manifest import MANIFEST_SCHEMA, classify_manifest
from packages.registry.registry import Registry
from packages.registry.sanitize import assert_public
from pipeline.publish.demo import make

EXAMPLE = {
    "id": "gfm",
    "version": "1.0.0",
    "contract": "1.0.0",
    "kind": "adapter",
    "capabilities": ["categorical-raster", "archival-counts"],
    "needs": [],
    "access": "derived-counts",
}
STANDARD = """
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "blockers": ["fixture"], "digests": {}}

    def records(self, report):
        import json
        from pathlib import Path
        return json.loads(Path(__file__).with_name("records.json").read_text())

    def read_anchors(self, layer_id, report):
        return [(str(i), name) for i, name in enumerate(("flood", "excluded", "excluded", "dry", "unresolved"))]

    def public_view(self, report):
        return {"kind": "fixture", "synthetic": True, "scientificClearance": False}
"""
RAISE = 'raise RuntimeError("imported")\n'


def manifest(name, **overrides):
    body = {
        "id": name,
        "version": "1.0.0",
        "contract": "1.0.0",
        "kind": "adapter",
        "capabilities": ["table"],
        "needs": [],
        "access": "public",
    }
    body.update(overrides)
    return body


def layer_record(key, sensitivity="public"):
    row = layer(key, "raster")
    row["sensitivity"] = sensitivity
    return row


def add(root, name, source=STANDARD, records=None, **overrides):
    folder = Path(root) / name
    folder.mkdir()
    (folder / "manifest.json").write_text(json.dumps(manifest(name, **overrides)))
    if source is not None:
        (folder / "adapter.py").write_text(source)
    if records is not None:
        (folder / "records.json").write_text(json.dumps(records))
    return folder


def coincide(reg):
    reg.install(rule("coincide", "raster"), lambda left, right: ({"same": left == right}, None))


class Manifest(unittest.TestCase):
    def test_example_and_reasons(self):
        self.assertIsNone(classify_manifest(EXAMPLE))
        Draft7Validator(MANIFEST_SCHEMA).validate(EXAMPLE)
        self.assertEqual(classify_manifest({**EXAMPLE, "contract": "9.0.0"}), "incompatible_contract")
        self.assertEqual(classify_manifest({**EXAMPLE, "kind": "case"}), "incompatible_contract")
        self.assertEqual(classify_manifest({**EXAMPLE, "access": "disabled"}), "disabled")
        self.assertEqual(classify_manifest([]), "invalid_manifest")
        self.assertEqual(classify_manifest({**EXAMPLE, "version": "9.0.0"}), "invalid_manifest")
        self.assertIsNone(assert_public({"west": 1, "south": 2, "east": 3, "north": 4, "scientificClearance": False}))
        with self.assertRaises(ValueError):
            assert_public({"note": "https://example.test"})
        with self.assertRaises(ValueError):
            assert_public({"file": "tile.tif"})
        with self.assertRaises(ValueError):
            assert_public({"place": "latitude 0"})


class Discovery(unittest.TestCase):
    def test_empty_and_unlisted_directories_are_not_errors(self):
        with TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty"
            empty.mkdir()
            reg = Registry.discover(empty)
            self.assertEqual(reg.active_adapters(), {})
            self.assertEqual(reg.quarantined, {})
            skipped = Path(tmp) / "notes"
            skipped.mkdir()
            (skipped / "adapter.py").write_text(RAISE)
            reg = Registry.discover(tmp)
            self.assertNotIn("notes", reg.quarantined)
            self.assertNotIn("notes", reg.active_adapters())
        import adapters.gfm.adapter as gfm
        before = gfm.open_case
        with TemporaryDirectory() as shadowed:
            add(shadowed, "gfm", records=[layer_record("gfm.grid")])
            found = Registry.discover(shadowed)
            self.assertIn("gfm", found.active_adapters())
        import adapters.gfm.adapter as again
        self.assertIs(again.open_case, before)
        live = Registry.discover("adapters")
        self.assertEqual(set(live.active_adapters()), {"gfm", "fixture-transect"})
        self.assertNotIn("surveys", live.quarantined)
        self.assertNotIn("transport", live.quarantined)
        missing = Registry.discover("adapters/does-not-exist")
        self.assertEqual(missing.active_adapters(), {})

    def test_quarantine_keeps_a_healthy_sibling(self):
        with TemporaryDirectory() as tmp:
            add(tmp, "keep", records=[layer_record("keep.grid")], capabilities=["unlisted-table"])
            add(tmp, "one", RAISE, id="shared")
            add(tmp, "two", RAISE, id="shared")
            add(tmp, "loop-a", RAISE, needs=["loop-b"])
            add(tmp, "loop-b", RAISE, needs=["loop-a"])
            add(tmp, "hanger", RAISE, needs=["loop-a"])
            add(tmp, "future", RAISE, contract="9.0.0")
            add(tmp, "boom", """
class Adapter:
    def open(self, config):
        raise RuntimeError("open failed")
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"ok": True}
""")
            add(tmp, "quiet", RAISE, access="disabled")
            broken = Path(tmp) / "broken"
            broken.mkdir()
            (broken / "manifest.json").write_text("[]")
            (broken / "adapter.py").write_text(RAISE)
            garbage = Path(tmp) / "garbage"
            garbage.mkdir()
            (garbage / "manifest.json").write_text("{")
            (garbage / "adapter.py").write_text(RAISE)
            add(tmp, "ghost", RAISE, needs=["absent"])
            syntax = Path(tmp) / "syntax"
            syntax.mkdir()
            (syntax / "manifest.json").write_text(json.dumps(manifest("syntax")))
            (syntax / "adapter.py").write_text("def open(:\n")
            add(tmp, "odd", RAISE, id="other")
            reg = Registry.discover(tmp)
            self.assertEqual(set(reg.active_adapters()), {"keep"})
            self.assertEqual(reg.active_adapters()["keep"]["manifest"]["capabilities"], ["unlisted-table"])
            self.assertIs(reg.active_adapters()["keep"]["report"]["scientific_clearance"], False)
            self.assertIn("keep.grid", reg.modules)
            reasons = {key: entry["reason"] for key, entry in reg.quarantined.items()}
            self.assertEqual(reasons["one"], "duplicate_id")
            self.assertEqual(reasons["two"], "duplicate_id")
            self.assertEqual(reg.quarantined["one"]["id"], "shared")
            self.assertEqual(reasons["loop-a"], "dependency_cycle")
            self.assertEqual(reasons["loop-b"], "dependency_cycle")
            self.assertEqual(reasons["hanger"], "missing_dependency")
            self.assertEqual(reasons["future"], "incompatible_contract")
            self.assertEqual(reasons["boom"], "open_failed")
            self.assertEqual(reasons["quiet"], "disabled")
            self.assertEqual(reasons["broken"], "invalid_manifest")
            self.assertEqual(reasons["garbage"], "invalid_manifest")
            self.assertEqual(reasons["ghost"], "missing_dependency")
            self.assertEqual(reasons["syntax"], "import_error")
            self.assertEqual(reasons["odd"], "invalid_manifest")
            self.assertNotIn("shared", reg.active_adapters())
            gaps = [entry["gap"] for entry in reg.quarantined.values()]
            self.assertIsNone(check(gaps))
            self.assertTrue(all(row["status"] == "unavailable" and row["facet"] == "provenance" for row in gaps))
            self.assertTrue(all("registry.discover" in row["evidence"] for row in gaps))
            self.assertEqual(len({row["time"] for row in gaps}), 1)
            quiet = reg.quarantined["quiet"]["gap"]
            self.assertEqual(quiet["subjectRef"], "adapter.quiet")
            self.assertIn("not a zero", quiet["prohibited"])
            self.assertIn("other adapters stay active", quiet["impact"])
            self.assertIn("rerun discovery", quiet["next"])
            self.assertTrue(set(reg.active_adapters()).isdisjoint(reg.quarantined))

    def test_dependency_order_and_remote_root(self):
        parent = '''
class Adapter:
    def open(self, config):
        from pathlib import Path
        Path(__file__).resolve().parents[1].joinpath("order.txt").write_text("parent\\n")
        return {"scientific_clearance": False, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"kind": "fixture", "synthetic": True, "scientificClearance": False}
'''
        child = '''
class Adapter:
    def open(self, config):
        from pathlib import Path
        text = Path(__file__).resolve().parents[1].joinpath("order.txt").read_text()
        if "parent" not in text:
            raise RuntimeError("parent was not opened")
        return {"scientific_clearance": False, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"kind": "fixture", "synthetic": True, "scientificClearance": False}
'''
        with TemporaryDirectory() as tmp:
            add(tmp, "child", child, needs=["parent"])
            add(tmp, "parent", parent)
            reg = Registry.discover(tmp)
            self.assertEqual(set(reg.active_adapters()), {"child", "parent"})
            opener = '''
class Adapter:
    def open(self, config):
        from pathlib import Path
        Path(__file__).with_name("opened").write_text("yes")
        return {"scientific_clearance": False, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"kind": "fixture", "synthetic": True, "scientificClearance": False}
'''
            remote = Path(tmp) / "remote"
            remote.mkdir()
            add(remote, "local", opener)
            refused = Registry.discover(remote, {"artifact_root": "https://example.test/rasters"})
            self.assertEqual(refused.active_adapters(), {})
            self.assertEqual(refused.quarantined["local"]["reason"], "open_failed")
            self.assertFalse((remote / "local" / "opened").exists())

    def test_derived_counts_register_and_private_is_restricted(self):
        direct = Registry()
        with self.assertRaises(ValueError) as caught:
            direct.install(layer_record("secret.grid", "private"), None)
        self.assertEqual(str(caught.exception), "restricted")
        direct.install(layer_record("counts.grid", "derived-counts"), lambda: ())
        self.assertEqual(direct.modules["counts.grid"][0]["sensitivity"], "derived-counts")
        with TemporaryDirectory() as tmp:
            add(tmp, "counts", records=[layer_record("counts.grid", "derived-counts")])
            add(tmp, "keep", records=[layer_record("keep.grid")])
            add(tmp, "raw", records=[
                layer_record("raw.kept", "public"),
                layer_record("raw.secret", "private"),
            ])
            cleared = '''
class Adapter:
    def open(self, config):
        return {"scientific_clearance": True}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"scientificClearance": True}
'''
            leaked = '''
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"note": "https://example.test/hidden"}
'''
            blocked = '''
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "blockers": ["origin_unrecorded"], "digests": {}}
    def records(self, report):
        import json
        from pathlib import Path
        return json.loads(Path(__file__).with_name("records.json").read_text())
    def read_anchors(self, layer_id, report):
        return {"status": "unavailable", "reason": "cell_grid_not_cleared"}
    def public_view(self, report):
        return {"kind": "fixture", "synthetic": True, "scientificClearance": False, "grid": "origin_unrecorded"}
'''
            add(tmp, "cleared", cleared)
            add(tmp, "leaked", leaked)
            add(tmp, "blocked", blocked, records=[layer_record("blocked.grid", "derived-counts")])
            reg = Registry.discover(tmp)
            self.assertEqual(reg.modules["counts.grid"][0]["sensitivity"], "derived-counts")
            self.assertIn("counts", reg.active_adapters())
            self.assertIn("keep", reg.active_adapters())
            self.assertIn("blocked", reg.active_adapters())
            self.assertNotIn("raw", reg.active_adapters())
            self.assertNotIn("cleared", reg.active_adapters())
            self.assertNotIn("leaked", reg.active_adapters())
            self.assertEqual(reg.quarantined["raw"]["reason"], "restricted")
            self.assertEqual(reg.quarantined["raw"]["layers"], ["raw.kept", "raw.secret"])
            self.assertEqual(reg.quarantined["cleared"]["reason"], "open_failed")
            self.assertEqual(reg.quarantined["leaked"]["reason"], "public_view")
            self.assertNotIn("raw.kept", reg.modules)
            self.assertNotIn("raw.secret", reg.modules)
            self.assertIs(reg.active_adapters()["blocked"]["report"]["scientific_clearance"], False)
            coincide(reg)
            matched = join(reg, "coincide", "counts.grid", "counts.grid", "agg")
            self.assertEqual(sum(row.get("status") == "matched" for row in matched), 5)
            old = json.loads(json.dumps(reg.history))
            refused = join(reg, "coincide", "keep.grid", "raw.secret", "drop")
            self.assertEqual(reg.history[:len(old)], old)
            self.assertEqual(refused[0]["status"], "unavailable")
            self.assertEqual(refused[0]["reason"], "quarantined")
            self.assertIsNone(refused[0]["numerator"])
            self.assertIsNone(refused[0]["denominator"])
            self.assertEqual(refused[1]["status"], "unavailable")
            self.assertEqual(refused[1]["facet"], "relational")
            grid = join(reg, "coincide", "blocked.grid", "keep.grid", "cells")
            self.assertEqual(grid[0]["status"], "unavailable")
            self.assertEqual(grid[0]["reason"], "cell_grid_not_cleared")
            self.assertIsNone(grid[0]["denominator"])
            self.assertNotEqual(grid[0]["denominator"], 0)
            self.assertIn("No mortality", grid[0]["limits"])
            self.assertIn("blocked", reg.active_adapters())

    def test_t06_removal_leaves_the_other_adapter_and_the_atlas(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            add(root, "alpha", records=[layer_record("alpha.grid")])
            add(root, "beta", records=[layer_record("beta.grid")])
            reg = Registry.discover(root)
            self.assertEqual(set(reg.active_adapters()), {"alpha", "beta"})
            view = reg.active_adapters()["alpha"]["view"]
            coincide(reg)
            matched = join(reg, "coincide", "alpha.grid", "alpha.grid", "keep")
            self.assertTrue(any(row.get("status") == "matched" for row in matched))
            saved = json.loads(json.dumps(matched))
            shutil.rmtree(root / "beta")
            again = Registry.discover(root)
            self.assertEqual(set(again.active_adapters()), {"alpha"})
            self.assertNotIn("beta", again.quarantined)
            self.assertEqual(again.active_adapters()["alpha"]["view"], view)
            coincide(again)
            self.assertEqual(json.loads(json.dumps(join(again, "coincide", "alpha.grid", "alpha.grid", "keep"))), saved)
            missing = join(again, "coincide", "alpha.grid", "beta.grid", "drop")
            self.assertEqual([row["type"] for row in missing], ["Edge", "Gap"])
            self.assertEqual(missing[0]["status"], "unavailable")
            self.assertEqual(missing[0]["reason"], "missing_module")
            self.assertIsNone(missing[0]["numerator"])
            self.assertIsNone(missing[0]["denominator"])
            self.assertEqual(missing[1]["status"], "unavailable")
            self.assertEqual(missing[1]["id"], "gap." + missing[0]["id"])
            self.assertIn("No mortality", missing[0]["limits"])
            quiet = dict(manifest("beta"), access="disabled")
            add(root, "beta", RAISE, access="disabled")
            (root / "beta" / "manifest.json").write_text(json.dumps(quiet))
            disabled = Registry.discover(root)
            self.assertEqual(set(disabled.active_adapters()), {"alpha"})
            self.assertEqual(disabled.quarantined["beta"]["reason"], "disabled")
            self.assertEqual(disabled.quarantined["beta"]["gap"]["status"], "unavailable")
            self.assertEqual(disabled.active_adapters()["alpha"]["view"], view)
            coincide(disabled)
            edge = join(disabled, "coincide", "alpha.grid", "beta.grid", "off")[0]
            self.assertEqual(edge["status"], "unavailable")
            self.assertIsNone(edge["denominator"])
        atlas = make()
        self.assertTrue(atlas["synthetic"])
        self.assertFalse(atlas["beki"]["synthetic"])
        self.assertIs(atlas["beki"]["scientificClearance"], False)
        self.assertEqual(set(atlas["adapters"]), {"gfm", "fixture-transect"})

    def test_camel_case_clearance_and_system_exit_stay_quarantined(self):
        exiting = '''
import sys
class Adapter:
    def open(self, config):
        sys.exit("open")
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"scientificClearance": False}
'''
        exit_records = '''
import sys
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "blockers": [], "digests": {}}
    def records(self, report):
        sys.exit("records")
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"scientificClearance": False}
'''
        exit_view = '''
import sys
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        sys.exit("view")
'''
        camel_report = '''
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "scientificClearance": True, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"scientificClearance": False}
'''
        camel_view = '''
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"scientific_clearance": False, "scientificClearance": True}
'''
        with TemporaryDirectory() as tmp:
            add(tmp, "able", records=[layer_record("able.grid")])
            add(tmp, "exit-open", exiting)
            add(tmp, "exit-records", exit_records)
            add(tmp, "exit-view", exit_view)
            add(tmp, "camel-report", camel_report)
            add(tmp, "camel-view", camel_view)
            add(tmp, "keep", records=[layer_record("keep.grid")])
            broken = Path(tmp) / "exit-import"
            broken.mkdir()
            (broken / "manifest.json").write_text(json.dumps(manifest("exit-import")))
            (broken / "adapter.py").write_text("import sys\nsys.exit('import')\n")
            reg = Registry.discover(tmp)
            self.assertEqual(set(reg.active_adapters()), {"able", "keep"})
            self.assertEqual(reg.quarantined["exit-import"]["reason"], "import_error")
            self.assertEqual(reg.quarantined["exit-import"]["detail"], "SystemExit")
            self.assertEqual(reg.quarantined["exit-open"]["reason"], "open_failed")
            self.assertEqual(reg.quarantined["exit-open"]["detail"], "SystemExit")
            self.assertEqual(reg.quarantined["exit-records"]["reason"], "invalid_records")
            self.assertEqual(reg.quarantined["exit-records"]["detail"], "SystemExit")
            self.assertEqual(reg.quarantined["exit-view"]["reason"], "public_view")
            self.assertEqual(reg.quarantined["exit-view"]["detail"], "SystemExit")
            self.assertEqual(reg.quarantined["camel-report"]["reason"], "open_failed")
            self.assertEqual(reg.quarantined["camel-report"]["detail"], "scientific_clearance")
            self.assertEqual(reg.quarantined["camel-view"]["reason"], "public_view")
            self.assertEqual(reg.quarantined["camel-view"]["detail"], "ValueError")
            self.assertIn("able.grid", reg.modules)
            self.assertIn("keep.grid", reg.modules)

    def test_non_false_clearance_values_are_quarantined(self):
        def report_source(value):
            return (
                "class Adapter:\n"
                "    def open(self, config):\n"
                "        return {'scientific_clearance': False, 'scientificClearance': "
                + repr(value)
                + ", 'blockers': [], 'digests': {}}\n"
                "    def records(self, report):\n"
                "        return []\n"
                "    def read_anchors(self, layer_id, report):\n"
                "        return ()\n"
                "    def public_view(self, report):\n"
                "        return {'scientificClearance': False}\n"
            )

        def view_source(value):
            return (
                "class Adapter:\n"
                "    def open(self, config):\n"
                "        return {'scientific_clearance': False, 'blockers': [], 'digests': {}}\n"
                "    def records(self, report):\n"
                "        return []\n"
                "    def read_anchors(self, layer_id, report):\n"
                "        return ()\n"
                "    def public_view(self, report):\n"
                "        return {'scientificClearance': "
                + repr(value)
                + "}\n"
            )

        nested_report = '''
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "nested": {"scientificClearance": "true"}, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"scientificClearance": False}
'''
        nested_view = '''
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"scientificClearance": False, "inner": {"scientificClearance": 1}}
'''
        with TemporaryDirectory() as tmp:
            add(tmp, "keep", records=[layer_record("keep.grid")])
            for index, value in enumerate(("true", 1, 0, None)):
                add(tmp, f"report-{index}", report_source(value))
                add(tmp, f"view-{index}", view_source(value))
            add(tmp, "nested-report", nested_report)
            add(tmp, "nested-view", nested_view)
            add(tmp, "honest", records=[layer_record("honest.grid")])
            reg = Registry.discover(tmp)
            self.assertEqual(set(reg.active_adapters()), {"keep", "honest"})
            for index in range(4):
                self.assertEqual(reg.quarantined[f"report-{index}"]["reason"], "open_failed")
                self.assertEqual(reg.quarantined[f"report-{index}"]["detail"], "scientific_clearance")
                self.assertEqual(reg.quarantined[f"view-{index}"]["reason"], "public_view")
            self.assertEqual(reg.quarantined["nested-report"]["reason"], "open_failed")
            self.assertEqual(reg.quarantined["nested-view"]["reason"], "public_view")
            self.assertIs(reg.active_adapters()["honest"]["report"]["scientific_clearance"], False)
            self.assertIs(reg.active_adapters()["keep"]["view"]["scientificClearance"], False)

    def test_compact_clearance_keys_and_non_dict_views_are_quarantined(self):
        compact_report = '''
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "ScientificClearance": True, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"scientificClearance": False}
'''
        compact_view = '''
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return {"scientificclearance": True}
'''
        listed_view = '''
class Adapter:
    def open(self, config):
        return {"scientific_clearance": False, "blockers": [], "digests": {}}
    def records(self, report):
        return []
    def read_anchors(self, layer_id, report):
        return ()
    def public_view(self, report):
        return ["not", "a", "dict"]
'''
        with TemporaryDirectory() as tmp:
            add(tmp, "keep", records=[layer_record("keep.grid")])
            add(tmp, "compact-report", compact_report)
            add(tmp, "compact-view", compact_view)
            add(tmp, "listed-view", listed_view)
            reg = Registry.discover(tmp)
            self.assertEqual(set(reg.active_adapters()), {"keep"})
            self.assertEqual(reg.quarantined["compact-report"]["reason"], "open_failed")
            self.assertEqual(reg.quarantined["compact-report"]["detail"], "scientific_clearance")
            self.assertEqual(reg.quarantined["compact-view"]["reason"], "public_view")
            self.assertEqual(reg.quarantined["listed-view"]["reason"], "public_view")
            self.assertEqual(reg.quarantined["listed-view"]["detail"], "ValueError")
            self.assertIs(reg.active_adapters()["keep"]["view"]["scientificClearance"], False)
