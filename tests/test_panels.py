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
from beryllium import panels
import install

API = """
var reply = null
function print(value) { if (value[0] === "{") reply = JSON.parse(value) }
function loadTemplate(key) { all.push({template:key}) }
function ConfigFile() {
    this.readEntry = function () { return visibilityMode }
}
function attach(p) {
    p.readConfig = function (key, fallback) { return p[key] || fallback }
    p.writeConfig = function (key, value) { p[key] = value }
    p.widgets = function () { return p.items }
    p.addWidget = function (type) {
        if (type === failure) return null
        var item = {id: p.id * 100 + p.items.length, type: type}
        item.writeConfig = function (key, value) { item[key] = value }
        p.items.push(item)
        return item
    }
    p.remove = function () { all.splice(all.indexOf(p), 1) }
    Object.defineProperty(p, "currentConfigGroup", {enumerable: false, writable: true})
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


class PanelResources(unittest.TestCase):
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

    def test_installer(self):
        def invoke(option):
            with patch.object(sys, "argv", ["install.py", option]):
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
        panels.apply(self.state)
        self.assertEqual(len(self.bars), 4)
        lower, upper = self.bars[-2:]
        self.assertEqual((lower["screen"], lower["location"], lower["height"]), (0, "bottom", 54))
        self.assertFalse(lower["floating"])
        self.assertEqual([w["type"] for w in lower["items"]], BOTTOM)
        menu, tasks, _, _, clock = lower["items"]
        self.assertEqual(menu["menuLabel"], "Menú")
        self.assertTrue(tasks["interactiveMute"])
        self.assertTrue(tasks["showOnlyCurrentDesktop"])
        self.assertEqual(tasks["maxTextLines"], 1)
        self.assertEqual(clock["use24hFormat"], 2)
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
            with self.assertRaisesRegex(ValueError, "cierra la sesión"):
                panels.apply(self.state)
            self.assertFalse(self.path.exists())
            self.assertFalse(self.bars)

    def test_lost_confirmation_and_duplicate(self):
        panels.apply(self.state)
        snapshot = json.loads(self.path.read_text())
        self.path.write_text(json.dumps(dict(snapshot, created=None)))
        with self.assertRaisesRegex(ValueError, "sin confirmar"):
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
        with self.assertRaisesRegex(ValueError, "cambió"):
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
