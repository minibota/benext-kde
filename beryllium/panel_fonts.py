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
SHELL = fonts._font(11, weight=500)
PREVIOUS_SHELL = fonts._font(11, weight=600)
DEFAULT = {"fontFamily": "", "fontStyleName": "", "fontWeight": 50, "fontSize": 10,
           "italicText": False, "autoFontAndSize": True}
CLOCK = {"fontFamily": "Noto Sans", "fontStyleName": "Condensed Medium", "fontWeight": 500,
         "fontSize": 48, "italicText": False, "autoFontAndSize": False}
BACKUP = "panel-fonts.json"
RESTORED = "panel-fonts-restored"

# Only Plasma writes its running applet configuration. Limit both the widget
# identity and keys, including on restore. Ignore other panels and displays.
_SCRIPT = """
(function (defaults, target, owner) {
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
            if (owner) {
                p.currentConfigGroup = ["Beryllium"]
                if (p.readConfig("Owner", "") !== owner) return
            }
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
})(%s, %s, %s)
"""


def _valid_clocks(clocks, *, backup=False):
    # Earlier backups predate style selection. Never invent their missing style.
    required = DEFAULT.keys() - ({"fontStyleName"} if backup else set())
    return isinstance(clocks, dict) and all(
        re.fullmatch(r"[1-9][0-9]*:[1-9][0-9]*", key) and isinstance(config, dict)
        and required <= config.keys() <= DEFAULT.keys()
        and all(type(value) is type(DEFAULT[name]) for name, value in config.items())
        and len(config["fontFamily"]) <= 4096 and len(config.get("fontStyleName", "")) <= 4096
        and 0 <= config["fontSize"] <= 4096
        and 0 <= config["fontWeight"] <= 1000 for key, config in clocks.items())


def _clocks(target=None, *, owner=None):
    try:
        result = panels.evaluate(_SCRIPT % (json.dumps(DEFAULT), json.dumps(target), json.dumps(owner)))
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
            or not _valid_clocks(data["clocks"], backup=True)
            or not (data["shell"] is None or isinstance(data["shell"], str)
                    and len(data["shell"]) <= 4096 and data["shell"].isprintable())):
        raise ValueError("Invalid panel font backup.")
    return data


def apply(state, *, restore=False, dry_run=False, preserve=False, bottom=None):
    path = state / BACKUP
    if preserve and (state / RESTORED).exists() and not path.exists():
        print("Keeping the restored Plasma and clock fonts.")
        return
    if restore and not path.exists() and not path.is_symlink():
        return
    if dry_run:
        if preserve:
            print("Dry run: migrate default BeNext task and clock fonts. Keep manual font choices.")
            return
        print("Dry run: restore the Plasma and clock fonts." if restore else
              "Dry run: Noto Sans Medium 11 pt for Plasma and Noto Sans Condensed Medium "
              f"up to {CLOCK['fontSize']} pt for the primary bottom clock.")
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
        owner = bottom["owner"] if preserve and bottom else None
        clocks = _clocks(owner=owner)
        shell = saved["shell"] if restore else SHELL
        if preserve:
            # Only migrate the exact old preset with a separate pre-BeNext backup.
            # A clock-only backup can also exist with an untouched personal font.
            owned = saved and before == PREVIOUS_SHELL and saved["shell"] != before
            inherited = (not saved and before is None and (state / "fonts.json").is_file()
                         and fonts._read(local, ["font"])["font"] == fonts.FONTS["font"])
            if not (owned or inherited):
                shell = before
        if not saved:
            saved = {"version": 1, "shell": before, "clocks": {}}
        snapshots = saved["clocks"]
        if restore:
            target = {key: {**current, **snapshots[key]} for key, current in clocks.items() if key in snapshots}
        else:
            preset = dict(CLOCK, fontFamily=panels.clock_family())
            target = {}
            save_backup = not path.exists()
            for key, current in clocks.items():
                # Upgrade the old BeNext preset, but respect manual edits on subsequent runs.
                old_preset = (current["fontFamily"] == "Noto Sans" and current["fontSize"] == 13
                              and current["fontWeight"] == 600 and not current["italicText"])
                if preserve:
                    bar, widget = map(int, key.split(":"))
                    original = (bottom and bar == bottom["id"] and widget in bottom["widgets"]
                                and key not in snapshots and current == DEFAULT)
                    legacy = old_preset and key in snapshots and "fontStyleName" not in snapshots[key]
                    if not (original or legacy):
                        continue
                if key in snapshots and not current["autoFontAndSize"] and not old_preset:
                    continue
                target[key] = preset
                if key not in snapshots or "fontStyleName" not in snapshots[key]:
                    snapshots[key] = {**current, **snapshots.get(key, {})}
                    save_backup = True
            if preserve and shell == before and not target:
                print("Plasma and clock fonts unchanged.")
                return
            if save_backup:
                write_backup(path, _validate(saved))
        original = {key: clocks[key] for key in target}
        updating_clocks = False
        try:
            if shell != before:
                fonts._write("shell", shell, local)
                if fonts._read(local, ["shell"])["shell"] != shell:
                    raise ValueError("Plasma could not confirm its font setting.")
            if target != original:
                updating_clocks = True
                _clocks(target, owner=owner)
        except (OSError, ValueError, subprocess.SubprocessError):
            if shell != before:
                fonts._write("shell", before, local)
            if updating_clocks:
                _clocks(original, owner=owner)
            raise
        if restore:
            missing = saved["clocks"].keys() - clocks.keys()
            if missing:
                print("Some saved clocks are no longer on the primary bottom panel. Backup retained at", path)
            else:
                write_backup(state / RESTORED, True)
                path.unlink()
        fonts._refresh()
        if restore:
            print("Previous Plasma font restored. Digital clocks restored:", len(target))
        else:
            print("Plasma: Noto Sans Medium 11 pt." if shell == SHELL else "Kept the current Plasma font.")
            if target:
                print(f"Bottom clocks set to Noto Sans Condensed Medium, up to {CLOCK['fontSize']} pt:", len(target))
            if clocks.keys() - target.keys():
                print("Kept existing manual clock settings:", len(clocks) - len(target))
        if not restore and not clocks:
            print("No Digital Clock found on the primary bottom panel. Other clocks are unchanged.")
