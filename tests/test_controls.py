"""Check the distributed Plasma control atlases without a compositor or toolkit."""
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools/plasma"
STYLES = ROOT / "plasma/desktoptheme"


class ControlsTest(unittest.TestCase):
    def test_styles_reproduce_from_generator(self):
        with patch.object(sys, "path", [str(TOOLS), *sys.path]), tempfile.TemporaryDirectory() as work:
            generate = runpy.run_path(str(TOOLS / "generate.py"))
            build = generate["build_style"]
            with patch.dict(build.__globals__, ROOT=Path(work)):
                for variant in ("Light", "Dark"):
                    build(variant)
                    dest = STYLES / ("Beryllium" + variant)
                    generated = Path(work) / dest.relative_to(ROOT)
                    for file in generated.rglob("*"):
                        if file.is_file():
                            self.assertEqual(file.read_bytes(), (dest / file.relative_to(generated)).read_bytes())
                    metadata = json.loads((dest / "metadata.json").read_text())
                    self.assertEqual(metadata["KPlugin"]["Version"], "1.1.0")

    def test_unique_svg_ids_and_local_references(self):
        for path in STYLES.rglob("*.svg"):
            with self.subTest(path=path):
                svg = ElementTree.parse(path)
                ids = [e.get("id") for e in svg.iter() if e.get("id")]
                self.assertEqual(len(ids), len(set(ids)))
                for element in svg.iter():
                    fill = element.get("fill", "")
                    if fill.startswith("url("):
                        self.assertTrue(fill.startswith("url(#") and fill.endswith(")"))
                        self.assertIn(fill[5:-1], ids)

    def test_legacy_and_current_menu_paths(self):
        for variant in ("Light", "Dark"):
            theme = STYLES / ("Beryllium" + variant)
            for path in ("widgets/background.svg", "solid/widgets/tooltip.svg"):
                svg = ElementTree.parse(theme / path)
                for prefix in ("", "shadow-", "mask-"):
                    for tile in ("center", "top", "bottom", "left", "right", "topleft",
                                 "topright", "bottomleft", "bottomright"):
                        self.assertIsNotNone(svg.find(f".//*[@id='{prefix}{tile}']"))
            self.assertEqual((theme / "solid/dialogs/background.svg").read_bytes(),
                             (theme / "dialogs/background.svg").read_bytes())


if __name__ == "__main__":
    unittest.main()
