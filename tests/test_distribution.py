"""Checks for the public site and the release manifest, with no network calls."""
import hashlib
from pathlib import Path
import re
import runpy
import tempfile
import unittest
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
VERSION = re.search(r"project\(BeNext VERSION (\S+)", (ROOT / "CMakeLists.txt").read_text())[1]
CHECKS = runpy.run_path(str(ROOT / "tools/release/checksums.py"))


class Distribution(unittest.TestCase):
    def setUp(self):
        self.output = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def test_release_file_set_and_checksums(self):
        files = CHECKS["package_names"](VERSION)
        self.assertEqual(len(set(files)), 12)
        installer = self.output / "BeNext.pyz"
        installer.write_bytes(b"fixture")
        sums = self.output / "SHA256SUMS"
        original = hashlib.sha256(installer.read_bytes()).hexdigest() + "  BeNext.pyz\n"
        sums.write_text(original)
        for file in files:
            (self.output / file).write_text(file)
        extra = self.output / "extra"
        extra.touch()
        with self.assertRaisesRegex(ValueError, "unexpected"):
            CHECKS["prepare"](self.output, VERSION)
        extra.unlink()
        (self.output / files[0]).unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            CHECKS["prepare"](self.output, VERSION)
        (self.output / files[0]).write_text(files[0])
        sums.write_text("invalid")
        with self.assertRaisesRegex(ValueError, "mismatch"):
            CHECKS["prepare"](self.output, VERSION)
        sums.write_text(original)
        CHECKS["prepare"](self.output, VERSION)
        self.assertEqual(sums.read_text(), original)
        self.assertEqual((self.output / "PACKAGES.sha256").read_text().splitlines(),
                         [hashlib.sha256(file.encode()).hexdigest() + "  " + file for file in files])

    def test_site_contains_only_public_assets(self):
        site = runpy.run_path(str(ROOT / "site/build.py"))
        site["build"](self.output)
        page = (self.output / "index.html").read_text()
        self.assertNotRegex(page, r"@[A-Z]+@")
        self.assertIn("python3 BeNext.pyz", page)
        self.assertIn(site["REPO"] + "/releases/latest/download/BeNext.pyz", page)
        self.assertIn(VERSION, page)
        for ref in re.findall(r'(?:href|src)="([^"]+)"', page):
            url = urlparse(ref)
            if url.scheme:
                self.assertTrue(ref.startswith(site["REPO"]), ref)
            elif url.path:
                self.assertTrue((self.output / url.path).exists(), ref)
        for mode in ("Light", "Dark"):
            for view in ("apps", "desktop", "login"):
                self.assertTrue((self.output / f"assets/{view}-{mode}.png").is_file())
        self.assertTrue((self.output / "icons.html").is_file())
        for path in self.output.rglob("*"):
            if path.is_file():
                self.assertIn(path.suffix, (".html", ".js", ".css", ".png", ".svg"))
