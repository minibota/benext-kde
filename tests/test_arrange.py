"""Exercise the actual optional KWin script with an isolated fake workspace."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest


PACKAGE = Path(__file__).resolve().parents[1] / "kwin/scripts/benext-arrange"
MAIN = PACKAGE / "contents/code/main.js"


class ArrangeTest(unittest.TestCase):
    def test_metadata(self):
        data = json.loads((PACKAGE / "metadata.json").read_text())
        self.assertEqual(data["KPackageStructure"], "KWin/Script")
        self.assertEqual(data["KPlugin"]["Id"], PACKAGE.name)
        self.assertFalse(data["KPlugin"]["EnabledByDefault"])
        self.assertEqual(PACKAGE / "contents" / data["X-Plasma-MainScript"], MAIN)

    @unittest.skipUnless(shutil.which("node"), "requires Node.js")
    def test_shortcuts(self):
        subprocess.run(["node", "-e", FIXTURE, str(MAIN)], check=True, timeout=8)


FIXTURE = r"""
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const output = {}, desktop = {}, keys = {};
const original = {x: 1160, y: 120, width: 802, height: 533};
const work = {x: 1100, y: 50, width: 1500, height: 900};
let removed;
const workspace = {
    activeScreen: output, currentDesktop: desktop, currentActivity: "work",
    stackingOrder: [], windowRemoved: {connect(f) { removed = f; }},
    clientArea(mode, screen, desk) {
        assert.equal(mode, 2);
        assert.equal(screen, output);
        assert.equal(desk, desktop);
        return work;
    }
};
function add(extra = {}) {
    const w = {
        internalId: "w" + workspace.stackingOrder.length,
        output, desktops: [desktop], activities: [],
        normalWindow: true, managed: true, moveable: true, resizeable: true,
        frameGeometry: {...original},
        get clientGeometry() {
            const r = this.frameGeometry;
            return {x:r.x + 2, y:r.y + 32, width:r.width - 4, height:r.height - 34};
        },
        minSize: {width: 80, height: 60}, maxSize: {width: 1e5, height: 1e5},
        ...extra
    };
    workspace.stackingOrder.push(w);
    return w;
}
const a = add(), b = add({activities: ["work"]});
const ignored = [
    {output:{}}, {desktops:[{}]}, {desktops:[]}, {activities:["other"]}, {minimized:true},
    {modal:true}, {transient:true}, {keepAbove:true}, {keepBelow:true}, {resizeable:false},
    {moveable:false}, {maximizeMode:3}, {tile:{}}, {fullScreen:true}, {deleted:true},
    {normalWindow:false}, {skipTaskbar:true}, {hidden:true}, {move:true}, {resize:true}
].map(add);
vm.runInNewContext(fs.readFileSync(process.argv[1], "utf8"), {
    callDBus(...args) { assert.equal(args[3], "toggleFocus"); },
    workspace, KWin: {MaximizeArea:2},
    registerShortcut(name, label, sequence, callback) {
        assert.match(sequence, /^Meta\+Ctrl\+Alt\+[TDSNRF]$/);
        keys[sequence.slice(-1)] = callback;
    }
});
assert.equal(Object.keys(keys).length, 6);
keys.F();
assert.deepEqual(a.frameGeometry, original);
keys.T();
assert.equal(a.frameGeometry.x, 1108);
assert.equal(a.frameGeometry.y, 58);
assert.equal(b.frameGeometry.x - a.frameGeometry.x - a.frameGeometry.width, 8);
assert.equal(b.frameGeometry.x + b.frameGeometry.width, 2592);
keys.D();
assert.equal(b.frameGeometry.x + b.frameGeometry.width, 2592 - 410);
keys.S();
assert.ok(b.frameGeometry.y - a.frameGeometry.y >= 32);
assert.ok(b.frameGeometry.y + b.frameGeometry.height <= 942);
keys.N();
assert.equal(workspace.activeWindow, a);
assert.ok(a.frameGeometry.y > b.frameGeometry.y);
keys.R();
for (const w of [a, b]) assert.deepEqual({...w.frameGeometry}, original);
for (const w of ignored) assert.deepEqual(w.frameGeometry, original);

// Abort the entire operation when even one window cannot fit.
b.minSize.width = 1483;
keys.T();
assert.deepEqual({...a.frameGeometry}, original);
assert.deepEqual({...b.frameGeometry}, original);
b.minSize.width = 80;
a.maxSize.width = 290;
keys.T();
assert.equal(a.frameGeometry.width, 294);
removed(a);
keys.R();
assert.equal(a.frameGeometry.width, 294);
assert.deepEqual({...b.frameGeometry}, original);
"""
