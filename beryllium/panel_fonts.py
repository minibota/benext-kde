"""Reversible Plasma Shell and primary bottom Digital Clock typography."""
import json
import os
import re
import subprocess
import tempfile

from . import fonts, panels
from .wallpaper import write_backup

# The stock Task Manager uses a PlasmaComponents.Label. Its font comes from
# the application font, with plasmashellrc taking precedence over kdeglobals.
SHELL = fonts._font(11, weight=600)
DEFAULT = {"fontFamily": "", "fontWeight": 50, "fontSize": 10, "italicText": False, "autoFontAndSize": True}
CLOCK = {"fontFamily": "Noto Sans", "fontWeight": 600, "fontSize": 13, "italicText": False, "autoFontAndSize": False}
BACKUP = "panel-fonts.json"

# Only Plasma writes its running applet configuration. Limit both the widget
# identity and keys, including on restore. Ignore other panels and displays.
_SCRIPT = """
(function (defaults, target) {
    var values = {}, widgets = {}
    function read(w) {
        var config = {}
        Object.keys(defaults).forEach(function (key) {
            config[key] = w.readConfig(key, defaults[key])
        })
        return config
    }
    try {
        panels().forEach(function (p) {
            if (p.screen !== 0 || p.location !== "bottom" || p.type !== "org.kde.panel") return
            p.widgets().forEach(function (w) {
                if (w.type !== "org.kde.plasma.digitalclock") return
                var id = p.id + ":" + w.id
                if (target && !target[id]) return
                if (locked || p.locked || w.locked) throw new Error("Unlock the panel to update its clock.")
                w.currentConfigGroup = ["General"]
                widgets[id] = w
                values[id] = read(w)
            })
        })
        if (target) {
            Object.keys(target).forEach(function (id) {
                if (!widgets[id]) throw new Error("The bottom clock changed. The backup has been kept.")
            })
            Object.keys(target).forEach(function (id) {
                var w = widgets[id]
                Object.keys(defaults).forEach(function (key) {
                    if (values[id][key] !== target[id][key]) w.writeConfig(key, target[id][key])
                })
                values[id] = read(w)
            })
        }
        print(JSON.stringify({clocks: values}))
    } catch (e) {
        print(JSON.stringify({error: e.message || String(e)}))
    }
})(%s, %s)
"""


def _valid_clocks(clocks):
    return isinstance(clocks, dict) and all(
        re.fullmatch(r"[1-9][0-9]*:[1-9][0-9]*", key) and isinstance(config, dict)
        and config.keys() == DEFAULT.keys()
        and all(type(value) is type(DEFAULT[name]) for name, value in config.items())
        and len(config["fontFamily"]) <= 4096 and 0 <= config["fontSize"] <= 4096
        and 0 <= config["fontWeight"] <= 1000 for key, config in clocks.items())


def _clocks(target=None):
    try:
        result = panels.evaluate(_SCRIPT % (json.dumps(DEFAULT), json.dumps(target)))
    except (OSError, ValueError, SyntaxError, TypeError, subprocess.SubprocessError) as err:
        raise ValueError("Could not reach Plasma Shell. Run this in the Plasma desktop session.") from err
    if isinstance(result, dict) and "error" in result:
        raise ValueError(result["error"])
    if not isinstance(result, dict) or not _valid_clocks(result.get("clocks")):
        raise ValueError("Invalid clock settings from Plasma.")
    if target is not None and result["clocks"] != target:
        raise ValueError("Plasma could not confirm the clock typography.")
    return result["clocks"]


def _validate(data):
    if (not isinstance(data, dict) or set(data) != {"version", "shell", "clocks"}
            or type(data["version"]) is not int or data["version"] != 1
            or not _valid_clocks(data["clocks"])
            or not (data["shell"] is None or isinstance(data["shell"], str)
                    and len(data["shell"]) <= 4096 and data["shell"].isprintable())):
        raise ValueError("Invalid panel font backup.")
    return data


def apply(state, *, restore=False, dry_run=False):
    path = state / BACKUP
    if restore and not path.exists() and not path.is_symlink():
        return
    if dry_run:
        print("Dry run: restore the Plasma and clock fonts." if restore else
              "Dry run: Noto Sans Semibold 11 pt for Plasma and 13 pt for the primary bottom clock.")
        return
    with panels._locked(state), tempfile.TemporaryDirectory() as empty:
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError("The panel font backup must be a regular file.")
        saved = _validate(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else None
        if restore and not saved:
            return
        if not restore:
            fonts._check_families(("Noto Sans",))
        local = dict(os.environ, XDG_CONFIG_DIRS=empty)
        before = fonts._read(local, ["shell"])["shell"]
        clocks = _clocks()
        if not saved:
            saved = {"version": 1, "shell": before, "clocks": clocks.copy()}
            write_backup(path, _validate(saved))
        elif not restore and clocks.keys() - saved["clocks"].keys():
            saved["clocks"] = {**clocks, **saved["clocks"]}
            write_backup(path, saved)
        shell = saved["shell"] if restore else SHELL
        target = ({key: saved["clocks"][key] for key in clocks if key in saved["clocks"]}
                  if restore else dict.fromkeys(clocks, CLOCK))
        original = {key: clocks[key] for key in target}
        updating_clocks = False
        try:
            if shell != before:
                fonts._write("shell", shell, local)
                if fonts._read(local, ["shell"])["shell"] != shell:
                    raise ValueError("Plasma could not confirm its font setting.")
            if target != original:
                updating_clocks = True
                _clocks(target)
        except (OSError, ValueError, subprocess.SubprocessError):
            if shell != before:
                fonts._write("shell", before, local)
            if updating_clocks:
                _clocks(original)
            raise
        if restore:
            missing = saved["clocks"].keys() - clocks.keys()
            if missing:
                print("Some saved clocks are no longer on the primary bottom panel. Backup retained at", path)
            else:
                path.unlink()
        fonts._refresh()
        if restore:
            print("Previous Plasma font restored. Digital clocks restored:", len(target))
        else:
            print("Plasma: Noto Sans Semibold 11 pt. Bottom clocks set to 13 pt:", len(target))
        if not restore and not target:
            print("No Digital Clock found on the primary bottom panel. Other clocks are unchanged.")
