"""Check the KDE action theme without relying on an installed fallback."""
import configparser
from pathlib import Path
import runpy
import unittest
from xml.etree import ElementTree

try:
    import gi
    gi.require_version("Gtk", "3.0")
    gi.require_version("Gdk", "3.0")
    from gi.repository import Gdk, Gtk
except (ImportError, ValueError):
    Gtk = None

ROOT = Path(__file__).resolve().parents[1]
ACTIONS = runpy.run_path(str(ROOT / "tools/icons/actions.py"))


class ActionIcons(unittest.TestCase):
    def test_symbolic_window_controls_have_no_stroke_only_geometry(self):
        controls = ACTIONS["WINDOW_SYMBOLS"]
        self.assertEqual(set(controls), {f"window-{action}-symbolic" for action in
                                        ("close", "minimize", "maximize", "restore")})
        for path, svg in ACTIONS["files"]():
            if path.stem in controls:
                self.assertIn('fill="currentColor"', svg)
                self.assertNotIn('fill="none"', svg)
                self.assertNotIn('stroke="', svg)
                self.assertEqual((ROOT / "icons" / path).read_text(), svg)

    @unittest.skipUnless(Gtk, "Requires GTK 3 and PyGObject")
    def test_gtk_titlebar_alpha_masks_and_foreground(self):
        # Gtk.IconTheme.load_symbolic applies CSS that a generic SVG viewer misses.
        for variant in ("Beryllium", "BerylliumDark"):
            theme = Gtk.IconTheme.new()
            theme.set_search_path([str(ROOT / "icons")])
            theme.set_custom_theme(variant)
            for name in ACTIONS["WINDOW_SYMBOLS"]:
                for size in (16, 20, 24, 32):
                    with self.subTest(theme=variant, name=name, size=size):
                        icon = theme.lookup_icon(name, size, Gtk.IconLookupFlags.FORCE_SIZE)
                        self.assertEqual(Path(icon.get_filename()).stem, name)
                        pix, symbolic = icon.load_symbolic(Gdk.RGBA(.2, .6, .8, 1), None, None, None)
                        self.assertTrue(symbolic)
                        data = pix.get_pixels()
                        solid = {tuple(data[i:i+3]) for i in range(0, len(data), 4) if data[i+3] == 255}
                        self.assertEqual(solid, {(51, 153, 204)})
                        center = size // 2 * (pix.get_rowstride() + 4)
                        self.assertEqual(data[center+3] > 128, name == "window-close-symbolic")
                        self.assertLess(sum(data[3::4]), size * size * 255 * 0.40)

    def test_action_ids_and_direction(self):
        glyphs = ACTIONS["ACTIONS"]
        self.assertEqual(len(glyphs), len(set(glyphs.values())))
        names = {name: glyph for aliases, glyph in glyphs.items()
                 for name in ACTIONS["names"](aliases)}
        required = {
            "go-previous", "go-next", "go-up", "go-home", "view-list-icons",
            "view-list-details", "view-sort", "view-hidden", "application-menu",
            "edit-cut", "edit-copy", "edit-copy-path", "edit-paste", "edit-rename",
            "edit-find", "document-open", "document-properties", "user-trash",
            "system-run", "folder-new", "window-close", "window-pin", "configure",
            "media-playback-start", "media-playback-pause", "media-playback-stop",
            "format-text-code", "vcs-merge", "vcs-commit", "debug-step-into",
        }
        self.assertTrue(required <= names.keys())
        for name in required:
            self.assertEqual(names[name], names[name + "-symbolic"])
        for left, right in (("go-previous", "go-next"), ("go-first", "go-last"),
                            ("edit-undo", "edit-redo"), ("format-indent-less", "format-indent-more")):
            self.assertNotEqual(names[left], names[right])
            self.assertEqual(names[left + "-symbolic-rtl"], names[right])
            self.assertEqual(names[right + "-rtl"], names[left])

    def test_action_paths_and_foreground(self):
        files = list(ACTIONS["files"]())
        self.assertEqual(len(files), len(dict(files)))
        for theme, color in (("Beryllium", "#202630"), ("BerylliumDark", "#e7ecf2")):
            path = ROOT / "icons" / theme
            index = configparser.ConfigParser()
            index.read(path / "index.theme", encoding="utf-8")
            self.assertIn("actions/symbolic", index["Icon Theme"]["Directories"].split(","))
            self.assertEqual(index["actions/symbolic"]["Context"], "Actions")
            self.assertLessEqual(index["actions/symbolic"].getint("MinSize"), 16)
            self.assertGreaterEqual(index["actions/symbolic"].getint("MaxSize"), 32)
            expected = {p.name for p, _ in files if p.parts[0] == theme}
            self.assertEqual(expected, {p.name for p in (path / "actions/symbolic").glob("*.svg")})
            for filename in expected:
                svg = (path / "actions/symbolic" / filename).read_text(encoding="utf-8")
                root = ElementTree.fromstring(svg)
                self.assertEqual(root.attrib["viewBox"], "0 0 24 24")
                self.assertIn('id="current-color-scheme"', svg)
                self.assertIn('class="ColorScheme-Text"', svg)
                self.assertIn(color, svg)
                self.assertIn('currentColor', svg)
                self.assertNotIn("href=", svg)
                self.assertNotIn("<script", svg)


if __name__ == "__main__":
    unittest.main()
