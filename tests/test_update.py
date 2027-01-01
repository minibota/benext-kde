"""Upgrade disposable user data only. Never invoke a real panel, greeter or plugin installer."""
from contextlib import redirect_stdout, redirect_stderr
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import install
from beryllium import upgrade


class Update(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.marker = self.home / "benext-native/version"
        self.enterContext(patch.object(install, "PACKAGE_VERSION", self.marker))
        self.enterContext(patch.object(install, "PACKAGE_ROOTS", (self.home / "deb", self.home / "rpm")))
        self.data = self.home / "share"
        self.state = self.home / "state/beryllium"
        self.enterContext(patch.dict(os.environ, HOME=str(self.home), XDG_DATA_HOME=str(self.data),
                                     XDG_STATE_HOME=str(self.state.parent)))
        self.enterContext(patch("os.geteuid", return_value=1000))
        self.output = self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(redirect_stderr(self.output))
        self.enterContext(patch("subprocess.run", side_effect=AssertionError("Unexpected external process")))
        self.meta = self.data / "plasma/desktoptheme/BerylliumDark/metadata.json"
        self.original = (install.SOURCE / self.meta.relative_to(self.data)).read_bytes()

    def mark(self, version="0.8.2"):
        self.meta.parent.mkdir(parents=True, exist_ok=True)
        record = json.loads(self.original)
        record["KPlugin"]["Version"] = version
        self.meta.write_text(json.dumps(record, indent=2) + "\n")

    def invoke(self, *args):
        with patch.object(sys, "argv", ["install.py", "--update", *args]):
            install.main()

    def test_only_absent_desktop_reports_not_installed(self):
        with self.assertRaises(SystemExit) as missing:
            self.invoke()
        self.assertEqual(missing.exception.code, 3)
        self.assertFalse(self.data.exists())
        self.mark("88.2.1")
        with self.assertRaisesRegex(ValueError, "downgrade"):
            upgrade.installed(self.data, self.state)
        for raw in (b"{}", b"{", b'{"KPlugin":{"Id":"other"}}'):
            self.meta.write_bytes(raw)
            with self.assertRaises(SystemExit) as failed:
                self.invoke()
            self.assertEqual(failed.exception.code, 1)
            self.assertEqual(self.meta.read_bytes(), raw)
        for option in ("--apply", "--layout", "--fonts", "--office", "--restore", "--replace-plugins"):
            with self.assertRaises(SystemExit) as invalid:
                self.invoke(option)
            self.assertEqual(invalid.exception.code, 2)

    def test_all_components_in_place_including_dark_and_custom_assets(self):
        self.mark()
        custom = self.data / "icons/Beryllium/actions/symbolic/window-close-symbolic.svg"
        custom.parent.mkdir(parents=True)
        custom.write_bytes(b"personal")
        new = self.data / "icons/BerylliumDark/new.svg"
        files = [(self.meta, self.original), (custom, b"default"), (new, b"new")]
        self.state.mkdir(parents=True)
        appearance = self.state / "appearance.json"
        appearance.write_bytes(b'{"ColorScheme":"BreezeLight"}')
        arguments = (self.state, "Dark")
        self.enterContext(patch.object(install, "assets", return_value=files))
        self.enterContext(patch.object(install, "cursor_links", return_value=[]))
        self.enterContext(patch.object(install.office, "desktop_variant", return_value="Dark"))
        office = self.enterContext(patch.object(install.office, "register"))
        fonts = self.enterContext(patch.object(install.panel_fonts, "apply"))
        self.enterContext(patch.object(install.panels, "owned_bottom", return_value={"owner": "abcd"}))
        refresh = self.enterContext(patch.object(install.panels, "refresh"))
        self.enterContext(patch.object(install, "detect_login", return_value="sddm"))
        self.enterContext(patch.object(install, "login_plan", return_value=["files"]))
        login = self.enterContext(patch.object(install, "publish_login"))
        layout = self.enterContext(patch.object(install.panels, "apply"))
        for owner, name in [(install, "apply_theme"), (install, "build_plugins"),
                            (install.fonts, "apply"), (install.wallpaper, "apply")]:
            self.enterContext(patch.object(owner, name, side_effect=AssertionError(name)))
        before = self.meta.read_bytes()
        self.invoke("--dry-run")
        self.assertEqual(self.meta.read_bytes(), before)
        self.assertFalse(new.exists())
        login.assert_called_once_with("sddm", ["files"], True)
        self.assertTrue(office.call_args.kwargs["dry_run"])
        self.invoke()
        self.assertEqual(self.meta.read_bytes(), self.original)
        self.assertEqual(custom.read_bytes(), b"personal")
        self.assertEqual(new.read_bytes(), b"new")
        self.assertEqual(appearance.read_bytes(), b'{"ColorScheme":"BreezeLight"}')
        login.assert_called_with("sddm", ["files"], False)
        office.assert_called_with(install.SOURCE / "office/BerylliumIcons.oxt", *arguments,
                                  dry_run=False, optional=True, preserve=True)
        fonts.assert_called_with(self.state, dry_run=False, preserve=True, bottom={"owner": "abcd"})
        layout.assert_called_with(self.state, dry_run=False)
        refresh.assert_called_with(self.state, dry_run=False, owner="abcd")
        with patch.object(install.panels, "refresh", side_effect=ValueError("locked")), \
                patch.object(install, "publish_assets") as publish:
            with self.assertRaises(SystemExit) as incomplete:
                self.invoke()
            self.assertEqual(incomplete.exception.code, 1)
            publish.assert_called_once_with({})
            self.assertIn("locked", self.output.getvalue())
            self.assertEqual(login.call_count, 3)

    def test_keeps_symlinks_custom_aliases_and_modified_extension(self):
        self.mark()
        self.data.mkdir(exist_ok=True)
        external = self.home / "outside"
        external.mkdir()
        (self.data / "icons").symlink_to(external, target_is_directory=True)
        extension = self.data / "beryllium/office/BerylliumIcons.oxt"
        extension.parent.mkdir(parents=True)
        extension.write_bytes(b"custom")
        files = [(extension, b"new"), (self.data / "icons/sub/test.svg", b"unwanted")]
        with patch.object(install, "assets", return_value=files), \
                patch.object(install.office, "desktop_variant", return_value=None), \
                patch.object(install.office, "register") as office, patch.object(install, "detect_login", return_value=None):
            with patch.object(install.panels, "apply"):
                self.invoke()
            office.assert_not_called()
        self.assertEqual(extension.read_bytes(), b"custom")
        self.assertEqual(list(external.iterdir()), [])
        self.assertFalse((self.home / ".icons").exists())
        (self.data / "icons").unlink()
        alias, dest = next((p, d) for p, d in install.cursor_links(self.data) if p.is_relative_to(self.data))
        alias.parent.mkdir(parents=True)
        alias.symlink_to("custom")
        kept = set()
        self.assertNotIn((alias, dest), list(install.cursor_links(self.data, preserve=kept)))
        self.assertIn(alias, kept)
        self.assertEqual(os.readlink(alias), "custom")

    def test_system_packages_skip_build_and_legacy_migration(self):
        version = json.loads(self.original)["KPlugin"]["Version"]
        self.marker.parent.mkdir()
        self.marker.write_text(version + "\n")
        for root in install.PACKAGE_ROOTS:
            paths = [root / folder / name for name, folder in install.DESTINATIONS.items()]
            for path in paths:
                path.parent.mkdir(parents=True)
                path.write_bytes(b"\x7fELF")
            with patch.object(install.upgrade, "native_receipt", side_effect=AssertionError):
                install.build_plugins(True, False)
                install.update_plugins(self.state, False)
            self.assertFalse((self.state / "native.json").exists())
            paths[0].write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError, "Invalid native plugin"):
                install.build_plugins(True, False)
            paths[0].unlink()
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                install.update_plugins(self.state, False)

    def test_package_mismatch_stops_before_writes(self):
        self.mark()
        before = self.meta.read_bytes()
        self.marker.parent.mkdir()
        self.marker.write_text("0.0.0")
        with patch.object(install, "plan_assets", side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError, "Install benext-native"):
                install.update(self.data, False)
            self.marker.unlink()
            self.marker.symlink_to(self.home / "missing")
            with self.assertRaisesRegex(ValueError, "Invalid benext-native"):
                install.build_plugins(True, False)
        self.assertEqual(self.meta.read_bytes(), before)

    def test_native_083_migration_and_backup(self):
        self.state.mkdir(parents=True)
        (self.state / "appearance.json").write_text('{"ColorScheme":"Breeze","library":"breeze","WidgetStyle":"breeze"}')
        with patch.object(install, "build_plugins") as build:
            install.update_plugins(self.state, False)
            build.assert_called_once_with(False, False, legacy=True)
        target = self.home / install.PLUGIN_FILE
        target.write_bytes(b"\x7fELF BerylliumFactory")
        install.save_legacy_plugins([(target, target)])
        self.assertEqual((self.state / "legacy-plugins" / target.name).read_bytes(), target.read_bytes())
        target.write_bytes(b"unknown")
        with self.assertRaises(ValueError):
            install.save_legacy_plugins([(target, target)])

    def test_native_build_is_conditional_and_rejects_modified_binaries(self):
        self.state.mkdir(parents=True)
        path = self.state / "native.json"
        known = hashlib.sha256(b"original").hexdigest()
        record = dict.fromkeys(install.DESTINATIONS, known)
        with patch.object(install, "build_plugins") as build:
            install.update_plugins(self.state, False)
            record["source"] = upgrade.native_source()
            path.write_text(json.dumps(record))
            install.update_plugins(self.state, False)
            build.assert_not_called()
            record["source"] = "0" * 64
            path.write_text(json.dumps(record))
            install.update_plugins(self.state, False)
            build.assert_called_once_with(False, False, managed=record)
        def stage(_, name):
            target = self.home / name
            target.write_bytes(b"original" if name == install.PLUGIN_FILE else b"custom")
            return target, target
        with patch.object(install, "staged_plugin", side_effect=stage), \
                patch.object(install, "run"), patch.object(install, "deploy_plugin") as deploy:
            with self.assertRaisesRegex(ValueError, "modified native"):
                install.update_plugins(self.state, False)
            deploy.assert_not_called()
        self.assertEqual(json.loads(path.read_text()), record)
