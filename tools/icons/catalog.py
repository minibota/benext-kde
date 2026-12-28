#!/usr/bin/env python3
"""Build a self-contained gallery directly from the two installed icon trees."""
import argparse
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
ICONS = HERE.parents[1] / "icons"


def groups():
    artwork = runpy.run_path(str(HERE / "generate.py"))
    apps = artwork["APP_GROUPS"]
    for name in ("brands", "jetbrains"):
        for i, aliases in enumerate(apps[name]):
            if name == "jetbrains" or i < 6:
                yield "apps", aliases.split()
    for name, entries in apps.items():
        for i, aliases in enumerate(entries):
            if name != "jetbrains" and (name != "brands" or i >= 6):
                yield "apps", aliases.split()
    actions = artwork["ACTIONS"]
    for aliases in actions["ACTIONS"]:
        yield "actions", list(actions["names"](aliases))
    for category in ("devices", "mimetypes"):
        for aliases in artwork["MEDIA"][category.upper()]:
            yield category, aliases.split()
    for aliases in artwork["SYMBOLS"]:
        yield "places", aliases.split()
    status = {}
    module = runpy.run_path(str(HERE.parent / "status/generate.py"))
    for name, shape in module["artwork"](False):
        status.setdefault(shape, []).append(name)
    for names in status.values():
        yield "status", names


def catalog():
    labels = json.loads((HERE / "catalog-labels.json").read_text(encoding="utf-8"))
    results = []
    covered = set()
    for category, names in groups():
        key = names[0]
        if covered.intersection(names):
            raise ValueError(f"Duplicated aliases in {names}")
        covered.update(names)
        main = key.removesuffix("-rtl")
        item = dict(group=category, names=names, label=labels.get(
            key, labels.get(main, main) + (" · RTL" if key != main else "")))
        sizes = {"places": ("scalable", "symbolic"), "actions": ("symbolic",),
                 "status": ("symbolic",)}.get(category, ("scalable", "compact"))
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
