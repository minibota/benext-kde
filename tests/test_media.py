"""Static checks for storage devices, peripherals and MIME type artwork."""
import configparser
from pathlib import Path
import re
from runpy import run_path
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
MEDIA = run_path(str(ROOT / "tools/icons/media.py"))
FAMILIES = (("devices", "Devices"), ("mimetypes", "MimeTypes"))


class MediaIconsTest(unittest.TestCase):
    def test_office_documents(self):
        types = {name: draw for group, draw in MEDIA["MIMETYPES"].items() for name in group.split()}
        formats = {"text": "ODT", "spreadsheet": "ODS", "presentation": "ODP",
                   "graphics": "ODG", "database": "ODB", "formula": "ODF"}
        for suffix, extension in formats.items():
            name = "application-vnd.oasis.opendocument." + suffix
            self.assertEqual(types[name].keywords["label"], extension)
            if suffix in {"text", "spreadsheet", "presentation", "graphics"}:
                self.assertIs(types[name], types[name + "-flat-xml"])
        self.assertEqual(types["application-vnd.openofficeorg.extension"].keywords["label"], "OXT")
        self.assertIsNot(types["x-office-drawing"], types["image-svg+xml"])
        self.assertIsNot(types["x-office-database"], types["application-vnd.sqlite3"])

    def test_device_and_mime_lookup(self):
        names = {family: {name for aliases in MEDIA[family.upper()] for name in aliases.split()}
                 for family, _ in FAMILIES}
        self.assertTrue({"drive-harddisk", "drive-harddisk-encrypted", "drive-removable-media-usb",
                         "media-flash-sd-mmc", "video-display", "computer-laptop", "smartphone",
                         "printer", "input-keyboard", "input-mouse", "audio-speakers",
                         "media-optical", "camera-web"} <= names["devices"])
        self.assertTrue({"application-pdf", "application-vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                         "image-svg+xml", "text-x-c++src", "text-x-java", "text-x-go", "text-x-python",
                         "application-json", "application-sql", "application-geo+json", "text-csv",
                         "text-markdown", "image-jpeg", "audio-mpeg", "video-mp4", "application-zip",
                         "application-x-rpm"} <= names["mimetypes"])
        for theme in ("Beryllium", "BerylliumDark"):
            root = ROOT / "icons" / theme
            metadata = configparser.ConfigParser()
            metadata.read(root / "index.theme", encoding="utf-8")
            registered = metadata["Icon Theme"]["Directories"].split(",")
            for family, context in FAMILIES:
                for tier, lower, upper in (("compact", 8, 24), ("scalable", 25, 512)):
                    subdir = f"{family}/{tier}"
                    self.assertIn(subdir, registered)
                    entry = metadata[subdir]
                    self.assertEqual(entry["Context"], context)
                    self.assertEqual(entry["Type"], "Scalable")
                    self.assertEqual((entry.getint("MinSize"), entry.getint("MaxSize")), (lower, upper))
                    self.assertEqual(names[family], {f.stem for f in (root / subdir).glob("*.svg")})

    def test_aliases_and_artwork(self):
        generated = list(MEDIA["files"]())
        self.assertEqual(len(generated), len(dict(generated)))
        for theme in ("Beryllium", "BerylliumDark"):
            for family, _ in FAMILIES:
                for tier in ("compact", "scalable"):
                    root = ROOT / "icons" / theme / family / tier
                    unique = set()
                    for group in MEDIA[family.upper()]:
                        icons = {(root / (name + ".svg")).read_text(encoding="utf-8")
                                 for name in group.split()}
                        self.assertEqual(len(icons), 1, group)
                        svg = icons.pop()
                        self.assertNotIn(svg, unique, group)
                        unique.add(svg)
                        drawing = ElementTree.fromstring(svg)
                        self.assertEqual(drawing.get("viewBox"), "0 0 96 96")
                        self.assertEqual(drawing.get("width"), "24" if tier == "compact" else "96")
                        self.assertNotRegex(svg, r"href=|<script|<text|<image|<foreignObject")
                        defs = {e.attrib["id"] for e in drawing.iter() if "id" in e.attrib}
                        references = set(re.findall(r"url\(#([^)]+)\)", svg))
                        self.assertTrue(references and references <= defs)


if __name__ == "__main__":
    unittest.main()
