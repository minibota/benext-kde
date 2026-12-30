"""Use isolated LibreOffice profiles. Never run the user's office suite."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from beryllium import office
from beryllium import office_profile as profile
from beryllium.office import detect as detect_real


REGISTERED = f"""Identifier: org.minibota.beryllium.office
  Version: {office.VERSION}
  is registered: yes
  Media-Type: application/vnd.sun.star.package-bundle
"""
NATIVE = office.Installation("native", (25, 2), "unopkg")
FLATPAK = office.Installation("flatpak", (26, 8), "flatpak")


class Activation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name)
        self.enterContext(patch.dict(os.environ, HOME=temp.name, XDG_CONFIG_HOME=str(home / ".config")))
        self.state = home / "state"
        self.backup = self.state / profile.BACKUP
        self.oxt = home / "BeNext.oxt"
        self.oxt.touch()
        self.path = profile.profile_for("native") / "user/registrymodifications.xcu"
        self.path.parent.mkdir(parents=True)
        self.run = self.enterContext(patch.object(office, "_run", return_value=REGISTERED))
        self.detect = self.enterContext(patch.object(office, "detect", return_value=NATIVE))

    def test_round_trip_and_register_once(self):
        self.run.side_effect = ["", "", REGISTERED, REGISTERED, REGISTERED]
        office.register(self.oxt, self.state, "Light")
        self.assertEqual(self.run.call_args_list[1].args, ("unopkg", "add", "--suppress-license", str(self.oxt)))
        first = self.backup.read_bytes()
        self.assertEqual(profile._parse(self.path.read_bytes())[2], {
            "SymbolStyle": "beryllium_light", "LibreOfficeTheme": "true",
            "CurrentColorScheme": "BeNext Light", "ApplicationAppearance": "1"})
        office.register(self.oxt, self.state, "Dark")
        before = self.path.stat()
        office.register(self.oxt, self.state, "Dark")
        self.assertEqual(self.path.stat().st_ino, before.st_ino)
        self.assertEqual(self.backup.read_bytes(), first)
        self.assertEqual(profile._parse(self.path.read_bytes())[2]["SymbolStyle"], "beryllium_dark")
        office.restore(self.state)
        self.assertFalse(self.backup.exists())
        self.assertEqual(profile._parse(self.path.read_bytes())[2], dict.fromkeys(profile.PATHS))

    def test_unrelated_settings_survive_activation_and_restore(self):
        custom = b'''<item oor:path="/org.openoffice.Office.Common/Misc">
<prop oor:name="SymbolStyle" oor:op="fuse"><value>original &amp; icons</value></prop>
<prop oor:name="Other" oor:op="fuse" oor:type="xs:string"><value>other value&#13;</value></prop>
</item>'''
        self.path.write_bytes(profile.EMPTY.replace(b"</oor:items>", custom + b"</oor:items>"))
        before = profile._parse(self.path.read_bytes())[2]
        self.detect.return_value = office.Installation("native", (25, 8), "unopkg")
        office.register(self.oxt, self.state, "Dark")
        current = profile._parse(self.path.read_bytes())[2]
        self.assertEqual(current, {"CurrentColorScheme": "BeNext Dark", "LibreOfficeTheme": "1",
                                   "SymbolStyle": "beryllium_dark", "ApplicationAppearance": "2"})
        self.path.write_bytes(self.path.read_bytes().replace(b"other value", b"new value"))
        office.restore(self.state)
        self.assertEqual(profile._parse(self.path.read_bytes())[2], before)
        self.assertIn(b"new value", self.path.read_bytes())
        self.assertIn(b'oor:type="xs:string"', self.path.read_bytes())
        self.assertIn(b"&#13;", self.path.read_bytes())

    def test_update_preserves_independent_appearance_and_explicit_restore(self):
        office.register(self.oxt, self.state, "Dark", preserve=True)
        dark = self.path.read_bytes()
        backup = self.backup.read_bytes()
        office.register(self.oxt, self.state, "Light", preserve=True)
        self.assertEqual(self.path.read_bytes(), dark)
        self.assertEqual(self.backup.read_bytes(), backup)
        office.restore(self.state)
        original = self.path.read_bytes()
        office.register(self.oxt, self.state, "Light", preserve=True)
        self.assertEqual(original, self.path.read_bytes())
        self.assertFalse(self.backup.exists())

    def test_update_does_not_replace_a_custom_icon_set_on_first_run(self):
        raw = profile.EMPTY.replace(b"</oor:items>", b'''<item oor:path="/org.openoffice.Office.Common/Misc">
<prop oor:name="SymbolStyle" oor:op="fuse"><value>custom</value></prop></item></oor:items>''')
        self.path.write_bytes(raw)
        office.register(self.oxt, self.state, "Light", preserve=True)
        self.assertEqual(raw, self.path.read_bytes())
        self.assertFalse(self.backup.exists())

    def test_no_write_on_dry_run_or_missing_unsupported_install(self):
        office.register(self.oxt, self.state, "Light", dry_run=True)
        for app in (None, office.Installation("native", (24, 8), "unopkg"),
                    office.Installation("native", (26, 2), "")):
            self.detect.return_value = app
            office.register(self.oxt, self.state, "Dark", optional=True)
            with self.assertRaises(ValueError):
                office.register(self.oxt, self.state, "Dark")
        self.run.assert_not_called()
        self.assertFalse(self.state.exists())
        self.assertFalse(self.path.exists())

    def test_locks_invalid_profiles_and_symlinks_are_untouched(self):
        lock = self.path.parent.parent / ".lock"
        lock.touch()
        with self.assertRaisesRegex(ValueError, "locked"):
            office.register(self.oxt, self.state, "Light")
        lock.unlink()
        for invalid in (b"<bad", b"<bad/>", b"<!DOCTYPE x><x/>"):
            self.path.write_bytes(invalid)
            with self.assertRaises(ValueError):
                office.register(self.oxt, self.state, "Light")
            self.assertEqual(self.path.read_bytes(), invalid)
        self.path.unlink()
        self.path.symlink_to(self.oxt)
        with self.assertRaisesRegex(ValueError, "regular"):
            office.register(self.oxt, self.state, "Light")
        self.run.assert_not_called()
        self.assertFalse(self.backup.exists())

    def test_locked_restore_keeps_backup(self):
        office.register(self.oxt, self.state, "Dark")
        (self.path.parent.parent / ".lock").touch()
        with self.assertRaisesRegex(ValueError, "locked"):
            office.restore(self.state)
        self.assertTrue(self.backup.is_file())

    def test_declined_registration_never_selects_missing_theme(self):
        self.run.side_effect = ["", "", ""]
        with self.assertRaisesRegex(ValueError, "did not confirm"):
            office.register(self.oxt, self.state, "Light")
        self.assertFalse(self.path.exists())
        self.assertFalse(self.backup.exists())

    def test_upgrade_an_enabled_extension(self):
        self.run.side_effect = [REGISTERED.replace(office.VERSION, "0.8.2"), "", REGISTERED]
        office.register(self.oxt, self.state, "Light")
        self.assertEqual(self.run.call_args_list[1].args,
                         ("unopkg", "add", "--suppress-license", "--force", str(self.oxt)))
        self.assertEqual(self.run.call_count, 3)

    def test_disabled_extension_and_newer_version(self):
        for version in ("0.8.2", office.VERSION):
            self.run.return_value = REGISTERED.replace("yes", "no").replace(office.VERSION, version)
            with self.assertRaisesRegex(ValueError, "disabled"):
                office.register(self.oxt, self.state, "Dark")
        self.run.return_value = REGISTERED.replace(office.VERSION, "99.0.0")
        office.register(self.oxt, self.state, "Light")
        self.assertEqual(self.run.call_count, 3)
        self.assertTrue(all(call.args == ("unopkg", "list") for call in self.run.call_args_list))

    def test_tampered_backup_never_controls_profile_path(self):
        office.register(self.oxt, self.state, "Dark")
        record = json.loads(self.backup.read_text())
        record["profile"] = str(self.oxt)
        self.backup.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "different profile"):
            office.restore(self.state)
        self.assertTrue(self.backup.exists())

    def test_desktop_auto_detection(self):
        with patch("shutil.which", return_value="kreadconfig6"):
            for name, result in (("BerylliumDark", "Dark"), ("BerylliumLight", "Light"), ("unknown", "Light")):
                self.run.return_value = name
                self.assertEqual(office.desktop_variant(), result)

    def test_native_version_and_flatpak_fallback(self):
        self.assertIsNone(office._version("OpenOffice 4.1"))
        self.assertEqual(office._version("LibreOffice 26.8.4.1 680(Build:1)"), (26, 8))
        with patch("shutil.which", return_value="flatpak"):
            self.run.side_effect = ["info", "LibreOffice 26.8.4.1"]
            self.assertEqual(detect_real("flatpak"), FLATPAK)
        self.detect.return_value = FLATPAK
        self.run.side_effect = ["", "", REGISTERED]
        office.register(self.oxt, self.state, "Dark")
        self.assertIn("--file-forwarding", self.run.call_args_list[-2].args)
        self.assertFalse(self.path.exists())
        path = profile.profile_for("flatpak") / "user/registrymodifications.xcu"
        self.assertEqual(profile._parse(path.read_bytes())[2]["LibreOfficeTheme"], "1")
        office.restore(self.state)
