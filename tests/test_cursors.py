"""Validate committed KDE SVG metadata and Xcursor images, without a display."""
import configparser
import ctypes
import ctypes.util
import json
from pathlib import Path
import struct
import unittest
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1] / "cursors/BerylliumCursors"
XCUR = ROOT / "cursors"
SVG = ROOT / "cursors_scalable"
SIZES = (16, 20, 24, 28, 32, 36, 40, 48, 64, 72, 96)


class CursorTest(unittest.TestCase):
    def test_theme_and_aliases(self):
        theme = configparser.ConfigParser()
        theme.read(ROOT / "index.theme")
        self.assertEqual(theme["Icon Theme"]["Inherits"], "breeze_cursors")
        canonical = {f.name for f in XCUR.iterdir()}
        self.assertEqual(canonical, {d.name for d in SVG.iterdir()})
        aliases = json.loads((ROOT / "aliases.json").read_text())
        self.assertFalse(canonical.intersection(aliases))
        self.assertTrue(set(aliases.values()) <= canonical)
        for name in canonical.union(aliases):
            self.assertRegex(name, r"^[A-Za-z0-9_-]+$")
        self.assertTrue({"left_ptr", "default", "xterm", "hand2", "dnd-copy", "fleur", "watch",
                         "wait", "progress", "pointer", "text", "nwse-resize", "zoom-in"}
                        <= canonical.union(aliases))

    def test_all_frames_and_hotspots(self):
        for path in XCUR.iterdir():
            with self.subTest(cursor=path.name):
                directory = SVG / path.name
                meta = json.loads((directory / "metadata.json").read_text())
                self.assertEqual(len(meta), 8 if path.name in ("wait", "progress") else 1)
                self.assertEqual({f["filename"] for f in meta}, {f.name for f in directory.glob("*.svg")})
                for frame in meta:
                    src = ElementTree.parse(directory / frame["filename"]).getroot()
                    self.assertEqual(src.get("viewBox"), "0 0 24 24")
                    self.assertEqual(frame["nominal_size"], 24)
                    self.assertEqual(frame.get("delay", 0), 90 if len(meta) > 1 else 0)

                data = path.read_bytes()
                count = len(meta) * len(SIZES)
                self.assertEqual(struct.unpack_from("<4sIII", data), (b"Xcur", 16, 65536, count))
                end = 16 + 12 * count
                for i, size in enumerate(SIZES):
                    images = set()
                    for j, frame in enumerate(meta):
                        offset = 16 + 12 * (i * len(meta) + j)
                        toc = struct.unpack_from("<III", data, offset)
                        self.assertEqual(toc, (0xfffd0002, size, end))
                        x, y = ((frame[key] * size + 12) // 24 for key in ("hotspot_x", "hotspot_y"))
                        self.assertTrue(0 <= x < size and 0 <= y < size)
                        img = struct.unpack_from("<9I", data, end)
                        self.assertEqual(img, (36, toc[0], size, 1, size, size, x, y, frame.get("delay", 0)))
                        end += 36 + size * size * 4
                        pixels = data[end - size * size * 4:end]
                        self.assertIn(255, pixels[3::4])
                        self.assertIn(0, pixels[3::4])
                        images.add(pixels)
                    self.assertEqual(len(images), len(meta))
                self.assertEqual(end, len(data))

    @unittest.skipUnless(ctypes.util.find_library("Xcursor"), "libXcursor unavailable")
    def test_native_loader(self):
        lib = ctypes.CDLL(ctypes.util.find_library("Xcursor"))
        load = lib.XcursorFilenameLoadAllImages
        load.argtypes = [ctypes.c_char_p]
        load.restype = ctypes.c_void_p
        lib.XcursorImagesDestroy.argtypes = [ctypes.c_void_p]
        lib.XcursorImagesDestroy.restype = None
        for path in XCUR.iterdir():
            images = load(bytes(path))
            self.assertTrue(images, path.name)
            lib.XcursorImagesDestroy(images)


if __name__ == "__main__":
    unittest.main()
