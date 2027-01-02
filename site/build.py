#!/usr/bin/env python3
"""Stage the BeNext project page, using only the public assets listed here."""
import argparse
from pathlib import Path
import re
import runpy
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = "https://github.com/minibota/benext-kde"
ICONS = ("dolphin", "konsole", "kate", "elisa", "kcalc", "gwenview", "kdenlive", "ark")


def build(dest):
    if dest.is_symlink() or (dest.exists() and (not dest.is_dir() or any(dest.iterdir()))):
        raise SystemExit("Choose a new or empty output directory.")
    cmake = (ROOT / "CMakeLists.txt").read_text(encoding="utf-8")
    match = re.search(r"^project\(BeNext VERSION (\d+\.\d+\.\d+) ", cmake, re.M)
    if not match:
        raise SystemExit("Missing project version in CMakeLists.txt.")
    version = match[1]
    dest.mkdir(parents=True, exist_ok=True)
    assets = dest / "assets"
    assets.mkdir()
    for name in ("theme.css", "site.js"):
        shutil.copyfile(HERE / name, dest / name)
    shutil.copyfile(ROOT / "docs/benext.svg", assets / "benext.svg")
    for mode in ("Light", "Dark"):
        desktop = ROOT / f"plasma/look-and-feel/org.minibota.beryllium.{mode.lower()}"
        shutil.copyfile(desktop / "contents/previews/preview.png", assets / f"desktop-{mode}.png")
        shutil.copyfile(ROOT / f"docs/desktop-apps-{mode}.png", assets / f"apps-{mode}.png")
        shutil.copyfile(ROOT / f"docs/sddm-{mode}.png", assets / f"login-{mode}.png")
    for icon in (*("org.kde." + name for name in ICONS), "kcm_kwindecoration",
                 "preferences-desktop-virtual", "plasma-systemmonitor", "kcm_desktoptheme",
                 "kcm_icons", "kcm_colors", "kcm_cursortheme", "kcm_kwin_scripts"):
        shutil.copyfile(ROOT / f"icons/Beryllium/apps/scalable/{icon}.svg", assets / f"{icon}.svg")

    # The catalog has its own search and Light/Dark switch. Keep it off the landing page.
    catalog = runpy.run_path(str(ROOT / "tools/icons/catalog.py"))["generate"]()
    (dest / "icons.html").write_text(catalog, encoding="utf-8")
    template = (HERE / "index.html.in").read_text(encoding="utf-8")
    strip = "\n".join(f'<img src="assets/org.kde.{app}.svg" width="72" height="72" alt="">'
                      for app in ICONS)
    page = template.replace("@VERSION@", version).replace("@REPO@", REPO).replace("@ICONS@", strip)
    (dest / "index.html").write_text(page, encoding="utf-8")
    print(f"Built BeNext KDE {version} at {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New or empty destination directory")
    build(parser.parse_args().output)
