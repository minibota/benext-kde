"""Apply the preview typography with KDE's six font settings and preserve local overrides."""
import json
import os
import secrets
import shutil
import subprocess
import tempfile

from .panels import _locked
from .wallpaper import write_backup


def _font(points, family="Noto Sans", weight=400):
    # Qt 6 QFont::toString, with point size, no pixel override and OpenType weight.
    return f"{family},{points},-1,5,{weight},0,0,0,0,0,0,0,0,0,0,1"


FONTS = {
    "font": _font(11),
    "menuFont": _font(11),
    "toolBarFont": _font(11),
    "smallestReadableFont": _font(10),
    "fixed": _font(13.5, "Noto Sans Mono"),
    "activeFont": _font(12, weight=600),
}


def _validate(data):
    if (not isinstance(data, dict) or set(data) != {"version", "values"}
            or type(data["version"]) is not int or data["version"] != 1
            or not isinstance(data["values"], dict) or data["values"].keys() != FONTS.keys()
            or not all(v is None or (isinstance(v, str) and len(v) <= 4096 and v.isprintable())
                       for v in data["values"].values())):
        raise ValueError("Invalid font settings backup.")
    return data["values"]


def _check_families(families=("Noto Sans", "Noto Sans Mono")):
    if not shutil.which("fc-match"):
        raise ValueError("Install fontconfig to verify the BeNext font families.")
    missing = []
    for family in families:
        names = subprocess.check_output(["fc-match", "--format=%{family}", family], text=True)
        if family.casefold() not in {name.strip().casefold() for name in names.split(",")}:
            missing.append(family)
    if missing:
        raise ValueError("Missing fonts: " + ", ".join(missing) + ". On Fedora, run "
                         "sudo dnf install google-noto-sans-vf-fonts google-noto-sans-mono-vf-fonts")


def _args(key):
    if key == "shell":
        return ["--file", "plasmashellrc", "--group", "General", "--key", "font"]
    return ["--file", "kdeglobals", "--group", "WM" if key == "activeFont" else "General", "--key", key]


def _read(local, keys=FONTS):
    missing = secrets.token_hex(24)
    values = {}
    for key in keys:
        output = subprocess.check_output(["kreadconfig6", *_args(key), "--default", missing],
                                         text=True, env=local).removesuffix("\n")
        values[key] = None if output == missing else output
    return values


def _write(key, value, local):
    # An absent user key must fall back to distribution defaults. A normal cascading
    # --delete can instead create a persistent [$d] override that masks the default.
    args = ["--delete"] if value is None else ["--", value]
    subprocess.run(["kwriteconfig6", "--notify", *_args(key), *args], check=True,
                   env=local if value is None else None)


def _refresh():
    if os.getenv("DBUS_SESSION_BUS_ADDRESS") and shutil.which("gdbus"):
        try:
            subprocess.run(["gdbus", "emit", "--session", "--object-path", "/KDEPlatformTheme",
                            "--signal", "org.kde.KDEPlatformTheme.refreshFonts"], check=True, timeout=5)
            return
        except (OSError, subprocess.SubprocessError):
            pass
    print("Log out and back in to refresh fonts across the desktop.")


def apply(state_directory, restore=False, dry_run=False):
    """Apply or restore the desktop fonts without changing DPI, rendering or scaling."""
    path = state_directory / "fonts.json"
    if dry_run:
        print("Dry run: restore saved font settings." if restore else
              "Dry run: use Noto Sans 11 pt, 10 pt small, 12 pt semibold titles and Noto Sans Mono 13.5 pt.")
        return
    if restore and not path.exists() and not path.is_symlink():
        return
    with _locked(state_directory), tempfile.TemporaryDirectory() as empty:
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError("The font backup must be a regular file.")
        backup = _validate(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else None
        if restore and backup is None:
            return
        if not restore:
            _check_families()
        for tool in ("kreadconfig6", "kwriteconfig6"):
            if not shutil.which(tool):
                raise ValueError(f"Missing KDE utility: {tool}")
        # Isolate user entries from system and Plasma look-and-feel defaults.
        local = dict(os.environ, XDG_CONFIG_DIRS=empty)
        before = _read(local)
        if backup is None:
            snapshot = {"version": 1, "values": before}
            _validate(snapshot)
            write_backup(path, snapshot)
        target = backup if restore else FONTS
        changed = []
        try:
            for key in FONTS:
                if target[key] != before[key]:
                    _write(key, target[key], local)
                    changed.append(key)
            if changed and _read(local) != target:
                raise ValueError("KDE could not confirm the requested font settings.")
        except (OSError, ValueError, subprocess.SubprocessError):
            for key in reversed(changed):
                try:
                    _write(key, before[key], local)
                except (OSError, subprocess.SubprocessError):
                    print(f"Could not roll back {key}. The backup is available at {path}.")
            raise
        if restore:
            path.unlink()
        if changed:
            _refresh()
        print("Previous font settings restored." if restore else "BeNext desktop fonts configured.")
