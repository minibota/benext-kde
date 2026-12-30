"""Exercise the actual installer scripts with a small, isolated Plasma JS API."""
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from beryllium import panels, panel_fonts
import install

API = """
var reply = null
function print(value) { if (value[0] === "{") reply = JSON.parse(value) }
function loadTemplate(key) { all.push({template:key}) }
function ConfigFile() {
    this.readEntry = function () { return visibilityMode }
}
function config(obj) {
    Object.defineProperty(obj, "currentConfigGroup", {enumerable: false, writable: true})
    obj.readConfig = function (key, fallback) { return key in obj ? obj[key] : fallback }
    obj.writeConfig = function (key, value) { obj[key] = value }
}
function attach(p) {
    config(p)
    function attachWidget(item) {
        config(item)
        item.remove = function () {
            var index = p.items.indexOf(item)
            if (index >= 0) p.items.splice(index, 1)
        }
    }
    p.items.forEach(attachWidget)
    p.widgets = function () { return p.items.slice() }
    p.widgetById = function (id) { return p.items.find(function (item) { return item.id === id }) }
    p.addWidget = function (type, x, y, width, height) {
        if (type === failure) return new Error("Could not create widget")
        var id = p.id * 100 + p.items.length
        while (p.widgetById(id)) ++id
        var item = {id: id, type: type}
        attachWidget(item)
        if (x === 0 && y === 0 && width === 1 && height === 1) p.items.unshift(item)
        else p.items.push(item)
        return item
    }
    p.remove = function () { all.splice(all.indexOf(p), 1) }
    return p
}
all.forEach(attach)
function panels() { return all.slice() }
function Panel() {
    var p = attach({id: 20 + all.length, type: "org.kde.panel", screen: 1, items: []})
    all.push(p)
    return p
}
"""

BOTTOM = ["org.kde.plasma." + suffix for suffix in (
    "kickoff", "taskmanager", "marginsseparator", "systemtray", "digitalclock")]
TOP = ["org.minibota.beryllium.workspaces", "org.kde.plasma.panelspacer", "org.minibota.beryllium.pulse"]
WIDGETS = BOTTOM + TOP


def existing(id_=1, edge="bottom", screen=0):
    return {"id": id_, "type": "org.kde.panel", "location": edge,
            "screen": screen, "hiding": "dodgewindows",
            "items": [{"id": 13, "type": BOTTOM[1]}, {"id": 14, "type": BOTTOM[3]}]}


def top_panel(id_=4, screen=0):
    return dict(existing(id_, "top", screen), height=36, floating=True, opacity="adaptive",
                items=[{"id": id_ * 10, "type": "custom", "color": "blue"},
                       {"id": id_ * 10 + 1, "type": BOTTOM[-1], "showDate": True}])


class PanelResources(unittest.TestCase):
    def test_clock_family_needs_an_exact_match(self):
        with patch.object(subprocess, "check_output") as match:
            match.return_value = "Noto Sans,Noto Sans Condensed Medium"
            self.assertEqual(panels.clock_family(), "Noto Sans Condensed Medium")
            match.return_value = "Noto Sans,Noto Sans SemiCondensed Medium"
            self.assertEqual(panels.clock_family(), "Noto Sans")
            match.side_effect = FileNotFoundError()
            self.assertEqual(panels.clock_family(), "Noto Sans")

    def test_merge_requires_layout(self):
        with patch.object(sys, "argv", ["install.py", "--merge-panels", "--dry-run"]), \
                patch.object(sys, "stderr"), self.assertRaises(SystemExit) as error:
            install.main()
        self.assertEqual(error.exception.code, 2)

    def test_metadata_and_global_theme(self):
        meta = json.loads((panels.TEMPLATE.parents[1] / "metadata.json").read_text())
        self.assertEqual(meta["KPackageStructure"], "Plasma/LayoutTemplate")
        self.assertEqual(meta["X-Plasma-ContainmentCategories"], ["panel"])
        entry = (panels.SOURCE / "tools/plasma/desktop-layout.js").read_text()
        self.assertIn('loadTemplate("' + meta["KPlugin"]["Id"] + '")', entry)
        for variant in ("light", "dark"):
            package = panels.SOURCE / "plasma/look-and-feel" / ("org.minibota.beryllium." + variant)
            self.assertEqual((package / "contents/layouts/org.kde.plasma.desktop-layout.js").read_text(), entry)
        self.assertNotIn(".remove(", entry)
        for script in (entry, panels.TEMPLATE.read_text()):
            self.assertNotIn("desktops(", script)

    def test_dry_run_and_invalid_state(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(panels, "evaluate") as evaluate:
            state = Path(directory) / "state"
            panels.apply(state, dry_run=True)
            panels.apply(state, merge=True, dry_run=True)
            self.assertFalse(state.exists())
            state.mkdir()
            path = state / "panels.json"
            path.symlink_to(state / "elsewhere")
            with self.assertRaises(ValueError):
                panels.apply(state)
            path.unlink()
            path.write_text(json.dumps({"owner": "invalid()", "old": None, "created": None}))
            with self.assertRaises(ValueError):
                panels.apply(state, restore=True)
            evaluate.assert_not_called()

    def test_panel_font_backup_rejects_unexpected_config_keys(self):
        with tempfile.TemporaryDirectory() as work, patch.object(panels, "evaluate") as evaluate:
            path = Path(work) / panel_fonts.BACKUP
            for clocks in ({"1:2": dict(panel_fonts.CLOCK, extra="bad")},
                           {"1:2": dict(panel_fonts.CLOCK, fontSize="12")},
                           {"arbitrary": panel_fonts.CLOCK}):
                path.write_text(json.dumps({"version": 1, "shell": None, "clocks": clocks}))
                with self.assertRaises(ValueError):
                    panel_fonts.apply(path.parent, restore=True)
            evaluate.assert_not_called()


@unittest.skipUnless(shutil.which("node"), "Requires a JavaScript engine")
class PanelSession(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.state = Path(temp.name)
        self.path = self.state / "panels.json"
        self.bars = [existing(), existing(2, "left"), existing(3, screen=1)]
        self.widgets = WIDGETS
        self.failure = None
        self.visibility = 0
        self.locked = False
        session = patch.object(panels, "evaluate", side_effect=self.evaluate)
        self.addCleanup(session.stop)
        self.session = session.start()

    def evaluate(self, script):
        values = dict(all=self.bars, knownWidgetTypes=self.widgets, locked=self.locked,
                      failure=self.failure, visibilityMode=self.visibility)
        inputs = "".join(f"var {key} = {json.dumps(value)};\n" for key, value in values.items())
        source = inputs + API + "\n" + script + "\n;JSON.stringify([reply,all])"
        output = subprocess.check_output(["node", "-p", source], text=True)
        reply, self.bars = json.loads(output)
        return reply

    def test_primary_bottom_clock_scope_and_rollback(self):
        clock = dict(panel_fonts.DEFAULT, fontFamily="Example", fontWeight=400, fontSize=15,
                     autoFontAndSize=False, showDate=True, use24hFormat=2, id=22, type=BOTTOM[-1])
        self.bars[0]["items"].append(clock)
        self.bars[2]["items"].append(dict(clock, id=23))
        self.bars.append(top_panel())
        before = copy.deepcopy(self.bars)
        saved = panel_fonts._clocks()
        self.assertEqual(list(saved), ["1:22"])
        panel_fonts._clocks({"1:22": panel_fonts.CLOCK})
        self.assertEqual(self.bars[1:], before[1:])
        self.assertEqual(self.bars[0]["items"][-1], dict(clock, **panel_fonts.CLOCK))
        panel_fonts._clocks(saved)
        self.assertEqual(self.bars, before)
        self.bars[0]["locked"] = True
        with self.assertRaisesRegex(ValueError, "Unlock"):
            panel_fonts._clocks({"1:22": panel_fonts.CLOCK})
        self.bars[0].pop("locked")
        with self.assertRaisesRegex(ValueError, "changed"):
            panel_fonts._clocks({"1:24": panel_fonts.CLOCK})
        self.assertEqual(self.bars, before)

    @unittest.skipUnless(shutil.which("kwriteconfig6") and shutil.which("kreadconfig6"), "Requires KDE CLI tools")
    def test_refresh_ui_and_restore_keep_app_fonts_and_clock_format(self):
        self.bars[0]["items"].append(dict(panel_fonts.DEFAULT, id=17, type=BOTTOM[-1], fontStyleName="Light",
                                          showDate=True, showSeconds=1, use24hFormat=1))
        before = copy.deepcopy(self.bars)
        shell = self.state / "plasmashellrc"
        global_config = self.state / "kdeglobals"
        global_config.write_text("[General]\nfont=Example,10\n")
        path = self.state / "beryllium" / panel_fonts.BACKUP
        def run(*args):
            with patch.object(sys, "argv", ["install.py", *args]):
                install.main()
        with patch.dict(os.environ, XDG_CONFIG_HOME=str(self.state), XDG_DATA_HOME=str(self.state / "share"),
                        XDG_STATE_HOME=str(self.state), DBUS_SESSION_BUS_ADDRESS=""), \
                patch.object(panel_fonts.fonts, "_check_families"), patch("os.geteuid", return_value=1000), \
                patch.object(panels, "clock_family", return_value="Noto Sans"):
            run("--refresh-ui", "--dry-run")
            self.session.assert_not_called()
            self.assertFalse(path.exists())
            for original in (None, "Previous,12"):
                shell.write_text("[General]\nother=unchanged\n" + (f"font={original}\n" if original else ""))
                run("--refresh-ui")
                self.assertIn("font=" + panel_fonts.SHELL, shell.read_text())
                self.assertIn("font=Noto Sans,11,-1,5,600,", shell.read_text())
                self.assertEqual(panel_fonts._clocks(), {"1:17": panel_fonts.CLOCK})
                current = self.bars[0]["items"][-1]
                self.assertEqual((current["fontSize"], current["fontWeight"], current["fontStyleName"]),
                                 (48, 500, "Condensed Medium"))
                self.assertEqual((current["showDate"], current["showSeconds"], current["use24hFormat"]),
                                 (True, 1, 1))
                first = path.read_bytes()
                self.assertEqual(json.loads(first)["shell"], original)
                run("--refresh-ui")
                self.assertEqual(path.read_bytes(), first)
                self.bars[0]["items"][-1]["fontSize"] = 36
                run("--refresh-ui")
                self.assertEqual(self.bars[0]["items"][-1]["fontSize"], 36)
                run("--restore-panel-fonts")
                self.assertFalse(path.exists())
                self.assertEqual(self.bars, before)
                self.assertIn("other=unchanged", shell.read_text())
                self.assertEqual([s for s in shell.read_text().splitlines() if s.startswith("font=")],
                                 [f"font={original}"] if original else [])
                self.assertEqual(global_config.read_text(), "[General]\nfont=Example,10\n")

    def test_update_only_migrates_an_owned_default_clock_and_keeps_shell_override(self):
        self.bars = []
        panels.apply(self.state)
        owned = panels.owned_bottom(self.state)
        clock = self.bars[0]["items"][-1]
        clock.update(panel_fonts.DEFAULT, showDate=True, use24hFormat=1)
        saved = self.path.read_bytes()
        with patch.object(panel_fonts.fonts, "_read", return_value={"shell": "Custom,14"}), \
                patch.object(panel_fonts.fonts, "_write") as write, patch.object(panel_fonts.fonts, "_refresh"), \
                patch.object(panel_fonts.fonts, "_check_families"):
            panel_fonts.apply(self.state, preserve=True, bottom=dict(owned, owner="other"))
            self.assertEqual(self.bars[0]["items"][-1], clock)
            panel_fonts.apply(self.state, preserve=True, bottom=owned)
            actual = self.bars[0]["items"][-1]
            self.assertEqual((actual["fontSize"], actual["showDate"], actual["use24hFormat"]), (48, True, 1))
            actual.update(fontSize=23, fontFamily="Custom")
            panel_fonts.apply(self.state, preserve=True, bottom=owned)
            self.assertEqual(self.bars[0]["items"][-1], actual)
            panel_fonts.apply(self.state, restore=True)
            panel_fonts.apply(self.state, preserve=True, bottom=owned)
            self.assertEqual(self.bars[0]["items"][-1], clock)
            write.assert_not_called()
        self.assertEqual(saved, self.path.read_bytes())

    def test_update_preserves_manual_clock_even_without_a_previous_backup(self):
        self.bars = []
        panels.apply(self.state)
        self.bars[0]["items"][-1].update(fontFamily="Example", fontSize=20)
        before = copy.deepcopy(self.bars)
        with patch.object(panel_fonts.fonts, "_read", return_value={"shell": None}), \
                patch.object(panel_fonts.fonts, "_write") as write, patch.object(panel_fonts.fonts, "_check_families"):
            install.update_panels(self.state, "Dark", False)
            write.assert_not_called()
        self.assertEqual(self.bars, before)
        self.assertFalse((self.state / panel_fonts.BACKUP).exists())

    def test_upgrade_legacy_clock_preserves_saved_settings_and_manual_edits(self):
        original = dict(panel_fonts.DEFAULT, fontFamily="Example")
        del original["fontStyleName"]
        path = self.state / panel_fonts.BACKUP
        path.write_text(json.dumps({"version": 1, "shell": None, "clocks": {"1:17": original, "1:18": original}}))
        old = dict(panel_fonts.DEFAULT, id=17, type=BOTTOM[-1], fontFamily="Noto Sans", fontSize=13,
                   fontWeight=600, autoFontAndSize=False, fontStyleName="Light")
        manual = dict(panel_fonts.CLOCK, id=18, type=BOTTOM[-1], showDate=True)
        self.bars[0]["items"].extend([old, manual])
        with patch.object(panel_fonts.fonts, "_check_families"), patch.object(panel_fonts.fonts, "_refresh"), \
                patch.object(panel_fonts.fonts, "_read", return_value={"shell": panel_fonts.SHELL}), \
                patch.object(panels, "clock_family", return_value="Noto Sans Condensed Medium"):
            panel_fonts.apply(self.state)
            self.assertEqual(self.bars[0]["items"][-1], manual)
            self.assertEqual(panel_fonts._clocks()["1:17"], dict(panel_fonts.CLOCK, fontFamily="Noto Sans Condensed Medium"))
            self.assertEqual(json.loads(path.read_text())["clocks"]["1:17"], dict(original, fontStyleName="Light"))
        with patch.object(panel_fonts.fonts, "_read", return_value={"shell": None}), patch.object(panel_fonts.fonts, "_refresh"):
            panel_fonts.apply(self.state, restore=True)
        self.assertEqual(panel_fonts._clocks()["1:17"], dict(original, fontStyleName="Light"))
        self.assertEqual(panel_fonts._clocks()["1:18"], dict(original, fontStyleName="Condensed Medium"))

    def test_installer(self):
        def invoke(*options):
            with patch.object(sys, "argv", ["install.py", *options]):
                install.main()

        before = copy.deepcopy(self.bars)
        data = self.state / "data"
        with patch.dict(os.environ, XDG_STATE_HOME=str(self.state), XDG_DATA_HOME=str(data)), \
                patch("os.geteuid", return_value=1000), patch.object(install, "build_plugins") as build:
            invoke("--layout")
            self.assertTrue((self.state / "beryllium/panels.json").is_file())
            installed = data / panels.TEMPLATE.relative_to(panels.SOURCE)
            self.assertEqual(installed.read_bytes(), panels.TEMPLATE.read_bytes())
            for key in (TOP[0], TOP[-1]):
                package = data / "plasma/plasmoids" / key
                self.assertEqual(json.loads((package / "metadata.json").read_text())["KPlugin"]["Id"], key)
                self.assertTrue((package / "contents/ui/main.qml").is_file())
            self.assertEqual(len(self.bars), len(before) + 1)
            invoke("--restore-layout")
            self.assertEqual(self.bars, before)

            self.bars.append(top_panel())
            before = copy.deepcopy(self.bars)
            invoke("--layout", "--merge-panels")
            self.assertEqual(len(self.bars), len(before))
            self.assertEqual(self.bars[-1]["items"][1:-1], before[-1]["items"])
            self.assertEqual(json.loads((self.state / "beryllium/panels.json").read_text())["version"], 3)
            invoke("--restore-layout")
            self.assertEqual(self.bars, before)
            build.assert_not_called()

    def test_round_trip(self):
        before = copy.deepcopy(self.bars)
        panels.apply(self.state)
        self.assertEqual(self.bars[:-1], before)
        bar = self.bars[-1]
        self.assertEqual((bar["screen"], bar["location"], bar["height"]), (0, "top", 40))
        self.assertFalse(bar["floating"])
        self.assertEqual(bar["opacity"], "opaque")
        self.assertEqual(bar["lengthMode"], "fill")
        self.assertEqual([w["type"] for w in bar["items"]], TOP)
        self.assertTrue(bar["items"][1]["expanding"])
        original = self.path.read_bytes()
        self.assertEqual(json.loads(original)["reuse"], before[0]["id"])
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        panels.apply(self.state)
        self.assertEqual(self.session.call_count, 2)
        self.assertEqual(self.path.read_bytes(), original)
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before)
        self.assertFalse(self.path.exists())

    def test_empty_primary(self):
        self.bars = [existing(3, screen=1), existing(4, "left")]
        before = copy.deepcopy(self.bars)
        with patch.object(panels, "clock_family", return_value="Noto Sans Condensed Medium"):
            panels.apply(self.state)
        self.assertEqual(len(self.bars), 4)
        lower, upper = self.bars[-2:]
        self.assertEqual((lower["screen"], lower["location"], lower["height"]), (0, "bottom", 54))
        self.assertFalse(lower["floating"])
        self.assertEqual([w["type"] for w in lower["items"]], BOTTOM)
        menu, tasks, _, _, clock = lower["items"]
        self.assertEqual(menu["menuLabel"], "")
        self.assertEqual(menu["icon"], "benext-launcher")
        self.assertTrue(tasks["interactiveMute"])
        self.assertTrue(tasks["showOnlyCurrentDesktop"])
        self.assertEqual(tasks["maxTextLines"], 1)
        self.assertEqual(clock["use24hFormat"], 2)
        self.assertEqual({key: clock[key] for key in panel_fonts.CLOCK},
                         dict(panel_fonts.CLOCK, fontFamily="Noto Sans Condensed Medium"))
        self.assertFalse(clock["showDate"])
        self.assertEqual(upper["Owner"], lower["Owner"])
        self.assertNotEqual(lower["id"], upper["id"])
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before)

    def test_reuse_native_task_panel(self):
        self.bars[0]["items"][0]["type"] = "org.kde.plasma.icontasks"
        self.bars[0]["items"].append({"id": 41, "type": "custom", "color": "blue"})
        self.bars[0]["locked"] = True  # Never write settings on a reused panel.
        self.widgets = TOP
        before = copy.deepcopy(self.bars)
        panels.apply(self.state)
        self.assertEqual(self.bars[:-1], before)
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before)

    def test_refresh_existing_layout(self):
        self.bars = []
        data = self.state / "data"
        state = self.state / "beryllium"
        panels.apply(state)
        backup = (state / "panels.json").read_bytes()
        menu = self.bars[0]["items"][0]
        menu.update(icon="start-here-kde-symbolic", menuLabel="Men\u00fa", favorites=["custom.desktop"])
        other = existing(44, "bottom", screen=1)
        other["items"].insert(0, dict(menu, id=440))
        self.bars.append(other)
        expected = copy.deepcopy(self.bars)
        expected[0]["items"][0].update(icon="benext-launcher", menuLabel="")
        style = data / "plasma/desktoptheme/BerylliumLight"
        style.mkdir(parents=True)
        (style / "metadata.json").write_bytes((panels.SOURCE / style.relative_to(data) / "metadata.json").read_bytes())
        with patch.dict(os.environ, XDG_STATE_HOME=str(self.state), XDG_DATA_HOME=str(data)), \
                patch("os.geteuid", return_value=1000), patch.object(install, "build_plugins") as build, \
                patch.object(install.fonts, "apply") as fonts, \
                patch.object(sys, "argv", ["install.py", "--refresh-panels", "--fonts"]):
            install.main()
            fonts.assert_called_once_with(state, dry_run=False)
            install.main()
            self.assertEqual(self.bars, expected)
            self.assertEqual((state / "panels.json").read_bytes(), backup)
            self.assertTrue((style / "widgets/tasks.svg").is_file())
            self.assertFalse((style.parent / "BerylliumDark").exists())
            self.assertTrue((data / "icons/hicolor/scalable/apps/benext-launcher.svg").is_file())
            self.assertTrue((data / "plasma/plasmoids" / TOP[-1] / "contents/ui/main.qml").is_file())
            build.assert_not_called()
        panels.apply(state, restore=True)
        self.assertEqual(self.bars, [other])

    def test_refresh_preserves_custom_launchers_and_ambiguous_panels(self):
        menu = dict(id=19, type=BOTTOM[0], icon="start-here-kde-symbolic", menuLabel="Menu")
        for bottom in ([dict(existing(), items=[dict(menu, icon="custom")])],
                       [dict(existing(), items=[dict(menu, menuLabel="Start")])],
                       [dict(existing(), items=[menu], locked=True)],
                       [dict(existing(), items=[menu]), existing(2)],
                       [dict(existing(), items=[menu, dict(menu, id=33)])], []):
            self.bars = copy.deepcopy(bottom)
            panels.refresh(self.state)
            self.assertEqual(self.bars, bottom)
            self.assertFalse(self.path.exists())

    def test_merge_round_trip(self):
        # A merge never writes to the bottom panel or any other display.
        self.bars[0].update(locked=True, items=[])
        self.bars.extend([top_panel(5, screen=1), top_panel()])
        before = copy.deepcopy(self.bars)
        panels.apply(self.state, merge=True)
        merged = copy.deepcopy(self.bars)
        upper = merged[-1]
        first, *middle, last = upper["items"]
        self.assertEqual(merged[:-1], before[:-1])
        self.assertEqual(dict(upper, items=middle), before[-1])
        self.assertEqual([first["type"], last["type"]], [TOP[0], TOP[-1]])
        backup = json.loads(self.path.read_text())
        self.assertRegex(backup["owner"], r"^[0-9a-f]{32}$")
        for item in (first, last):
            self.assertEqual(item["Owner"], backup["owner"])
        self.assertEqual(backup, dict(version=3, owner=backup["owner"], target=upper["id"],
                                     bottom=before[0]["id"], plugins=[TOP[0], TOP[-1]],
                                     created=[{"id": w["id"], "type": w["type"]} for w in (first, last)]))
        panels.apply(self.state, merge=True)
        self.assertEqual(self.bars, merged)
        self.assertEqual(json.loads(self.path.read_text()), backup)
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before)
        self.assertFalse(self.path.exists())

    def test_merge_empty_top_includes_spacer(self):
        self.bars.append(dict(top_panel(), items=[]))
        before = copy.deepcopy(self.bars)
        panels.apply(self.state, merge=True)
        items = self.bars[-1]["items"]
        self.assertEqual([w["type"] for w in items], TOP)
        self.assertTrue(items[1]["expanding"])
        self.assertEqual(json.loads(self.path.read_text())["plugins"], TOP)
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before)

    def test_merge_preserves_manual_widgets(self):
        self.bars.append(top_panel())
        self.bars[-1]["items"].insert(0, {"type": TOP[0], "id": 45, "showNames": True})
        before = copy.deepcopy(self.bars)
        panels.apply(self.state, merge=True)
        items = self.bars[-1]["items"]
        self.assertEqual(items[:-1], before[-1]["items"])
        self.assertEqual(items[-1]["type"], TOP[-1])
        self.assertEqual(json.loads(self.path.read_text())["plugins"], [TOP[-1]])
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before)

        self.bars[-1]["items"].append({"type": TOP[-1], "id": 46})
        before = copy.deepcopy(self.bars)
        panels.apply(self.state, merge=True)
        self.assertEqual(self.bars, before)
        self.assertFalse(self.path.exists())

    def test_merge_verifies_all_markers_before_removing_any_widgets(self):
        self.bars.append(top_panel())
        panels.apply(self.state, merge=True)
        self.bars[-1]["items"][-1]["Owner"] = "manual"
        before = copy.deepcopy(self.bars)
        with self.assertRaises(ValueError):
            panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before)
        self.assertTrue(self.path.exists())

    def test_merge_restore_keeps_later_user_edits(self):
        self.bars.append(top_panel())
        expected = copy.deepcopy(self.bars)
        panels.apply(self.state, merge=True)
        for top in (self.bars[-1], expected[-1]):
            top["height"] = 48
            top["items"].insert(0, {"type": "custom", "id": 80})
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, expected)

    def test_merge_rejects_locked_or_ambiguous_targets(self):
        for bars in ([existing()], [top_panel()], [existing(), top_panel(screen=1)],
                     [existing(), top_panel(), top_panel(5)], [existing(), existing(2), top_panel()],
                     [existing(), dict(top_panel(), locked=True)],
                     [existing(), dict(top_panel(), type="custom")],
                     [dict(existing(), type="custom"), top_panel()]):
            with self.subTest(bars=bars):
                self.bars = copy.deepcopy(bars)
                with self.assertRaises(ValueError):
                    panels.apply(self.state, merge=True)
                self.assertEqual(self.bars, bars)
                self.assertFalse(self.path.exists())

        self.bars = [existing(), top_panel()]
        self.locked = True
        with self.assertRaises(ValueError):
            panels.apply(self.state, merge=True)
        self.assertEqual(self.bars, [existing(), top_panel()])
        self.assertFalse(self.path.exists())

    def test_merge_creation_failure_rolls_back_only_new_widgets(self):
        for top, failure in ((top_panel(), TOP[-1]), (dict(top_panel(), items=[]), TOP[1])):
            with self.subTest(failure=failure):
                self.bars = [existing(), copy.deepcopy(top)]
                self.failure = failure
                with self.assertRaises(ValueError):
                    panels.apply(self.state, merge=True)
                self.assertEqual(self.bars, [existing(), top])
                self.assertIsNone(json.loads(self.path.read_text())["created"])
                panels.apply(self.state, restore=True)
                self.assertFalse(self.path.exists())
                self.assertEqual(self.bars, [existing(), top])

    def test_never_remove_modified_or_unmarked_panel(self):
        self.bars = []
        panels.apply(self.state)
        original = copy.deepcopy(self.bars)
        bar = self.bars[-1]
        for altered in (dict(bar, Owner="manual"), dict(bar, screen=1), dict(bar, locked=True),
                        dict(bar, location="left"), dict(bar, items=bar["items"] + [{"id": 88, "type": "custom"}])):
            self.bars[-1] = altered
            with self.assertRaises(ValueError):
                panels.apply(self.state, restore=True)
            self.assertTrue(self.path.exists())
            self.assertEqual(self.bars, [original[0], altered])
        self.bars.pop()  # User manually removed one of the two panels.
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, [])

    def test_no_room_locked_or_missing_plugin(self):
        for bars in ([existing(), existing(2, "top")], [existing(), existing(2)],
                     [dict(existing(), items=[])], [dict(existing(), Owner="manual")]):
            self.bars = copy.deepcopy(bars)
            with self.assertRaises(ValueError):
                panels.apply(self.state)
            self.assertEqual(self.bars, bars)
            self.assertFalse(self.path.exists())
        self.bars = []
        self.locked = True
        with self.assertRaises(ValueError):
            panels.apply(self.state)
        self.locked = False
        for missing in (TOP[0], TOP[-1], BOTTOM[0]):
            self.widgets = [key for key in WIDGETS if key != missing]
            with self.assertRaisesRegex(ValueError, "log out"):
                panels.apply(self.state)
            self.assertFalse(self.path.exists())
            self.assertFalse(self.bars)

    def test_lost_confirmation_and_duplicate(self):
        panels.apply(self.state)
        snapshot = json.loads(self.path.read_text())
        self.path.write_text(json.dumps(dict(snapshot, created=None)))
        with self.assertRaisesRegex(ValueError, "unconfirmed"):
            panels.apply(self.state)
        before = copy.deepcopy(self.bars)
        with self.assertRaises(ValueError):
            panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before)
        self.path.write_text(json.dumps(snapshot))
        self.bars.append(dict(self.bars[-1], id=55))
        with self.assertRaises(ValueError):
            panels.apply(self.state, restore=True)
        self.assertEqual(len(self.bars), len(before) + 1)
        self.assertTrue(self.path.exists())

    def test_plan_changed(self):
        plan = panels._call("plan", {})
        self.bars[0]["id"] = 80
        before = copy.deepcopy(self.bars)
        with self.assertRaisesRegex(ValueError, "changed"):
            panels._call("install", dict(version=2, owner="a" * 32, reuse=plan["reuse"], created=None))
        self.assertEqual(self.bars, before)

    def test_failed_widget_creation(self):
        for bars, failed in (([existing()], TOP[0]), ([], TOP[-1]), ([], BOTTOM[1])):
            self.bars = copy.deepcopy(bars)
            self.failure = failed
            with self.assertRaises(ValueError):
                panels.apply(self.state)
            self.assertEqual(self.bars, bars)
            self.assertIsNone(json.loads(self.path.read_text())["created"])
            panels.apply(self.state, restore=True)
            self.assertEqual(self.bars, bars)

    def test_manual_template_does_not_move_or_duplicate_panels(self):
        for bars in ([], [existing()], [existing(1, "top")]):
            self.bars = copy.deepcopy(bars)
            for _ in range(2):
                self.evaluate(panels.TEMPLATE.read_text())
            self.assertEqual(self.bars[:len(bars)], bars)
            if bars and bars[0]["location"] == "top":
                self.assertEqual(self.bars, bars)
            else:
                self.assertEqual(len(self.bars), 2)
                self.assertEqual(self.bars[-1]["location"], "top")
                self.assertEqual(self.bars[-1]["Owner"], "manual")

    def test_manual_missing_components_leave_a_native_fallback(self):
        self.widgets = BOTTOM
        self.bars = []
        self.evaluate(panels.TEMPLATE.read_text())
        self.assertEqual(self.bars, [{"template": "org.kde.plasma.desktop.defaultPanel"}])

    def test_legacy_restore(self):
        owner = "a" * 32
        self.bars = [dict(existing(), location="top", hiding="autohide"), dict(existing(8), Owner=owner)]
        snapshot = dict(owner=owner, old=dict(id=1, hiding="windowsgobelow"),
                        created=dict(id=8, widgets=[13, 14]))
        self.path.write_text(json.dumps(snapshot))
        before = copy.deepcopy(self.bars)
        with self.assertRaisesRegex(ValueError, "--restore-layout"):
            panels.apply(self.state)
        self.assertEqual(self.bars, before)
        self.bars.append(existing(55))
        with self.assertRaises(ValueError):
            panels.apply(self.state, restore=True)
        self.assertTrue(self.path.exists())
        self.bars.pop()
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, [dict(existing(), hiding="windowsgobelow")])
        self.assertFalse(self.path.exists())

    def test_legacy_windows_go_below_in_plasma_63(self):
        # The JS getter reported "none" for this mode, while KConfig held 3.
        self.visibility = 3
        self.bars = [dict(existing(), hiding="none")]
        self.path.write_text(json.dumps(dict(owner="b" * 32, old=dict(id=1, hiding="windowsgobelow"),
                                             created=None)))
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, [dict(existing(), hiding="windowsgobelow")])

    def test_corrupt_backup_does_not_reach_plasma(self):
        for reuse, created in ((1, [{"id": 1, "edge": "top", "widgets": [3]}]),
                               (None, [{"id": 8, "edge": "top", "widgets": [3]}]),
                               (1, [{"id": 8, "edge": "top", "widgets": [3, 3]}])):
            self.path.write_text(json.dumps(dict(version=2, reuse=reuse, owner="a" * 32, created=created)))
            with self.assertRaises(ValueError):
                panels.apply(self.state, restore=True)
            self.session.assert_not_called()
