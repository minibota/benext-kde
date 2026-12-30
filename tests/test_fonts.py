"""Reversible KDE font configuration in an isolated profile."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from beryllium import fonts


class Fonts(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.state = self.root / "state"
        self.path = self.state / "fonts.json"
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        stack.enter_context(patch.dict(os.environ, {"HOME": str(self.root),
                                                   "XDG_CONFIG_HOME": str(self.root / "config"),
                                                   "XDG_CONFIG_DIRS": str(self.root / "defaults"),
                                                   "DBUS_SESSION_BUS_ADDRESS": ""}))
        self.stack = stack

    def fake_kde(self, current):
        self.stack.enter_context(patch.object(fonts.shutil, "which", side_effect=lambda name: name))

        def read(cmd, **kwargs):
            if cmd[0] == "fc-match":
                return cmd[-1] + ",Other name"
            self.assertEqual(cmd[0], "kreadconfig6")
            self.assertNotEqual(kwargs["env"]["XDG_CONFIG_DIRS"], os.getenv("XDG_CONFIG_DIRS"))
            key = cmd[cmd.index("--key") + 1]
            return current.get(key, cmd[cmd.index("--default") + 1]) + "\n"

        def write(cmd, **kwargs):
            key = cmd[cmd.index("--key") + 1]
            group = "WM" if key == "activeFont" else "General"
            self.assertEqual(cmd[:8], ["kwriteconfig6", "--notify", "--file", "kdeglobals",
                                       "--group", group, "--key", key])
            if cmd[8:] == ["--delete"]:
                self.assertIn("XDG_CONFIG_DIRS", kwargs["env"])
                current.pop(key, None)
            else:
                self.assertEqual(cmd[8], "--")
                current[key] = cmd[9]

        self.stack.enter_context(patch.object(fonts.subprocess, "check_output", side_effect=read))
        return self.stack.enter_context(patch.object(fonts.subprocess, "run", side_effect=write))

    def test_round_trip_preserves_first_backup_and_missing_entries(self):
        original = {"font": "Example,8", "menuFont": "", "activeFont": "--delete"}
        current = original.copy()
        writes = self.fake_kde(current)
        fonts.apply(self.state)
        self.assertEqual(current, fonts.FONTS)
        self.assertEqual(set(current), {"font", "menuFont", "toolBarFont", "activeFont",
                                        "smallestReadableFont", "fixed"})
        for key, value in current.items():
            family, size, pixels, hint, weight, *rest = value.split(",")
            self.assertEqual(family, "Noto Sans Mono" if key == "fixed" else "Noto Sans")
            self.assertEqual(size, {"activeFont": "12", "smallestReadableFont": "10", "fixed": "13.5"}.get(key, "11"))
            self.assertEqual(weight, "600" if key == "activeFont" else "400")
            self.assertEqual((pixels, hint, rest), ("-1", "5", ["0"] * 10 + ["1"]))
        first = self.path.read_bytes()
        self.assertIsNone(json.loads(first)["values"]["fixed"])
        self.assertEqual(self.path.stat().st_mode & 0o077, 0)
        writes.reset_mock()
        fonts.apply(self.state)
        writes.assert_not_called()
        current["fixed"] = "Temporary font"
        fonts.apply(self.state)
        self.assertEqual(writes.call_count, 1)
        self.assertEqual(self.path.read_bytes(), first)
        with patch.object(fonts, "_check_families", side_effect=AssertionError):
            fonts.apply(self.state, restore=True)
            fonts.apply(self.state, restore=True)
        self.assertEqual(current, original)
        self.assertFalse(self.path.exists())

    def test_fontconfig_fallback_does_not_count_as_an_installed_family(self):
        for missing in ("Noto Sans", "Noto Sans Mono"):
            with patch.object(fonts.shutil, "which", return_value="fc-match"), \
                    patch.object(fonts.subprocess, "check_output",
                                 side_effect=lambda cmd, **kw: "DejaVu Sans" if cmd[-1] == missing else cmd[-1]), \
                    patch.object(fonts.subprocess, "run") as run:
                with self.assertRaisesRegex(ValueError, "Missing fonts: " + missing):
                    fonts.apply(self.state)
                run.assert_not_called()
                self.assertFalse(self.path.exists())

    def test_bad_backup_is_rejected_before_kde_commands(self):
        self.state.mkdir()
        with patch.object(fonts, "_read") as read:
            for data in ([], {"version": True, "values": fonts.FONTS},
                         {"version": 1, "values": {"arbitrary": "value"}},
                         {"version": 1, "values": dict(fonts.FONTS, fixed=["--file", "other"])},
                         {"version": 1, "values": dict(fonts.FONTS, fixed="a\nb")}):
                self.path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    fonts.apply(self.state, restore=True)
            self.path.unlink()
            self.path.symlink_to(self.root / "missing")
            with self.assertRaises(ValueError):
                fonts.apply(self.state, restore=True)
            read.assert_not_called()

    def test_failure_rolls_back_partial_writes(self):
        current = {"font": "Original,9"}
        self.fake_kde(current)
        write = fonts._write

        def fail_on_toolbar(key, value, local):
            if key == "toolBarFont":
                raise subprocess.CalledProcessError(2, ["kwriteconfig6"])
            write(key, value, local)

        with patch.object(fonts, "_write", side_effect=fail_on_toolbar), self.assertRaises(subprocess.CalledProcessError):
            fonts.apply(self.state)
        self.assertEqual(current, {"font": "Original,9"})
        self.assertEqual(json.loads(self.path.read_text())["values"]["font"], "Original,9")

    def test_preview_and_no_backup_restore_are_read_only(self):
        with patch.object(fonts, "_read") as read, patch.object(fonts, "_check_families") as check:
            fonts.apply(self.state, dry_run=True)
            fonts.apply(self.state, restore=True, dry_run=True)
            fonts.apply(self.state, restore=True)
            read.assert_not_called()
            check.assert_not_called()
        self.assertFalse(self.state.exists())

    @unittest.skipUnless(shutil.which("kwriteconfig6") and shutil.which("kreadconfig6"), "Requires KDE CLI tools")
    def test_kconfig_restores_inherited_defaults_in_an_isolated_profile(self):
        for folder in ("config", "defaults"):
            (self.root / folder).mkdir()
        (self.root / "defaults/kdeglobals").write_text("[General]\nfont=Inherited,10\n")
        config = self.root / "config/kdeglobals"
        config.write_text("[General]\nfixed=Example,9,-1,5,50,0,0,0,0,0\nmenuFont=\n")
        with patch.object(fonts, "_check_families"):
            fonts.apply(self.state)
            self.assertIn("activeFont=" + fonts.FONTS["activeFont"], config.read_text())
            fonts.apply(self.state, restore=True)
        self.assertNotIn("font", config.read_text())
        self.assertIn("menuFont=\n", config.read_text())
        self.assertIn("fixed=Example,9,-1,5,50,0,0,0,0,0", config.read_text())
        cmd = ["kreadconfig6", "--file", "kdeglobals", "--group", "General", "--key", "font"]
        self.assertEqual(subprocess.check_output(cmd, text=True).strip(), "Inherited,10")
