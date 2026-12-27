"""Check both icon themes without requiring a graphical session or an SVG editor."""
import configparser
from pathlib import Path
import re
import runpy
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
ICONS = ROOT / "icons"


class IconTest(unittest.TestCase):
    def test_build_reproduces_distributed_files(self):
        module = runpy.run_path(str(ROOT / "tools/icons/generate.py"))
        generated = list(module["files"]())
        self.assertEqual(len(generated), len(dict(generated)))
        for path, contents in generated:
            self.assertEqual((ICONS / path).read_bytes(), contents.encode("utf-8"), str(path))

    def test_places_are_covered_at_every_size(self):
        required = {
            "folder", "folder-open", "user-home", "user-desktop", "folder-desktop",
            "folder-documents", "folder-download", "folder-downloads", "folder-pictures",
            "folder-music", "folder-publicshare", "folder-templates", "folder-videos",
            "folder-development", "folder-projects",
        }
        for name, parent in [("Beryllium", "breeze"), ("BerylliumDark", "breeze-dark")]:
            theme = ICONS / name
            index = configparser.ConfigParser()
            index.read(theme / "index.theme", encoding="utf-8")
            metadata = index["Icon Theme"]
            parents = metadata["Inherits"].split(",")
            self.assertEqual(parents[0], parent)
            self.assertEqual(parents[-1], "hicolor")
            self.assertTrue(metadata.getboolean("FollowsColorScheme"))
            sizes = set()
            for subdir in metadata["Directories"].split(","):
                entry = index[subdir]
                self.assertEqual(entry["Context"], "Places")
                self.assertEqual(entry["Type"], "Scalable")
                sizes.update(range(int(entry["MinSize"]), int(entry["MaxSize"]) + 1))
                names = {p.stem for p in (theme / subdir).glob("*.svg")}
                self.assertTrue(required <= names, required - names)
                self.assertIn(metadata["Example"], names)
            self.assertTrue(set(range(16, 257)) <= sizes)

    def test_svg_is_standalone(self):
        for path in ICONS.glob("Beryllium*/places/*/*.svg"):
            with self.subTest(path=path):
                data = path.read_text(encoding="utf-8")
                svg = ElementTree.fromstring(data)
                self.assertEqual(svg.tag, "{http://www.w3.org/2000/svg}svg")
                self.assertNotIn("href=", data)
                self.assertNotIn("<script", data)
                self.assertNotIn("$", data)
                ids = {e.attrib["id"] for e in svg.iter() if "id" in e.attrib}
                refs = set(re.findall(r"url\(#([^)]+)\)", data))
                self.assertTrue(refs <= ids)
                if path.parent.name == "symbolic":
                    self.assertIn("current-color-scheme", ids)
                    self.assertIn("currentColor", data)
                else:
                    self.assertIn("cover", refs)


if __name__ == "__main__":
    unittest.main()
