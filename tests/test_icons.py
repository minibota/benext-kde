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
                if entry["Context"] != "Places":
                    continue
                self.assertEqual(entry["Type"], "Scalable")
                sizes.update(range(int(entry["MinSize"]), int(entry["MaxSize"]) + 1))
                names = {p.stem for p in (theme / subdir).glob("*.svg")}
                self.assertTrue(required <= names, required - names)
                self.assertIn(metadata["Example"], names)
            self.assertTrue(set(range(16, 257)) <= sizes)

    def test_application_aliases_and_size_ranges(self):
        apps = runpy.run_path(str(ROOT / "tools/icons/generate.py"))["APPLICATIONS"]
        names = {name for aliases in apps for name in aliases.split()}
        required = {"org.kde.dolphin", "konsole", "org.kde.kate", "org.kde.discover",
                    "org.mozilla.firefox", "com.google.Chrome", "google-chat", "org.videolan.VLC",
                    "microsoft-edge", "chatgpt", "brave-browser", "obsidian", "vivaldi", "opera",
                    "jetbrains-idea", "jetbrains-clion", "jetbrains-datagrip", "jetbrains-toolbox",
                    "systemsettings", "org.kde.plasma-systemmonitor", "org.telegram.desktop"}
        self.assertTrue(required <= names)
        launchers = {name: draw for aliases, draw in apps.items() for name in aliases.split()}
        for component in ("writer", "calc", "impress", "base", "draw", "math", "startcenter"):
            self.assertIs(launchers["openoffice4-" + component], launchers["openoffice-" + component])
            self.assertIsNot(launchers["openoffice4-" + component], launchers["libreoffice-" + component])
        for theme in ("Beryllium", "BerylliumDark"):
            root = ICONS / theme
            index = configparser.ConfigParser()
            index.read(root / "index.theme", encoding="utf-8")
            sizes = set()
            for subdir in index["Icon Theme"]["Directories"].split(","):
                entry = index[subdir]
                if entry["Context"] != "Applications":
                    continue
                self.assertEqual(entry["Type"], "Scalable")
                self.assertEqual(names, {p.stem for p in (root / subdir).glob("*.svg")})
                covered = set(range(int(entry["MinSize"]), int(entry["MaxSize"]) + 1))
                self.assertFalse(sizes.intersection(covered))
                sizes.update(covered)
                unique = set()
                for aliases in apps:
                    icons = {(root / subdir / (name + ".svg")).read_bytes()
                             for name in aliases.split()}
                    self.assertEqual(len(icons), 1)
                    unique.update(icons)
                self.assertEqual(len(unique), len(apps))
            self.assertTrue(set(range(8, 513)) <= sizes)

    def test_svg_is_standalone(self):
        paths = (list(ICONS.glob("Beryllium*/places/*/*.svg"))
                 + list(ICONS.glob("Beryllium*/apps/*/*.svg")))
        for path in paths:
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
                if path.parent.parent.name == "apps":
                    self.assertEqual(svg.get("viewBox"), "0 0 96 96")
                    self.assertEqual(svg.get("width"), "24" if path.parent.name == "compact" else "96")
                    self.assertTrue(refs)
                elif path.parent.name == "symbolic":
                    self.assertIn("current-color-scheme", ids)
                    self.assertIn("currentColor", data)
                else:
                    self.assertIn("cover", refs)


if __name__ == "__main__":
    unittest.main()
