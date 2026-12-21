import hashlib
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from company_brain_builder.cli import load, main, validate
from company_brain_builder.package import assemble

SOURCE = Path(__file__).resolve().parents[1] / "examples/volt.json"


class ExportTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "export"
        self.data = load(SOURCE)

    def test_layout_and_offline_files(self):
        self.assertEqual(main(["build", str(SOURCE), "--out", str(self.out)]), 0)
        self.assertEqual({p.name for p in self.out.iterdir()}, {"AI", "Assets", "Branding", "Data", "Research", "COMPANY_BRAIN.md", "COMPANY_BRAIN.pdf"})
        pdf = (self.out / "COMPANY_BRAIN.pdf").read_bytes()
        self.assertTrue(pdf.startswith(b"%PDF-"))
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", pdf)), 12)
        md = (self.out / "COMPANY_BRAIN.md").read_text(encoding="utf-8")
        snapshot = json.loads(md.split("~~~~json\n")[1].split("\n~~~~")[0])
        self.assertEqual(snapshot["facts"], self.data["facts"])
        self.assertEqual(validate(snapshot, self.out), [])
        self.assertEqual(validate(load(self.out / "Data/company_brain.json"), self.out / "Data"), [])
        manifest = load(self.out / "Data/manifest.json")["files"]
        self.assertIn("COMPANY_BRAIN.pdf", manifest)
        for name, h in manifest.items():
            self.assertEqual(hashlib.sha256((self.out / name).read_bytes()).hexdigest()[:16], h)
        for src in re.findall(r'<img src="([^"]+)"', (self.out / "Branding/brandbook.html").read_text(encoding="utf-8")):
            self.assertTrue((self.out / "Branding" / src).is_file())

    def test_rebuild_and_manual_changes(self):
        assemble(self.data, SOURCE.parent, self.out)
        assemble(self.data, SOURCE.parent, self.out, svg_only=True)
        self.assertFalse((self.out / "Branding/brand_guidelines.png").exists())
        local = self.out / "COMPANY_BRAIN.md"
        local.write_text("manual edit")
        with self.assertRaises(ValueError):
            assemble(self.data, SOURCE.parent, self.out)
        self.assertEqual(local.read_text(), "manual edit")

    def test_legacy(self):
        self.assertEqual(main(["build", str(SOURCE), "--out", str(self.out), "--flat", "--svg-only"]), 0)
        self.assertTrue((self.out / "START.md").exists())
        self.assertFalse((self.out / "COMPANY_BRAIN.pdf").exists())

    def test_no_approved_images(self):
        for a in self.data["brand"]["assets"]:
            a["permission"] = "REFERENCE_ONLY"
        assemble(self.data, SOURCE.parent, self.out, svg_only=True)
        self.assertNotIn(b"/Subtype /Image", (self.out / "COMPANY_BRAIN.pdf").read_bytes())
