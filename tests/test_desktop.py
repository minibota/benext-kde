import json
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from beryllium import resources as r
from beryllium import wallpaper as w


class Desktop(unittest.TestCase):
    def test_login_detection(self):
        with tempfile.TemporaryDirectory() as work:
            link = Path(work) / "display-manager.service"
            for name, result in (("plasmalogin", "plasmalogin"), ("sddm", "sddm"), ("gdm", None)):
                link.symlink_to(f"{name}.service")
                self.assertEqual(r.detect_login(link), result)
                link.unlink()

    def test_greeter_staging(self):
        for manager in ("sddm", "plasmalogin"):
            files = dict(r.greeter_files(manager))
            for path, data in files.items():
                self.assertTrue(str(path).startswith("/usr/share/"))
                self.assertNotIn("..", path.parts)
                self.assertTrue(data)
            for mode in r.MODES:
                name = "Beryllium" + mode
                if manager == "sddm":
                    root = Path("/usr/share/sddm/themes") / name
                    self.assertIn(f"Mode={mode}".encode(), files[root / "theme.conf"])
                    self.assertIn(f"Name=BeNext {mode}\n".encode(), files[root / "metadata.desktop"])
                    self.assertIn(f"Theme-Id={name}".encode(), files[root / "metadata.desktop"])
                    self.assertIn(b"sddm.login(", files[root / "Main.qml"])
                    self.assertTrue(files[root / "preview.png"].startswith(bytes.fromhex("89504e47")))
                    self.assertTrue(files[root / "background.jpg"].startswith(bytes.fromhex("ffd8")))
                else:
                    root = Path("/usr/share/wallpapers") / name
                    self.assertIn(root / r.WALL, files)
                    self.assertEqual(json.loads(files[root / "metadata.json"])["KPackageStructure"], "Wallpaper/Images")
        with self.assertRaises(ValueError):
            list(r.greeter_files("../../etc"))

    def test_plasma_login_examples_only_reference_deployed_wallpapers(self):
        files = dict(r.greeter_files("plasmalogin"))
        for mode in r.MODES:
            example = r.SOURCE / "plasmalogin" / f"Beryllium{mode}.conf.example"
            content = example.read_text()
            image = Path("/usr/share/wallpapers") / f"Beryllium{mode}" / r.WALL
            self.assertIn(image, files)
            self.assertIn("Image=" + image.as_uri(), content)
            self.assertIn("WallpaperPluginId=org.kde.image", content)
            self.assertFalse(any(p.suffix == ".conf" for p in files))

    def test_login_dry_run(self):
        with patch("subprocess.run") as run:
            with patch("builtins.print"):
                r.publish_login("sddm", list(r.greeter_files("sddm")), True)
            run.assert_not_called()

    def test_login_upgrade_keeps_existing_metadata_and_rejects_customizations(self):
        with tempfile.TemporaryDirectory() as work:
            for manager in ("sddm", "plasmalogin"):
                files = [(Path(work) / path.relative_to("/usr/share"), data)
                         for path, data in r.greeter_files(manager)]
                with patch.object(r, "greeter_files", return_value=files):
                    self.assertEqual(r.login_plan(manager), files)
                    for path, data in files:
                        path.parent.mkdir(parents=True, exist_ok=True)
                        if path.name.startswith("metadata."):
                            data = re.sub(rb"\b\d+\.\d+\.\d+\b", b"0.8.2", data)
                        path.write_bytes(data)
                    self.assertEqual(r.login_plan(manager), [])
                    metadata = next(path for path, _ in files if path.name.startswith("metadata."))
                    self.assertIn(b"0.8.2", metadata.read_bytes())
                    changed = metadata.read_bytes().replace(b"BeNext", b"Custom")
                    metadata.write_bytes(changed)
                    with self.assertRaisesRegex(ValueError, "different login asset"):
                        r.login_plan(manager)
                    self.assertEqual(metadata.read_bytes(), changed)
                    missing, data = next((p, d) for p, d in files if p.suffix == ".jpg")
                    missing.unlink()
                    self.assertEqual(r.login_plan(manager, preserve=True), [(missing, data)])
                    self.assertEqual(metadata.read_bytes(), changed)

    def test_backups_survive_switch_and_partial_restore(self):
        with tempfile.TemporaryDirectory() as work, patch.dict(os.environ, DBUS_SESSION_BUS_ADDRESS="test"), \
                patch("shutil.which", return_value="/usr/bin/gdbus"), patch("builtins.print"):
            root = Path(work)
            for mode in r.MODES:
                image = root / "wallpapers" / ("Beryllium"+mode) / r.WALL
                image.parent.mkdir(parents=True)
                image.touch()
            first = {"1": "file:///a'bc.jpg", "2": "file:///other.jpg"}
            with patch.object(w, "evaluate", side_effect=[first, ["1","2"], {"1":"light"}, ["1"], ["1"], ["2"]]):
                w.apply(root, root, "Light", False)
                w.apply(root, root, "Dark", False)
                self.assertEqual(json.loads((root / "wallpapers.json").read_text()), first)
                w.apply(root, root, None, True)
                self.assertEqual(json.loads((root / "wallpapers.json").read_text()), {"2":first["2"]})
                w.apply(root, root, None, True)
                self.assertFalse((root / "wallpapers.json").exists())

    def test_gdbus_roundtrip(self):
        values = {"4":"file:///home/test/Blue's.jpg","10":"file:///demo.jpg"}
        with patch("subprocess.run") as run:
            run.return_value.stdout = repr((json.dumps(values),))
            self.assertEqual(w.evaluate(w.READ), values)
            self.assertEqual(json.loads(run.call_args.args[0][-1]), w.READ)
        for data in ({"id":""}, {"1":None}, [1,2]):
            with self.assertRaises(ValueError):
                w.validate(data)


if __name__ == "__main__":
    unittest.main()
