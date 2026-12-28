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
        self.assertEqual(set(expected), set((ROOT / "icons").glob("Beryllium*/status/symbolic/*.svg")))
        for path, artwork in expected.items():
            self.assertEqual(path.read_text(encoding="utf-8"), artwork)
            self.assertIn("current-color-scheme", artwork)
            self.assertEqual(ElementTree.fromstring(artwork).attrib["viewBox"],"0 0 24 24")
        for theme in ("Beryllium", "BerylliumDark"):
            index = configparser.ConfigParser()
            index.read(ROOT / "icons" / theme / "index.theme")
            self.assertIn("status/symbolic", index["Icon Theme"]["Directories"].split(","))
            self.assertEqual(index["status/symbolic"]["Context"], "Status")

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
