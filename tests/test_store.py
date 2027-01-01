"""Check the downloadable packages without changing a running desktop."""
import configparser
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
PACKAGES = {
    "BeNextLight.tar.gz": ("Plasma/Theme", "plasma/desktoptheme/BeNextLight"),
    "BeNextDark.tar.gz": ("Plasma/Theme", "plasma/desktoptheme/BeNextDark"),
    "BeNextPulse.plasmoid": ("Plasma/Applet", "plasma/plasmoids/org.minibota.benext.pulse"),
    "BeNextWorkspaces.plasmoid": ("Plasma/Applet", "plasma/plasmoids/org.minibota.benext.workspaces"),
    "BeNextArrange.kwinscript": ("KWin/Script", "kwin/scripts/benext-arrange-standalone"),
}


def ini(data):
    config = configparser.ConfigParser(interpolation=None)
    config.read_string(data.decode())
    return config


class StoreTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.output = Path(temp.name)
        (cls.output / "other").write_bytes(b"preserve")
        subprocess.run([sys.executable, "-B", ROOT / "tools/store/build.py", cls.output],
                       check=True, stdout=subprocess.PIPE, timeout=120)
        cls.version = re.search(r"project\(BeNext VERSION (\S+)", (ROOT / "CMakeLists.txt").read_text())[1]

    def test_artifacts(self):
        names = {"BeNextIconsLight.tar.gz", "BeNextIconsDark.tar.gz", "BeNextCursors.tar.gz",
                 "BeNextLight.colors", "BeNextDark.colors", "other", *PACKAGES}
        self.assertEqual({p.name for p in self.output.iterdir()}, names)
        self.assertEqual((self.output / "other").read_bytes(), b"preserve")

    def check_credits(self, paths):
        for name in ("ATTRIBUTIONS.md", "LICENSE.md", "LICENSES/CC-BY-SA-4.0.txt", "LICENSES/GPL-3.0-or-later.txt"):
            self.assertIn(name, paths)

    def check_metadata(self, path, raw):
        meta = json.loads(raw)
        kind, destination = PACKAGES[path.name]
        self.assertEqual(meta["KPackageStructure"], kind)
        plugin = meta["KPlugin"]
        self.assertEqual(plugin["Id"], Path(destination).name)
        self.assertEqual(plugin["Version"], self.version)
        self.assertIn("(Standalone)", plugin["Name"])
        self.assertIn("GPL-3.0-or-later", plugin["License"])
        return meta

    def bundle(self, name):
        prefix = name + "/"
        with tarfile.open(self.output / (name + ".tar.gz")) as archive:
            files = {}
            for entry in archive:
                self.assertTrue(entry.isfile() and entry.name.startswith(prefix))
                self.assertNotIn("..", Path(entry.name).parts)
                self.assertEqual(entry.mtime, 0)
                relative = entry.name[len(prefix):]
                self.assertNotIn(relative, files)
                files[relative] = archive.extractfile(entry).read()
        self.check_credits(files)
        return files

    def test_styles_embed_matching_palette_and_omit_external_wallpaper(self):
        for variant in ("Light", "Dark"):
            name = "BeNext" + variant
            style = self.bundle(name)
            self.check_metadata(self.output / (name + ".tar.gz"), style["metadata.json"])
            self.assertNotIn("Wallpaper", ini(style["plasmarc"]))
            source = ROOT / "plasma/desktoptheme" / ("Beryllium" + variant)
            for path in source.rglob("*.svg"):
                self.assertEqual(style[path.relative_to(source).as_posix()], path.read_bytes())
            palette = ini((self.output / (name + ".colors")).read_bytes())
            self.assertEqual(ini(style["colors"]), palette)
            self.assertEqual(palette["General"]["ColorScheme"], name)
            original = ini((ROOT / f"Beryllium{variant}.colors").read_bytes())
            for key in original.sections():
                if key != "General":
                    self.assertEqual(palette[key], original[key])

    def test_icons_include_all_contexts_and_sizes(self):
        for mode, directory in (("Light", "Beryllium"), ("Dark", "BerylliumDark")):
            icons = self.bundle("BeNextIcons" + mode)
            index = ini(icons["index.theme"])["Icon Theme"]
            self.assertIn("(Standalone)", index["Name"])
            self.assertIn("hicolor", index["Inherits"].split(","))
            root = ROOT / "icons" / directory
            self.assertEqual({key for key in icons if key.endswith(".svg")},
                             {path.relative_to(root).as_posix() for path in root.rglob("*.svg")})
            for folder in index["Directories"].split(","):
                self.assertTrue(any(key.startswith(folder + "/") for key in icons))

    def test_cursor_aliases_are_self_contained(self):
        files = self.bundle("BeNextCursors")
        aliases = json.loads((ROOT / "cursors/BerylliumCursors/aliases.json").read_text())
        for name, target in aliases.items():
            self.assertEqual(files["cursors/" + name], files["cursors/" + target])
            prefix = "cursors_scalable/" + name + "/"
            for frame in json.loads(files[prefix + "metadata.json"]):
                self.assertIn(prefix + frame["filename"], files)

    def test_widgets_and_script(self):
        for name, (kind, _) in PACKAGES.items():
            if kind == "Plasma/Theme":
                continue
            with zipfile.ZipFile(self.output / name) as package:
                self.check_credits(package.namelist())
                meta = self.check_metadata(self.output / name, package.read("metadata.json"))
                if kind == "KWin/Script":
                    self.assertFalse(meta["KPlugin"]["EnabledByDefault"])
                    script = package.read("contents/" + meta["X-Plasma-MainScript"]).decode()
                    self.assertIn('registerShortcut("BeNext-Standalone-"', script)
                    self.assertNotIn("callDBus", script)
                    self.assertEqual(re.findall(r'^shortcut\("([a-z]+)"', script, re.MULTILINE),
                                     ["tile", "dashboard", "stack", "cycle", "restore"])
                else:
                    component = meta["KPlugin"]["Id"].rsplit(".", 1)[1]
                    source = ROOT / "plasma/plasmoids" / ("org.minibota.beryllium." + component)
                    self.assertIn("contents/ui/main.qml", package.namelist())
                    for file in (source / "contents").rglob("*"):
                        if file.is_file():
                            self.assertEqual(package.read(file.relative_to(source).as_posix()), file.read_bytes())

    @unittest.skipUnless(shutil.which("kpackagetool6"), "requires KDE KPackage tools")
    def test_kpackage_round_trip(self):
        with tempfile.TemporaryDirectory() as home:
            data = Path(home) / "share"
            env = dict(os.environ, HOME=home, XDG_DATA_HOME=str(data), XDG_RUNTIME_DIR=home,
                       XDG_CONFIG_HOME=home + "/config", XDG_CACHE_HOME=home + "/cache",
                       XDG_STATE_HOME=home + "/state", DBUS_SESSION_BUS_ADDRESS="disabled:")

            def tool(*args):
                result = subprocess.run(["kpackagetool6", *args], env=env, text=True, timeout=30,
                                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                self.assertEqual(result.returncode, 0, result.stdout)
                return result.stdout

            types = tool("--list-types")
            for name, (kind, destination) in PACKAGES.items():
                with self.subTest(package=name):
                    if kind not in types:
                        self.skipTest("Missing KPackage structure " + kind)
                    path = data / destination
                    tool("-t", kind, "-i", self.output / name)
                    self.check_metadata(self.output / name, (path / "metadata.json").read_bytes())
                    self.assertIn(path.name, tool("-t", kind, "-l").splitlines())
                    tool("-t", kind, "-r", path.name)
                    self.assertFalse(path.exists())
