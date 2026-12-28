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
function print(value) { reply = JSON.parse(value) }
function ConfigFile() {
    this.readEntry = function () { return visibilityMode }
}
function attach(p) {
    p.readConfig = function (key, fallback) { return p[key] || fallback }
    p.writeConfig = function (key, value) { p[key] = value }
    p.widgets = function () { return p.items }
    p.addWidget = function (type) {
        if (type === failure) return null
        var item = {id: 20 + p.items.length, type: type}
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
    var p = attach({id: 9, type: "org.kde.panel", screen: 1, items: []})
    all.push(p)
    return p
}
"""

WIDGETS = ["org.kde.plasma." + suffix for suffix in (
    "kickoff", "taskmanager", "marginsseparator", "systemtray", "digitalclock")]


def existing(id_=1, edge="bottom", screen=0):
    return {"id": id_, "type": "org.kde.panel", "location": edge,
            "screen": screen, "hiding": "dodgewindows", "items": [{"id": 13, "type": "custom"}]}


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
        for script in (entry, panels.TEMPLATE.read_text()):
            self.assertNotIn(".remove(", script)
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
            self.assertEqual(len(self.bars), len(before) + 1)
            invoke("--restore-layout")
            self.assertEqual(self.bars, before)
            build.assert_not_called()

    def test_round_trip(self):
        before = copy.deepcopy(self.bars)
        panels.apply(self.state)
        self.assertEqual(self.bars[:-1], [dict(before[0], location="top", hiding="autohide"), *before[1:]])
        bar = self.bars[-1]
        self.assertEqual((bar["screen"], bar["location"], bar["height"]), (0, "bottom", 54))
        self.assertFalse(bar["floating"])
        self.assertEqual([w["type"] for w in bar["items"]], WIDGETS)
        menu, tasks, _, _, clock = bar["items"]
        self.assertEqual(menu["menuLabel"], "Menú")
        self.assertTrue(tasks["interactiveMute"])
        self.assertEqual(tasks["maxTextLines"], 1)
        self.assertEqual(clock["use24hFormat"], 2)
        self.assertFalse(clock["showDate"])
        original = self.path.read_bytes()
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        panels.apply(self.state)
        self.assertEqual(self.session.call_count, 2)
        self.assertEqual(self.path.read_bytes(), original)
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before)
        self.assertFalse(self.path.exists())

    def test_windows_go_below_in_plasma_63(self):
        # The JS getter returned "none" for this mode, while KConfig held 3.
        self.bars = [dict(existing(), hiding="none")]
        self.visibility = 3
        panels.apply(self.state)
        self.assertEqual(json.loads(self.path.read_text())["old"]["hiding"], "windowsgobelow")
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, [dict(existing(), hiding="windowsgobelow")])

    def test_empty_primary(self):
        self.bars = [existing(3, screen=1)]
        panels.apply(self.state)
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, [existing(3, screen=1)])

    def test_never_remove_modified_or_unmarked_panel(self):
        panels.apply(self.state)
        bar = self.bars[-1]
        for altered in (dict(bar, Owner="manual"), dict(bar, screen=1),
                        dict(bar, items=bar["items"] + [{"id": 88, "type": "custom"}])):
            self.bars[-1] = altered
            with self.assertRaises(ValueError):
                panels.apply(self.state, restore=True)
            self.assertTrue(self.path.exists())
            self.assertEqual(self.bars[-1], altered)
            self.assertEqual(self.bars[0]["location"], "top")
        self.bars.pop()  # User manually removed the panel.
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars[0], existing())

    def test_no_room_locked_or_missing_plugin(self):
        for bars in ([existing(), existing(2, "top")], [existing(), existing(2)],
                     [dict(existing(), locked=True)], [dict(existing(), Owner="manual")]):
            self.bars = copy.deepcopy(bars)
            with self.assertRaises(ValueError):
                panels.apply(self.state)
            self.assertEqual(self.bars, bars)
            self.assertFalse(self.path.exists())
        self.bars = []
        self.widgets = WIDGETS[:-1]
        with self.assertRaises(ValueError):
            panels.apply(self.state)
        self.assertFalse(self.path.exists())
        self.assertFalse(self.bars)

    def test_lost_confirmation_and_blocked_edge(self):
        panels.apply(self.state)
        snapshot = json.loads(self.path.read_text())
        self.path.write_text(json.dumps(dict(snapshot, created=None)))
        before = copy.deepcopy(self.bars)
        with self.assertRaises(ValueError):
            panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before)
        self.path.write_text(json.dumps(snapshot))
        self.bars.append(existing(55))
        with self.assertRaises(ValueError):
            panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before + [existing(55)])
        self.assertTrue(self.path.exists())

    def test_failed_widget_creation(self):
        before = copy.deepcopy(self.bars)
        self.failure = WIDGETS[1]
        with self.assertRaises(ValueError):
            panels.apply(self.state)
        self.assertEqual(self.bars, before)
        self.assertIsNone(json.loads(self.path.read_text())["created"])
        panels.apply(self.state, restore=True)
        self.assertEqual(self.bars, before)

    def test_manual_template_does_not_move_or_duplicate_panels(self):
        before = copy.deepcopy(self.bars)
        for _ in range(2):
            self.evaluate(panels.TEMPLATE.read_text())
        self.assertEqual(self.bars[:-1], before)
        self.assertEqual(self.bars[-1]["location"], "top")
        self.assertEqual(self.bars[-1]["Owner"], "manual")
