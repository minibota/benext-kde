"""The offline catalog covers exactly the two packaged variants, including aliases."""
import json
from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Catalog(unittest.TestCase):
    def test_self_contained_catalog_matches_theme(self):
        module = runpy.run_path(str(ROOT / "tools/icons/catalog.py"))
        html = module["generate"]()
        entries = json.loads(html.partition('id="icons">')[2].partition('</script>')[0])
        self.assertNotIn("__ICON_DATA__", html)
        self.assertNotIn("<script src=", html)
        self.assertEqual(len(entries), 945)
        for category, count in (("emblems", 25), ("tray", 79), ("network", 153), ("power", 108), ("settings", 67)):
            self.assertEqual(len([row for row in entries if row["family"] == category]), count)
        aliases = [alias for row in entries for alias in row["names"]]
        self.assertEqual(len(aliases), len(set(aliases)))
        for mode, directory in (("Light", "Beryllium"), ("Dark", "BerylliumDark")):
            root = ROOT / "icons" / directory
            self.assertEqual(set(aliases), {p.stem for p in root.glob("*/*/*.svg")})
            for row in entries:
                group, name = row["group"], row["names"][0]
                self.assertTrue(row["label"])
                self.assertCountEqual(row[mode], [
                    p.read_text(encoding="utf-8").strip() for p in (root / group).glob("*/" + name + ".svg")
                ])
