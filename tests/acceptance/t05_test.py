"""T05. Keyboard, names, print and catalog hooks that keep the inquiry readable."""
import unittest
from pathlib import Path

ROOT = Path("apps/web")


class InquirySurface(unittest.TestCase):
    def test_observatory_keeps_keyboard_print_and_catalog_hooks(self):
        html = (ROOT / "index.html").read_text()
        css = (ROOT / "atlas.css").read_text()
        js = (ROOT / "atlas.js").read_text()
        self.assertIn('class="skip"', html)
        self.assertIn('id="adapterTabs"', html)
        self.assertIn('role="tablist"', html)
        self.assertIn('id="catalog"', html)
        self.assertIn('id="quarantine"', html)
        self.assertIn('href="contributions/"', html)
        self.assertIn("canvas id=\"mapA\" tabindex=\"0\"", html)
        self.assertIn("@media print", css)
        self.assertIn("A4 landscape", css)
        self.assertIn("#catalog", css)
        self.assertIn("max-width:767px", css.replace(" ", ""))
        self.assertIn("atlas.catalog", js)
        self.assertIn("atlas.adapters", js)
        self.assertIn("scientific clearance not granted", js)
        self.assertIn("The GFM adapter is missing", js)
        self.assertIn("The GFM adapter is quarantined", js)
        self.assertNotIn("Reason: '+esc(b.reason)", js)
        self.assertNotIn(
            "<p>A missing adapter is not a dry reading and is not a flood measurement.</p>",
            js,
        )
        self.assertIn("adapter_missing", js)
        self.assertIn("writeHash", js)
        self.assertIn("Licence or notice", js)
        self.assertIn('aria-controls="adapterView"', js)
        self.assertIn("input:not([type=radio]):not([type=checkbox])", css.replace(" ", ""))
        self.assertIn(".skip", css)
        self.assertNotIn("The GFM adapter is missing or quarantined.", js)
        self.assertNotIn("<h3>Quarantined adapters</h3>'+$('quarantine')", js)

    def test_guide_and_walkthrough_stay_desk_only(self):
        guide = (ROOT / "guide.html").read_text()
        walk = (ROOT / "contributions" / "index.html").read_text()
        script = (ROOT / "contributions" / "walkthrough.js").read_text()
        notice = "Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025"
        self.assertIn(notice, guide)
        self.assertIn(notice, walk)
        self.assertIn("9,867,037", guide)
        self.assertIn("17,662,801", guide)
        self.assertIn("291,551", guide)
        self.assertIn("753,495 / 2,151,758", guide)
        self.assertIn("pipeline.publish.demo", walk)
        self.assertIn("scientific_clearance: false", walk)
        self.assertIn("desk-only", walk)
        self.assertIn("<code>version</code>", walk)
        self.assertIn("<code>capabilities</code>", walk)
        self.assertIn("<code>needs</code>", walk)
        self.assertIn('id="draft" tabindex="-1"', walk)
        self.assertIn('id="previewOut" hidden aria-live="polite"', walk)
        self.assertNotIn("fetch(", script)
        self.assertNotIn("XMLHttpRequest", script)
        self.assertNotIn("localStorage", script)
        self.assertIn("aria-live", walk)
        self.assertIn("Consent is not given", script)
