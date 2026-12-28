"""Names are resolved by plasma-pa and the notification applet, including RTL."""
from pathlib import Path
import configparser
import runpy
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


class StatusIcons(unittest.TestCase):
    def test_artwork_and_index(self):
        module = runpy.run_path(str(ROOT / "tools/status/generate.py"))
        expected = dict(module["files"]())
        self.assertEqual(set(expected), set((ROOT / "icons").glob("Beryllium*/status/*/*.svg")))
        for path, artwork in expected.items():
            self.assertEqual(path.read_text(encoding="utf-8"), artwork)
            self.assertIn("current-color-scheme", artwork)
            self.assertEqual(ElementTree.fromstring(artwork).attrib["viewBox"],"0 0 24 24")
        for theme in ("Beryllium", "BerylliumDark"):
            index = configparser.ConfigParser()
            index.read(ROOT / "icons" / theme / "index.theme")
            self.assertIn("status/symbolic", index["Icon Theme"]["Directories"].split(","))
            self.assertEqual(index["status/symbolic"]["Context"], "Status")

    def test_panel_sizes_and_rounded_ends(self):
        for theme in ("Beryllium", "BerylliumDark"):
            root = ROOT / "icons" / theme
            index = configparser.ConfigParser()
            index.read(root / "index.theme")
            tiers = {}
            covered = set()
            for tier, size in (("compact", 16), ("symbolic", 22)):
                section = index["status/" + tier]
                self.assertEqual(section.getint("Size"), size)
                sizes = set(range(section.getint("MinSize"), section.getint("MaxSize") + 1))
                self.assertTrue(covered.isdisjoint(sizes))
                covered.update(sizes)
                files = {f.stem: f for f in (root / "status" / tier).glob("*.svg")}
                tiers[tier] = files
                for path in files.values():
                    svg = ElementTree.parse(path).getroot()
                    self.assertEqual(svg.get("width"), str(size))
                    self.assertEqual(svg.get("height"), str(size))
                    group = svg.find("{http://www.w3.org/2000/svg}g")
                    self.assertEqual(group.get("stroke-linejoin"), "round")
                    self.assertEqual(group.get("stroke-linecap"), "round")
            self.assertEqual(set(range(8, 513)), covered)
            self.assertEqual(tiers["compact"].keys(), tiers["symbolic"].keys())
            for key in ("notification-inactive", "klipper-symbolic", "kdeconnect-tray", "camera-ready"):
                def width(tier):
                    root = ElementTree.parse(tiers[tier][key]).getroot()
                    return max(float(node.get("stroke-width", 0)) for node in root.iter())
                self.assertGreater(width("compact"), width("symbolic"))
                self.assertGreaterEqual(width("compact") * 16 / 24, 1.7)

    def test_plasma_names(self):
        for theme in ("Beryllium", "BerylliumDark"):
            d = ROOT / "icons" / theme / "status/symbolic"
            for name in ("notification-active", "notification-inactive", "notifications-disabled",
                         "audio-headphones", "audio-input-microphone"):
                self.assertTrue((d / (name+"-symbolic.svg")).is_file())
            for dev in ("audio-volume", "microphone-sensitivity"):
                for suffix in ("-symbolic", "-symbolic-rtl"):
                    levels = ["muted", "low", "medium", "high", "high-warning", "high-danger"]
                    shapes = {(d / f"{dev}-{level}{suffix}.svg").read_bytes() for level in levels}
                    self.assertEqual(len(shapes), len(levels))
