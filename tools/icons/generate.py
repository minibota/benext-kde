#!/usr/bin/env python3
"""Build standalone SVG files for KDE and freedesktop icon loaders. No dependencies."""
from pathlib import Path
from runpy import run_path
from string import Template

def module(name):
    return run_path(str(Path(__file__).with_name(name + ".py")))


BASE = module("apps")
ACTIONS = module("actions")
DOLPHIN = module("dolphin")
MEDIA = module("media")
APP_GROUPS = {name: module(name)["APPLICATIONS"] for name in ("brands", "jetbrains", "apps", "extras", "linux", "workbench")}
SETTINGS = module("settings")
APP_GROUPS["settings"] = SETTINGS["SETTINGS"]
APPLICATIONS = {names: draw for group in APP_GROUPS.values() for names, draw in group.items()}

ROOT = Path(__file__).resolve().parents[2] / "icons"
FOLDER = Template(Path(__file__).with_name("folder.svg.in").read_text(encoding="utf-8"))

# Artwork uses a 40-unit square on the sloping cover. Paths use even-odd filling.
# Each entry lists the icon names that desktops or applications might request.
SYMBOLS = {
    "folder folder-blue inode-directory stock_folder": (
        "#ffffff", ""),
    "folder-open": (
        "#e9f8ff", "M4 31V9Q4 6 7 6H16L21 11H32V16H28V15H19L14 10H8V24L11 18H39L33 33H6Z"),
    "folder-documents folder-document folder-text folder-txt": (
        "#fffdf2", "M9 2H24L33 11V36Q33 38 31 38H9Q7 38 7 36V4Q7 2 9 2Z M23 5V13H30Z "
        "M12 12H19V15H12Z M12 19H28V22H12Z M12 26H28V29H12Z"),
    "folder-download folder-downloads": (
        "#9df342", "M17 3H23V18L29 12L33 16L20 29L7 16L11 12L17 18Z M4 31H36V37H4Z"),
    "folder-pictures folder-picture folder-images folder-image": (
        "#ffd04a", "M2 32L13 14Q14 12 16 14L23 25L28 19Q29 18 30 20L38 32Q39 34 36 34H4Q1 34 2 32Z "
        "M33 10A5.5 5.5 0 1 1 22 10A5.5 5.5 0 1 1 33 10Z"),
    "folder-music folder-sound library-music": (
        "#dfafff", "M12 7L34 4V27C34 34 20 36 20 29C20 24 26 22 30 23V12L16 14V30C16 39 2 40 2 33"
        "C2 28 8 26 12 27Z"),
    "folder-videos folder-video folder-movies": (
        "#ff9d72", "M4 5H36Q38 5 38 8V32Q38 35 36 35H4Q2 35 2 32V8Q2 5 4 5Z "
        "M11 9H29V22H11Z M11 26H29V31H11Z M5 10H8V14H5Z M5 18H8V22H5Z M5 26H8V30H5Z "
        "M32 10H35V14H32Z M32 18H35V22H32Z M32 26H35V30H32Z"),
    "folder-development folder-projects folder-project folder-script folder-code": (
        "#b5efff", "M0 20L10 9L13 12L6 20L13 28L10 31Z M40 20L30 9L27 12L34 20L27 28L30 31Z "
        "M22 4H26L18 36H14Z"),
    "folder-desktop user-desktop desktop": (
        "#75f1ff", "M5 4H35Q38 4 38 7V26Q38 29 35 29H22V33H29V37H11V33H18V29H5Q2 29 2 26V7Q2 4 5 4Z "
        "M6 8V25H34V8Z"),
    "folder-publicshare folder-public folder-shared folder-image-people": (
        "#ffda45", "M19 12A6 6 0 1 1 7 12A6 6 0 1 1 19 12Z M2 33V30C2 18 24 18 24 30V33Z "
        "M33 13A5 5 0 1 1 23 13A5 5 0 1 1 33 13Z M27 32V30Q27 24 22 21C30 18 38 22 38 29V32Z"),
    "folder-templates": (
        "#fff3bb", "M3 5H30V10H8V29H3Z M12 14H37V36H12Z M16 18V32H33V18Z M19 21H30V24H19Z "
        "M19 26H26V29H19Z"),
    "user-home folder-home": (
        "#fff8e6", "M1 18L20 2L39 18L36 22L20 9L4 22Z M7 22L20 12L33 22V36H24V26H16V36H7Z"),
    "folder-favorites folder-favourite": (
        "#ffda45", "M20 2L26 13L39 15L30 24L32 37L20 31L8 37L10 24L1 15L14 13Z"),
    "folder-bookmark user-bookmarks": (
        "#ffa079", "M9 4H31V37L20 29L9 37Z M14 10H26V14H14Z"),
    "folder-cloud": (
        "#effaff", "M10 32C0 32 -1 18 8 16C10 2 29 3 31 16C42 18 41 32 31 32Z"),
    "folder-network folder-remote": (
        "#9cf5ef", "M13 3H27V15H22V19H34V25H39V37H25V25H30V23H10V25H15V37H1V25H6V19H18V15H13Z "
        "M17 7H23V11H17Z M5 29H11V33H5Z M29 29H35V33H29Z"),
    "folder-encrypted folder-locked folder-private": (
        "#ffcf57", "M6 36V16H10V12A10 10 0 0 1 30 12V16H34V36Z M15 16H25V12A5 5 0 0 0 15 12Z "
        "M18 31H22V27A3.5 3.5 0 1 0 18 27Z"),
    "folder-recent": (
        "#d0f1ff", "M38 20A18 18 0 1 1 2 20A18 18 0 1 1 38 20Z M34 20A14 14 0 1 1 6 20A14 14 0 1 1 34 20Z "
        "M18 10H22V19L29 23L27 27L18 22Z"),
    "folder-git": (
        "#ffa37c", "M8 13A6 6 0 1 1 12 13V20C17 16 26 20 28 14A6 6 0 1 1 32 14"
        "C31 23 13 19 12 27A6 6 0 1 1 8 27Z"),
}

SYMBOLS.update(DOLPHIN["FOLDERS"])

VARIANTS = {
    "Beryllium": dict(back="#1e95fa", edge="#0854a6", high="#229eff", mid="#0b75dd",
                      low="#0456ad", ink="#202630", inherits="breeze,hicolor"),
    "BerylliumDark": dict(back="#32afff", edge="#178df3", high="#35b3ff", mid="#0e81f1",
                          low="#0661c3", ink="#e7ecf2", inherits="breeze-dark,breeze,hicolor"),
}

INDEX = """[Icon Theme]
Name=Beryllium {name}
Comment=Beryllium applications, actions, files, devices, folders and status icons
Comment[es]=Aplicaciones, acciones, archivos, dispositivos, carpetas y estados de Beryllium
Inherits={inherits}
FollowsColorScheme=true
Example=folder-documents
Directories=places/symbolic,places/scalable,apps/compact,apps/scalable,status/compact,status/symbolic,actions/symbolic,devices/compact,devices/scalable,mimetypes/compact,mimetypes/scalable,emblems/scalable

[actions/symbolic]
Context=Actions
Type=Scalable
Size=22
MinSize=8
MaxSize=512

[devices/compact]
Context=Devices
Type=Scalable
Size=22
MinSize=8
MaxSize=24

[devices/scalable]
Context=Devices
Type=Scalable
Size=64
MinSize=25
MaxSize=512

[mimetypes/compact]
Context=MimeTypes
Type=Scalable
Size=22
MinSize=8
MaxSize=24

[mimetypes/scalable]
Context=MimeTypes
Type=Scalable
Size=64
MinSize=25
MaxSize=512

[apps/compact]
Context=Applications
Type=Scalable
Size=22
MinSize=8
MaxSize=24

[apps/scalable]
Context=Applications
Type=Scalable
Size=64
MinSize=25
MaxSize=512

[status/compact]
Context=Status
Type=Scalable
Size=16
MinSize=8
MaxSize=18

[status/symbolic]
Context=Status
Type=Scalable
Size=22
MinSize=19
MaxSize=512

[emblems/scalable]
Context=Emblems
Type=Scalable
Size=22
MinSize=8
MaxSize=512

[places/symbolic]
Context=Places
Type=Scalable
Size=22
MinSize=8
MaxSize=24

[places/scalable]
Context=Places
Type=Scalable
Size=64
MinSize=25
MaxSize=512
"""

SMALL = """<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="-2 -2 44 44">
  <defs><style id="current-color-scheme" type="text/css">.ColorScheme-Text {{color:{ink};}}</style></defs>
  <path class="ColorScheme-Text" fill="currentColor" fill-rule="evenodd" d="{path}"/>
</svg>
"""
FOLDER_OUTLINE = "M2 5H16L21 10H38V35H2Z M6 9V31H34V14H19L14 9Z"


def files():
    yield from DOLPHIN["files"]()
    yield from ACTIONS["files"]()
    yield from MEDIA["files"]()
    for theme, palette in VARIANTS.items():
        dest = Path(theme)
        name = "Dark" if theme == "BerylliumDark" else "Light"
        yield dest / "index.theme", INDEX.format(name=name, **palette)
        yield from BASE["files"](dest, name == "Dark", APPLICATIONS)
        for aliases, (accent, path) in SYMBOLS.items():
            symbol = f'    <path d="{path}"/>' if path else ""
            large = FOLDER.substitute(accent=accent, symbol=symbol, **palette)
            small = SMALL.format(path=path or FOLDER_OUTLINE, **palette)
            for alias in aliases.split():
                for size, svg in (("scalable", large), ("symbolic", small)):
                    yield dest / "places" / size / (alias + ".svg"), svg


if __name__ == "__main__":
    icons = list(files())
    if len(icons) != len(dict(icons)):
        raise ValueError("An icon has been assigned twice")
    for relative, artwork in icons:
        output = ROOT / relative
        output.parent.mkdir(exist_ok=True, parents=True)
        output.write_text(artwork, encoding="utf-8")
