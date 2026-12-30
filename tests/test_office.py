"""Validate the distributed office assets without LibreOffice, Qt or rsvg."""
import io
from pathlib import Path
import runpy
import struct
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from beryllium import office as registrar

ROOT = Path(__file__).resolve().parents[1]
OFFICE = ROOT / "office"
GEN = runpy.run_path(str(ROOT / "tools/office/generate.py"))
OR = "{http://openoffice.org/2001/registry}"
DRAW = "{urn:oasis:names:tc:opendocument:xmlns:drawing:1.0}"
MANIFEST = "{http://openoffice.org/2001/manifest}"
GROUPS = [group.split() for group in GEN["COMMANDS"]]


class OfficeAssets(unittest.TestCase):
    def setUp(self):
        self.oxt = ZipFile(OFFICE / "BerylliumIcons.oxt")
        self.addCleanup(self.oxt.close)

    def test_oxt_configuration(self):
        self.assertIsNone(self.oxt.testzip())
        info = ET.fromstring(self.oxt.read("description.xml"))
        self.assertEqual(info.find("{*}version").get("value"), registrar.VERSION)
        self.assertEqual(info.find("{*}identifier").get("value"), "org.minibota.beryllium.office")
        manifest = ET.fromstring(self.oxt.read("META-INF/manifest.xml"))
        self.assertEqual({e.get(MANIFEST + "full-path") for e in manifest}, {"paths.xcu", "colors.xcu"})
        for entry in manifest:
            self.assertEqual(entry.get(MANIFEST + "media-type"), "application/vnd.sun.star.configuration-data")
        paths = ET.fromstring(self.oxt.read("paths.xcu"))
        self.assertEqual({node.get(OR + "name"): node[0][0].get(OR + "name") for node in paths[0]},
                         {"Iconset": "%origin%/iconsets", "Palette": "%origin%/palettes"})
        data = self.oxt.read("colors.xcu")
        self.assertEqual(data, GEN["appearance"]().encode())
        schemes = ET.fromstring(data)
        self.assertEqual([s.get(OR + "name") for s in schemes[0][0]], ["BeNext Light", "BeNext Dark"])
        self.assertNotIn(b"CurrentColorScheme", data)
        self.assertNotIn(b"DocColor", data)
        for scheme in schemes[0][0]:
            variant = scheme.get(OR + "name").split()[-1]
            nodes = {e.get(OR + "name"): e for e in scheme}
            for key, token in (("WindowColor", "window"), ("WindowTextColor", "ink"), ("ActiveColor", "gold")):
                values = {e.get(OR + "name"): int(e[0].text) for e in nodes[key]}
                self.assertEqual(set(values), {"Light", "Dark", "Color"})
                self.assertEqual(set(values.values()), {int(GEN["colors"](variant)[token][1:], 16)})

    def test_shared_palettes(self):
        for variant in ("Light", "Dark"):
            file = OFFICE / f"Beryllium{variant}.soc"
            data = self.oxt.read("palettes/" + file.name)
            self.assertEqual(data, file.read_bytes())
            self.assertEqual(data, GEN["palette"](variant))
            table = ET.fromstring(data)
            self.assertEqual(table.tag, "{http://openoffice.org/2004/office}color-table")
            self.assertEqual(len({entry.attrib[DRAW + "name"] for entry in table}), 40)
            for entry in table:
                self.assertEqual(entry.tag, DRAW + "color")
                self.assertRegex(entry.attrib[DRAW + "color"], "^#[0-9a-f]{6}$")

    def check_png(self, data, size):
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack_from(">IIBB", data, 16), (size, size, 8, 6))

    def test_command_names_sizes_and_variants(self):
        commands = [command for group in GROUPS for command in group]
        self.assertEqual(len(commands), len(set(commands)))
        self.assertTrue({"save", "bold", "insertgraphic", "autosum", "sortascending",
                         "insertpage", "presentation", "presentationcurrentslide"} <= set(commands))
        paths = {16: "cmd/sc_", 24: "cmd/lc_", 32: "cmd/32/"}
        for variant in ("Light", "Dark"):
            base = OFFICE / "OpenOffice" / variant
            for size in (16, 26):
                directory = base / str(size)
                self.assertEqual({p.stem for p in directory.glob("*.png")}, {g[0] for g in GROUPS})
                for group in GROUPS:
                    self.check_png((directory / (group[0] + ".png")).read_bytes(), size)
            nested = self.oxt.read(f"iconsets/images_beryllium_{variant.lower()}.zip")
            with ZipFile(io.BytesIO(nested)) as icons:
                self.assertEqual(set(icons.namelist()), {p + c + ".png" for c in commands for p in paths.values()})
                for size, prefix in paths.items():
                    for group in GROUPS:
                        data = icons.read(prefix + group[0] + ".png")
                        self.check_png(data, size)
                        for alias in group[1:]:
                            self.assertEqual(data, icons.read(prefix + alias + ".png"))
                        if size == 16:
                            self.assertEqual(data, (base / "16" / (group[0] + ".png")).read_bytes())
        self.assertNotEqual(*[(OFFICE / "OpenOffice" / v / "16/save.png").read_bytes()
                              for v in ("Light", "Dark")])


if __name__ == "__main__":
    unittest.main()
