#!/usr/bin/env python3
"""Build a self-contained gallery directly from the two installed icon trees."""
import argparse
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
ICONS = HERE.parents[1] / "icons"


SOURCE = runpy.run_path(str(HERE / "generate.py"))
STATUS = runpy.run_path(str(HERE.parent / "status/generate.py"))["FAMILIES"]


# Show a useful cross-section before the grids of closely related state variants.
FEATURED = {
    "tray": ("notification-active", "notifications-disabled", "klipper", "kdeconnect-tray",
             "drive-removable-media-usb-symbolic", "camera-on", "audio-volume-medium",
             "microphone-sensitivity-muted", "audio-headphones", "media-playback-playing",
             "screen-recording", "input-keyboard-symbolic", "redshift-status-on-symbolic", "printer-symbolic",
             "software-updates-updates", "audio-on", "screen-sharing", "firewall-applet"),
    "network": ("network-wireless-80", "network-wireless-100-locked", "network-wireless-40-limited",
                "network-wireless-disconnected", "network-bluetooth-activated", "network-vpn",
                "network-wired-activated", "network-mobile-80", "network-flightmode-on"),
    "power": ("battery-010", "battery-020", "battery-070", "battery-100", "battery-050-charging",
              "battery-080-profile-powersave", "battery-080-charging-profile-balanced",
              "brightness-high", "input-keyboard-brightness"),
}


def groups():
    for aliases in SOURCE["DOLPHIN"]["EMBLEMS"]:
        yield "emblems", "emblems", aliases.split()
    # Keep logical filters separate from the on-disk XDG contexts.
    for family, module in STATUS.items():
        by_artwork = {}
        for name, shape in module["artwork"](False):
            by_artwork.setdefault(shape, []).append(name)
        by_key = {aliases[0]: aliases for aliases in by_artwork.values()}
        for name in FEATURED[family]:
            yield "status", family, by_key.pop(name)
        for names in by_key.values():
            yield "status", family, names
    apps = SOURCE["APP_GROUPS"]
    for aliases in apps["settings"]:
        yield "apps", "settings", aliases.split()
    for name in ("brands", "jetbrains"):
        for i, aliases in enumerate(apps[name]):
            if name == "jetbrains" or i < 6:
                yield "apps", "apps", aliases.split()
    for name, entries in apps.items():
        for i, aliases in enumerate(entries):
            if name not in ("jetbrains", "settings") and (name != "brands" or i >= 6):
                yield "apps", "apps", aliases.split()
    actions = SOURCE["ACTIONS"]
    for aliases in actions["ACTIONS"]:
        yield "actions", "actions", list(actions["names"](aliases))
    for category in ("devices", "mimetypes"):
        for aliases in SOURCE["MEDIA"][category.upper()]:
            yield category, category, aliases.split()
    for aliases in SOURCE["SYMBOLS"]:
        yield "places", "places", aliases.split()


def catalog():
    labels = json.loads((HERE / "catalog-labels.json").read_text(encoding="utf-8"))
    labels.update(SOURCE["DOLPHIN"]["LABELS"])
    labels.update(SOURCE["SETTINGS"]["LABELS"])
    for module in STATUS.values():
        labels.update(module["LABELS"])
    results = []
    covered = set()
    for category, family, names in groups():
        key = names[0]
        if covered.intersection(names):
            raise ValueError(f"Duplicated aliases in {names}")
        covered.update(names)
        main = key.removesuffix("-rtl")
        item = dict(group=category, family=family, names=names, label=labels.get(
            key, labels.get(main, main) + (" · RTL" if key != main else "")))
        sizes = {"emblems": ("scalable",), "places": ("scalable", "symbolic"), "actions": ("symbolic",),
                 "status": ("symbolic", "compact")}.get(category, ("scalable", "compact"))
        for mode, theme in (("Light", "Beryllium"), ("Dark", "BerylliumDark")):
            item[mode] = [(ICONS / theme / category / size / (key + ".svg")).read_text(
                encoding="utf-8").strip() for size in sizes]
        results.append(item)
    for theme in ("Beryllium", "BerylliumDark"):
        ids = {file.stem for file in (ICONS / theme).glob("*/*/*.svg")}
        if covered != ids:
            raise ValueError(f"Theme differs from catalog: {covered ^ ids}")
    return results


def generate():
    data = json.dumps(catalog(), ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return (HERE / "catalog.html.in").read_text(encoding="utf-8").replace("__ICON_DATA__", data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.parse_args().output.write_text(generate(), encoding="utf-8")
