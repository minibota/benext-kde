"""Checks for the public site and the release manifest, with no network calls."""
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re
import runpy
import tempfile
import unittest
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
VERSION = re.search(r"project\(BeNext VERSION (\S+)", (ROOT / "CMakeLists.txt").read_text())[1]
CHECKS = runpy.run_path(str(ROOT / "tools/release/checksums.py"))
SITE = runpy.run_path(str(ROOT / "site/build.py"))
STORE_PROFILE = "https://store.kde.org/u/minibota1"
STORE_FILES = {
    "https://store.kde.org/p/2386116/": "BeNextLight.tar.gz",
    "https://store.kde.org/p/2386117/": "BeNextDark.tar.gz",
    "https://store.kde.org/p/2386119/": "BeNextIconsLight.tar.gz",
    "https://store.kde.org/p/2386120/": "BeNextIconsDark.tar.gz",
    "https://store.kde.org/p/2386115/": "BeNextLight.colors",
    "https://store.kde.org/p/2386118/": "BeNextDark.colors",
    "https://store.kde.org/p/2386121/": "BeNextCursors.tar.gz",
    "https://store.kde.org/p/2386122/": "BeNextPulse.plasmoid",
    "https://store.kde.org/p/2386123/": "BeNextWorkspaces.plasmoid",
    "https://store.kde.org/p/2386124/": "BeNextArrange.kwinscript",
}
STORE_URLS = set(STORE_FILES) | {STORE_PROFILE}


class PageLinks(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.refs = set()
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.refs.update(value for key, value in attrs if key in ("href", "src") and value)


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
        SITE["build"](self.output)
        repo = SITE["REPO"]
        page = (self.output / "index.html").read_text()
        self.assertNotRegex(page, r"@[A-Z]+@")
        self.assertIn("python3 BeNext.pyz", page)
        self.assertIn(repo + "/releases/latest/download/BeNext.pyz", page)
        self.assertIn(VERSION, page)
        for ref in PageLinks(page).refs:
            url = urlparse(ref)
            if url.scheme or url.netloc:
                self.assertTrue(ref == repo or ref.startswith(repo + "/") or ref in STORE_URLS, ref)
            elif url.path:
                self.assertTrue((self.output / url.path).exists(), ref)
        for mode in ("Light", "Dark"):
            for view in ("apps", "desktop", "login"):
                self.assertTrue((self.output / f"assets/{view}-{mode}.png").is_file())
        self.assertTrue((self.output / "icons.html").is_file())
        for path in self.output.rglob("*"):
            if path.is_file():
                self.assertIn(path.suffix, (".html", ".js", ".css", ".png", ".svg"))

    def test_store_listings_and_downloads(self):
        components = {name for name in CHECKS["package_names"](VERSION)
                      if not name.endswith((".deb", ".rpm"))}
        self.assertEqual(set(STORE_FILES.values()), components)
        SITE["build"](self.output)
        prefix = SITE["REPO"] + "/releases/latest/download/"
        for path in (self.output / "index.html", ROOT / "README.md", ROOT / "docs/STORE.md",
                     ROOT / "tools/store/README.md"):
            with self.subTest(path=path):
                text = path.read_text()
                refs = PageLinks(text).refs
                if path.suffix == ".md":
                    refs.update(re.findall(r"\]\((https?://[^\s)]+)", text))
                self.assertEqual({ref for ref in refs if urlparse(ref).hostname == "store.kde.org"},
                                 STORE_URLS)
                if path.name == "STORE.md":
                    rows = text.splitlines()
                    for url, name in STORE_FILES.items():
                        self.assertTrue(any(url in row and name in row for row in rows), name)
                else:
                    downloads = {ref.removeprefix(prefix) for ref in refs if ref.startswith(prefix)}
                    self.assertEqual(downloads - {"BeNext.pyz", "SHA256SUMS", "PACKAGES.sha256"},
                                     components)
