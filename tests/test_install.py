"""Integration boundaries are mocked so these tests never touch KWin or /usr."""
from contextlib import ExitStack, redirect_stdout, redirect_stderr
import io
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import install


class InstallerTest(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        self.data = self.root / "xdg"
        stack.enter_context(patch.object(install, "PACKAGE_VERSION", self.root / "version"))
        stack.enter_context(patch.dict(os.environ, DBUS_SESSION_BUS_ADDRESS="", HOME=str(self.root)))
        self.output = io.StringIO()
        stack.enter_context(redirect_stdout(self.output))
        stack.enter_context(redirect_stderr(self.output))
        stack.enter_context(patch.dict(os.environ, XDG_DATA_HOME=str(self.data), XDG_STATE_HOME=str(self.root / "state")))
        stack.enter_context(patch("os.geteuid", return_value=1000))
        stack.enter_context(patch("shutil.which", return_value="/usr/bin/mock"))
        self.run_cmd = stack.enter_context(patch(
            "subprocess.run", side_effect=AssertionError("Unexpected external command")
        ))

    def invoke(self, *args):
        with patch.object(sys, "argv", ["install.py", "Dark", *args]):
            install.main()

    def test_extras_are_included_and_opt_in(self):
        with patch.object(install.panels, "apply") as panel, patch.object(install.office, "register") as office:
            self.invoke("--skip-plugins")
            panel.assert_not_called()
            office.assert_not_called()
            self.assertTrue((self.data / "plasma/layout-templates/org.minibota.beryllium.panel/contents/layout.js").is_file())
            self.assertTrue((self.data / "kwin/scripts/benext-arrange/contents/code/main.js").is_file())
            for name in ("workspaces", "pulse"):
                package = Path("plasma/plasmoids") / f"org.minibota.beryllium.{name}"
                deployed = self.data / package
                self.assertTrue((deployed / "contents/ui/main.qml").is_file())
                self.assertTrue((deployed / "metadata.json").is_file())
                for source in (install.SOURCE / package).rglob("*"):
                    if source.is_file() and source.suffix in (".qml", ".xml", ".js", ".json"):
                        self.assertEqual(source.read_bytes(), (self.data / source.relative_to(install.SOURCE)).read_bytes())
            self.assertTrue((self.data / "beryllium/office/BerylliumIcons.oxt").is_file())
            self.assertTrue((self.data / "beryllium/office/OpenOffice/Light/16/save.png").is_file())
            for theme in ("light", "dark"):
                script = self.data / f"plasma/look-and-feel/org.minibota.beryllium.{theme}/contents/layouts/org.kde.plasma.desktop-layout.js"
                self.assertEqual(script.read_bytes(), (install.SOURCE / "tools/plasma/desktop-layout.js").read_bytes())
            with patch.object(install, "apply_theme") as theme:
                self.invoke("--skip-plugins", "--apply", "--layout", "--office")
                theme.assert_called_once_with("Dark", False, False, keep_wallpaper=False)
                panel.assert_called_once_with(install.backup_path().parent, dry_run=False, merge=False)
                office.assert_called_once_with(self.data / "beryllium/office/BerylliumIcons.oxt",
                                               install.backup_path().parent, "Dark", dry_run=False, optional=True)

    def test_layout_only_includes_both_applets_without_legacy_assets(self):
        with patch.object(install.panels, "apply") as panel, patch.object(sys, "argv", ["install.py", "--layout"]):
            install.main()
            self.assertEqual(set(self.data.iterdir()), {self.data / "plasma", self.data / "icons"})
            launcher = self.data / "icons/hicolor/scalable/apps/benext-launcher.svg"
            self.assertEqual(launcher.read_bytes(), (install.SOURCE / "docs/benext.svg").read_bytes())
            self.assertEqual({d.name for d in (self.data / "plasma/plasmoids").iterdir()},
                             {"org.minibota.beryllium.workspaces", "org.minibota.beryllium.pulse"})
            panel.assert_called_once_with(install.backup_path().parent, dry_run=False, merge=False)
            install.main()
            self.assertFalse(install.plan_assets(self.data, subset=install.extras(self.data, office=False)))
            custom = self.data / "plasma/plasmoids/org.minibota.beryllium.pulse/contents/ui/main.qml"
            custom.write_text("// customized")
            with self.assertRaises(SystemExit):
                install.main()
            self.assertEqual(custom.read_text(), "// customized")
            self.assertEqual(panel.call_count, 2)

    def test_office_only(self):
        with patch.object(install.office, "register") as register:
            with patch.object(sys, "argv", ["install.py", "--office", "--dry-run"]):
                install.main()
            self.assertFalse(self.data.exists())
            register.assert_called_once_with(self.data / "beryllium/office/BerylliumIcons.oxt",
                                             install.backup_path().parent, None, dry_run=True, optional=False)
            with patch.object(sys, "argv", ["install.py", "--office", "Dark"]):
                install.main()
            self.assertEqual(register.call_args.args[-1], "Dark")
        self.assertEqual(list(self.data.iterdir()), [self.data / "beryllium"])
        self.assertTrue((self.data / "beryllium/office/BerylliumIcons.oxt").is_file())
        self.run_cmd.assert_not_called()

    def test_switch_syncs_office_without_installing_panels(self):
        self.invoke("--skip-plugins")
        with patch.object(sys, "argv", ["install.py", "--switch", "Dark", "--office"]), \
                patch.object(install.office, "register") as register, patch.object(install, "apply_theme") as theme:
            install.main()
            theme.assert_called_once_with("Dark", False, False, keep_wallpaper=False)
            register.assert_called_once_with(install.SOURCE / "office/BerylliumIcons.oxt",
                                             install.backup_path().parent, "Dark", dry_run=False, optional=True)

    def test_login_assets_only(self):
        for manager in ("sddm", "plasmalogin", None):
            with patch.object(sys, "argv", ["install.py", "--login-only", "auto"]), \
                    patch.object(install, "detect_login", return_value=manager), \
                    patch.object(install, "login_plan", return_value=[]) as plan, \
                    patch.object(install, "publish_login") as publish:
                install.main()
                if manager:
                    plan.assert_called_once_with(manager)
                    publish.assert_called_once_with(manager, [], False)
                else:
                    plan.assert_not_called()
                    publish.assert_not_called()
        self.assertFalse(self.data.exists())
        self.run_cmd.assert_not_called()

    def test_incompatible_extra_options(self):
        for args in (["--office", "--icons-only"], ["--layout", "--audit-icons"],
                     ["--switch", "Dark", "--layout"], ["--restore-layout", "--apply"],
                     ["--restore", "--office"], ["--refresh-panels", "--layout"],
                     ["--refresh-panels", "--apply"], ["--restore-fonts", "--fonts"],
                     ["--restore-fonts", "--switch", "Dark"]):
            with patch.object(sys, "argv", ["install.py", *args]), self.assertRaises(SystemExit):
                install.main()
        self.assertFalse(self.data.exists())

    def test_fonts_are_independent_and_restorable(self):
        state = self.root / "state/beryllium"
        with patch.object(install.fonts, "apply") as apply, patch.object(install, "build_plugins") as build:
            for flag in ("--fonts", "--restore-fonts"):
                with patch.object(sys, "argv", ["install.py", flag]):
                    install.main()
            self.assertFalse(self.data.exists())
            apply.assert_any_call(state, dry_run=False)
            apply.assert_any_call(state, restore=True, dry_run=False)
            state.mkdir(parents=True)
            (state / "fonts.json").touch()
            with patch.object(sys, "argv", ["install.py", "--restore"]):
                install.main()
            self.assertEqual(apply.call_count, 3)
            build.assert_not_called()

    def test_preview_has_no_side_effects(self):
        self.invoke("--dry-run", "--apply")
        self.assertIn(install.PLUGIN_FILE, self.output.getvalue())
        self.assertIn("kwriteconfig6", self.output.getvalue())
        self.assertFalse(self.data.exists())

    def test_both_login_managers_and_unknown_auto(self):
        with patch.object(install, "login_plan", return_value=[]) as plan, \
                patch.object(install, "publish_login") as publish:
            self.invoke("--skip-decoration", "--dry-run", "--login", "both")
            for fn in (plan, publish):
                self.assertEqual([x.args[0] for x in fn.call_args_list], ["sddm", "plasmalogin"])
            with patch.object(install, "detect_login", return_value=None):
                self.invoke("--skip-decoration", "--dry-run", "--login")
            self.assertEqual(plan.call_count, 2)
            self.assertEqual(publish.call_count, 2)
        self.assertFalse(self.data.exists())

    def test_no_build_as_root(self):
        with patch("os.geteuid", return_value=0), self.assertRaises(SystemExit):
            self.invoke()
        self.assertFalse(self.data.exists())

    def test_assets_and_previous_release(self):
        self.invoke("--skip-decoration")
        self.assertGreater(len(list(install.assets(self.data))), 300)
        self.assertTrue((self.data / "icons/BerylliumCursors/cursors/left_ptr").is_symlink())
        self.assertEqual(list(install.cursor_links(self.data)), [])
        firefox = self.data / "beryllium/firefox"
        with zipfile.ZipFile(firefox / "Light-unsigned.zip", "w") as archive:
            archive.write(firefox / "Light/manifest.json", "manifest.json")
        self.assertFalse(install.plan_assets(self.data))
        self.invoke("--skip-decoration")
        for path, _ in install.assets(self.data):
            self.assertTrue(path.is_file())

    def test_refresh_ui_updates_only_known_window_controls(self):
        root = self.data / "icons/Beryllium"
        root.mkdir(parents=True)
        (root / "index.theme").write_text("unchanged")
        controls = dict(install.window_controls(self.data))
        self.assertEqual(len(controls), 4)
        custom = next(iter(controls))
        custom.parent.mkdir(parents=True)
        custom.write_text("custom")
        with patch.object(install.panel_fonts, "apply") as apply:
            with self.assertRaisesRegex(ValueError, "Local changes"):
                install.refresh_ui(self.data, False)
            apply.assert_not_called()
            self.assertEqual(custom.read_text(), "custom")
            custom.unlink()
            install.refresh_ui(self.data, True)
            self.assertFalse(custom.exists())
            install.refresh_ui(self.data, False)
            self.assertEqual({p: p.read_bytes() for p in controls}, controls)
            self.assertFalse(install.plan_assets(self.data, subset=install.window_controls(self.data)))
        self.assertEqual((root / "index.theme").read_text(), "unchanged")
        self.assertFalse((root.parent / "BerylliumDark").exists())
        self.run_cmd.assert_not_called()

    def test_icon_update_is_idempotent_and_independent_of_plugins(self):
        def icons(*args):
            with patch.object(sys, "argv", ["install.py", "--icons-only", *args]):
                install.main()
        icons("--dry-run")
        self.assertFalse(self.data.exists())
        icons()
        self.assertEqual(list(self.data.iterdir()), [self.data / "icons"])
        self.assertEqual({p.name for p in (self.data / "icons").iterdir()}, {"Beryllium", "BerylliumDark"})
        for variant in ("Beryllium", "BerylliumDark"):
            for name in ("actions/symbolic/edit-copy", "apps/compact/chatgpt", "apps/scalable/jetbrains-clion",
                         "mimetypes/scalable/application-pdf", "devices/compact/smartphone",
                         "apps/compact/preferences-desktop-icons", "status/compact/notification-active-symbolic",
                         "status/symbolic/network-wireless-60-locked", "status/compact/battery-010-charging"):
                self.assertTrue((self.data / "icons" / variant / (name + ".svg")).is_file())
        self.assertFalse(install.plan_assets(self.data, icons_only=True))
        icons()
        self.run_cmd.assert_not_called()
        with self.assertRaises(SystemExit):
            icons("--apply")

    def test_audit_has_no_installation_side_effects(self):
        with patch.object(sys, "argv", ["install.py", "--audit-icons"]), patch.object(install.audit, "report") as audit:
            install.main()
            audit.assert_called_once_with(self.data)
        self.run_cmd.assert_not_called()
        self.assertFalse(self.data.exists())

    def test_preflight_protects_customizations_and_symlinks(self):
        path = self.data / "konsole/BerylliumDark.colorscheme"
        path.parent.mkdir(parents=True)
        path.write_text("custom")
        with self.assertRaises(SystemExit):
            self.invoke()
        self.assertEqual(path.read_text(), "custom")
        path.unlink()
        path.symlink_to(self.root / "missing")
        with self.assertRaises(SystemExit):
            self.invoke()
        self.assertFalse((self.data / "color-schemes").exists())

    def test_staged_paths(self):
        for lib in ("lib64", "lib", "lib/x86_64-linux-gnu", "lib/aarch64-linux-gnu", "local/bin"):
            stage = self.root / lib.replace("/", "-")
            path = stage / f"usr/{lib}/qt6/plugins/org.kde.kdecoration3" / install.PLUGIN_FILE
            path.parent.mkdir(parents=True)
            path.write_bytes(b"\x7fELF")
            if lib == "local/bin":
                with self.assertRaises(ValueError):
                    install.staged_plugin(stage)
            else:
                self.assertEqual(install.staged_plugin(stage), (path, Path("/") / path.relative_to(stage)))
            path.unlink()
            path.symlink_to(__file__)
            with self.assertRaises(ValueError):
                install.staged_plugin(stage)

    def test_default_build_and_stage_only_as_user(self):
        def fake_cmake(cmd, **kwargs):
            if "--install" in cmd:
                stage = Path(kwargs["env"]["DESTDIR"])
                path = stage / "usr/lib64/qt6/plugins/org.kde.kdecoration3" / install.PLUGIN_FILE
                path.parent.mkdir(parents=True)
                path.write_bytes(b"\x7fELF")
                style = stage / "usr/lib64/qt6/plugins/styles" / install.STYLE_FILE
                style.parent.mkdir(parents=True)
                style.write_bytes(b"\x7fELF")
        self.run_cmd.side_effect = fake_cmake
        with patch.object(install, "deploy_plugin") as deploy:
            self.invoke()
        self.assertEqual([c.args[0][0] for c in self.run_cmd.call_args_list], ["cmake"] * 3)
        self.assertEqual([x.args[1] for x in deploy.call_args_list], [
            Path("/usr/lib64/qt6/plugins/org.kde.kdecoration3") / install.PLUGIN_FILE,
            Path("/usr/lib64/qt6/plugins/styles") / install.STYLE_FILE,
        ])

    def test_upgrade_only_known_previous_files(self):
        path = self.data / "icons/Beryllium/index.theme"
        path.parent.mkdir(parents=True)
        path.write_bytes(b"old")
        catalog = {"icons/Beryllium/index.theme": [hashlib.sha256(b"older").hexdigest(), hashlib.sha256(b"old").hexdigest()]}
        with patch.object(install, "assets", return_value=[(path,b"new")]), patch.object(install.json, "loads", return_value=catalog):
            plan = install.plan_assets(self.data)
            path.write_bytes(b"personal")
            with self.assertRaises(ValueError):
                install.publish_assets(plan)
            self.assertEqual(path.read_bytes(),b"personal")
            with self.assertRaises(ValueError):
                install.plan_assets(self.data)
            path.write_bytes(b"old")
            install.publish_assets(install.plan_assets(self.data))
            self.assertEqual(path.read_bytes(),b"new")
            self.assertFalse(install.plan_assets(self.data))

    def test_style_must_be_in_qt_styles_directory(self):
        stage = self.root / "bad"
        path = stage / "usr/lib64/qt6/plugins/org.kde.kdecoration3" / install.STYLE_FILE
        path.parent.mkdir(parents=True)
        path.write_bytes(b"\x7fELF")
        with self.assertRaises(ValueError):
            install.staged_plugin(stage, install.STYLE_FILE)

    def test_explicit_update_uses_atomic_rename(self):
        old = self.root / install.PLUGIN_FILE
        old.write_bytes(b"old")
        source = self.root / "built"
        source.write_bytes(b"new")
        with self.assertRaises(ValueError):
            install.deploy_plugin(source, old, False)
        self.run_cmd.side_effect = None
        install.deploy_plugin(source, old, True)
        copy, move = [c.args[0] for c in self.run_cmd.call_args_list]
        self.assertEqual(copy[:2], ["sudo", "/usr/bin/install"])
        self.assertEqual(copy[-1].parent, old.parent)
        self.assertNotEqual(copy[-1], old)
        self.assertEqual(move, ["sudo", "/usr/bin/mv", "-fT", copy[-1], old])

    def test_apply_and_rollback(self):
        self.run_cmd.side_effect = None
        self.run_cmd.return_value = subprocess.CompletedProcess([], 0)
        with patch("subprocess.check_output", side_effect=["BreezeDark", "org.kde.breeze", "", "old-icons", "arrow", "classic", "old-splash", "Breeze"]):
            install.apply_theme("Light", True, False)
        palette, plugin, enable, icons, cursor, style, splash, widgets, dbus = [c.args[0] for c in self.run_cmd.call_args_list]
        self.assertEqual(palette, ["plasma-apply-colorscheme", "BerylliumLight"])
        self.assertEqual(plugin[-4:], ["org.kde.kdecoration2", "--key", "library", install.PLUGIN])
        self.assertEqual(widgets[-2:], ["widgetStyle", "Beryllium"])
        self.assertEqual(enable[-2:], ["NoPlugin", "false"])
        self.assertEqual([icons[-1], cursor[-1], style[-1], splash[-1]],
                         ["Beryllium", "BerylliumCursors", "BerylliumLight", "org.minibota.beryllium.light"])
        self.assertEqual(dbus[-1], "org.kde.KWin.reconfigure")
        self.assertEqual(install.saved_appearance()["ColorScheme"], "BreezeDark")
        self.run_cmd.reset_mock()
        with patch.object(sys, "argv", ["install.py", "--restore"]):
            install.main()
        palette, plugin, enable, icons, cursor, style, splash, widgets, dbus = [c.args[0] for c in self.run_cmd.call_args_list]
        self.assertEqual(palette[-1], "BreezeDark")
        self.assertEqual(plugin[-1], "org.kde.breeze")
        self.assertEqual([icons[-1], cursor[-1], style[-1], splash[-1]],
                         ["old-icons", "arrow", "classic", "old-splash"])
        self.assertEqual(widgets[-2:], ["widgetStyle", "Breeze"])
        self.assertEqual(enable[-1], "--delete")
        self.assertFalse(install.backup_path().exists())

    def test_both_modes_by_default_and_one_step_switch(self):
        self.run_cmd.side_effect = None
        self.run_cmd.return_value = subprocess.CompletedProcess([], 0)
        with patch("subprocess.check_output", side_effect=["BreezeDark", "org.kde.breeze", "false", "old-icons", "arrow", "classic", "old-splash", "Breeze"]):
            with patch.object(sys, "argv", ["install.py", "--apply"]), patch.object(install, "build_plugins") as build, \
                    patch.object(install.panels, "apply") as panel:
                install.main()
                panel.assert_called_once_with(install.backup_path().parent, dry_run=False, merge=False)
                build.assert_called_once_with(False, False)
            for mode in ("Light", "Dark"):
                self.assertTrue((self.data / "color-schemes" / f"Beryllium{mode}.colors").exists())
            self.assertEqual(self.run_cmd.call_args_list[0].args[0][-1], "BerylliumLight")
            self.run_cmd.reset_mock()
            with patch.object(sys, "argv", ["install.py", "--switch", "Dark"]):
                install.main()
            self.assertEqual([c.args[0][-1] for c in self.run_cmd.call_args_list],
                             ["BerylliumDark", "BerylliumDark", "BerylliumCursors",
                              "BerylliumDark", "org.minibota.beryllium.dark"])
            self.assertEqual(install.saved_appearance()["ColorScheme"], "BreezeDark")

    def test_failed_apply_keeps_backup(self):
        self.run_cmd.side_effect = subprocess.CalledProcessError(1, ["plasma-apply-colorscheme"])
        with patch("subprocess.check_output", return_value="BreezeLight"), self.assertRaises(SystemExit):
            self.invoke("--apply", "--skip-decoration")
        self.assertEqual(install.saved_appearance()["ColorScheme"], "BreezeLight")

    def test_no_backup_no_restore(self):
        with patch.object(sys, "argv", ["install.py", "--restore"]), self.assertRaises(SystemExit):
            install.main()
        self.run_cmd.assert_not_called()


if __name__ == "__main__":
    unittest.main()
