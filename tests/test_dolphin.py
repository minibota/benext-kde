"""Names used by Dolphin 25.04, KIO 6.13 and the VCS/Nextcloud overlays."""
import configparser
from pathlib import Path
import runpy
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
ACTIONS = runpy.run_path(str(ROOT / "tools/icons/actions.py"))
DOLPHIN = runpy.run_path(str(ROOT / "tools/icons/dolphin.py"))


class DolphinIcons(unittest.TestCase):
    def test_views_selection_and_split_direction(self):
        actions = {name: glyph for aliases, glyph in ACTIONS["ACTIONS"].items()
                   for name in ACTIONS["names"](aliases)}
        required = {
            "view-choose", "view-group", "view-left-close", "view-right-close",
            "swap-panels", "folder-add", "view-calendar-week", "edit-move",
            "edit-select", "edit-select-all", "edit-select-none", "edit-select-invert",
            "edit-select-by-mask", "checkmark-partial", "vcs-commit", "vcs-merge",
            "vcs-diff", "vcs-push", "vcs-pull", "vcs-branch",
        }
        for name in required:
            self.assertEqual(actions[name], actions[name + "-symbolic"])
        self.assertNotEqual(actions["view-left-close"], actions["view-right-close"])
        self.assertEqual(actions["view-left-close-symbolic-rtl"], actions["view-right-close"])
        self.assertEqual(actions["view-right-close-rtl"], actions["view-left-close"])

    def test_folders_and_catalog(self):
        families = [DOLPHIN[k] for k in ("FOLDERS", "EMBLEMS", "ACTIONS")]
        names = [name for family in families for group in family for name in group.split()]
        self.assertEqual(len(names), len(set(names)))
        first = {group.split()[0] for family in families for group in family}
        self.assertEqual(first, set(DOLPHIN["LABELS"]))
        self.assertTrue(all(DOLPHIN["LABELS"].values()))
        folders = {name: shape for group, (_, shape) in DOLPHIN["FOLDERS"].items()
                   for name in group.split()}
        required = {"folder-stash", "folder-saved-search-symbolic", "folder-temp",
                    "folder-red", "folder-nextcloud", "folder-archive", "folder-database"}
        self.assertTrue(required <= folders.keys(), required - folders.keys())
        self.assertEqual(len(set(folders.values())), len(DOLPHIN["FOLDERS"]))
        self.assertEqual(folders["folder-saved-search"], folders["folder-saved-search-symbolic"])

    def test_overlays(self):
        required = {"emblem-locked", "emblem-symbolic-link", "emblem-important", "emblem-shared",
                    "emblem-readonly", "emblem-warning", "emblem-added", "emblem-remove",
                    "vcs-normal", "vcs-added", "vcs-removed", "vcs-conflicting",
                    "vcs-locally-modified", "vcs-locally-modified-unstaged", "vcs-update-required"}
        files = list(DOLPHIN["files"]())
        self.assertEqual(len(files), len(dict(files)))
        for theme in ("Beryllium", "BerylliumDark"):
            directory = Path(theme) / "emblems/scalable"
            icons = {path.stem: data for path, data in files if path.parent == directory}
            index = configparser.ConfigParser()
            index.read(ROOT / "icons" / theme / "index.theme", encoding="utf-8")
            self.assertIn("emblems/scalable", index["Icon Theme"]["Directories"].split(","))
            entry = index["emblems/scalable"]
            self.assertEqual(entry["Context"], "Emblems")
            self.assertLessEqual(entry.getint("MinSize"), 8)
            self.assertGreaterEqual(entry.getint("MaxSize"), 64)
            self.assertEqual(set(icons), {p.stem for p in (ROOT / "icons" / directory).glob("*.svg")})
            self.assertTrue(required <= icons.keys(), required - icons.keys())
            self.assertEqual(len(set(icons.values())), len(DOLPHIN["EMBLEMS"]))
            for group in DOLPHIN["EMBLEMS"]:
                self.assertEqual(len({icons[name] for name in group.split()}), 1)
            for svg in set(icons.values()):
                root = ElementTree.fromstring(svg)
                self.assertEqual(root.get("viewBox"), "0 0 24 24")
                self.assertEqual(root[0].get("stroke-linejoin"), "round")
                self.assertEqual(root[0].get("stroke-linecap"), "round")
                self.assertEqual(root[0][0].get("stroke"), "#ffffff")
                self.assertGreaterEqual(float(root[0][0].get("stroke-width")), 1.5)
                self.assertNotIn("href=", svg)
                self.assertNotIn("<script", svg)


if __name__ == "__main__":
    unittest.main()
