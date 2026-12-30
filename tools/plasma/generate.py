"""Generate the two Plasma presets and nine-slice SVG frames, without touching user settings."""
import json
from pathlib import Path
import subprocess

import controls

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EDGES = ("top", "bottom", "left", "right")


def store(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def meta(folder, key, name, version="0.8.2", **more):
    content = {"KPlugin": {"Id": key, "Name": name, "Version": version}, **more}
    store(folder/"metadata.json", json.dumps(content, indent=2) + "\n")


def frame(prefix, x, y, fill, edge, accent=None, margin=5, *, accent_side="bottom", opacity=None,
          inset=0, vertical_margin=None):
    """Assemble independently addressable Plasma FrameSvg edge and corner elements."""
    result = []
    alpha = f' opacity="{opacity}"' if opacity else ""
    def element(kind, key, attrs):
        result.append(f'  <{kind} id="{prefix}{key}" {attrs}/>')
    def rect(key, left, top, width, height, c):
        attr = alpha if key == "center" else ""
        element("rect", key, f'x="{x+left}" y="{y+top}" width="{width}" height="{height}" fill="{c}"{attr}')
    if vertical_margin is None:
        vertical_margin = margin
    thickness = 4 + inset
    size = 24 + 2 * thickness
    rect("center", thickness, thickness, 24, 24, fill)
    # A one-pixel outer line is baked into each four-pixel slice.
    for name, shift, angle in [("top",(0,0),0), ("right",(size,0),90),
                               ("bottom",(size,size),180), ("left",(0,size),270)]:
        transform = f'translate({x+shift[0]} {y+shift[1]}) rotate({angle})'
        color = accent if name == accent_side and accent else edge
        band = 3 if name == accent_side and accent else 1
        edge_art = (f'<rect x="4" width="24" height="4" fill="{fill}"/>'
                    f'<rect x="4" width="24" height="{band}" fill="{color}"/>')
        corner = {"top":"topleft","right":"topright","bottom":"bottomright","left":"bottomleft"}[name]
        # Hover/focus overlays need genuinely hollow corners above the button.
        if fill == "none" and edge != "none":
            corner_art = f'<path d="M0 4 Q0 0 4 0 V1 Q1 1 1 4 Z" fill="{edge}"/>'
        else:
            corner_art = (f'<path d="M0 4 Q0 0 4 0 V4 Z" fill="{edge}"/>'
                          f'<path d="M1 4 Q1 1 4 1 V4 Z" fill="{fill}"/>')
        if inset:
            # Transparent geometry extends the KSvg slice bounds. The artwork
            # moves inward, leaving the full delegate available for clicks.
            shift_art = f'<g transform="translate({inset} {inset})">'
            edge_art = (f'<rect x="{thickness}" width="24" height="{inset}" fill-opacity="0"/>'
                        f'{shift_art}{edge_art}</g>')
            corner_art = (f'<rect width="{inset}" height="{inset}" fill-opacity="0"/>'
                          f'{shift_art}{corner_art}</g>')
        result.append(f'  <g id="{prefix}{name}" transform="{transform}"{alpha}>{edge_art}</g>')
        result.append(f'  <g id="{prefix}{corner}" transform="{transform}"{alpha}>{corner_art}</g>')
    for side in EDGES:
        rect(f"hint-{side}-margin", 36, 0, margin if side in ("left","right") else 1,
             vertical_margin if side in ("top","bottom") else 1, "#fa00fe")
    return "\n".join(result)


def svg(parts, columns, rows):
    # Tiling can repeat an extra pixel past the edge at fractional scales.
    hint = '  <rect id="hint-stretch-borders" x="0" y="40" width="1" height="1" fill="#fa00fe"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{48*columns}" height="{48*rows}" '
            f'viewBox="0 0 {48*columns} {48*rows}">\n' + "\n".join([hint, *parts]) + "\n</svg>\n")


def build_style(mode):
    night = mode == "Dark"
    label = f"BeNext {mode}"
    ident = "Beryllium"+mode
    style = ROOT/"plasma/desktoptheme"/ident
    meta(style, ident, label, **{"X-Plasma-API": "5.0"})
    store(style/"plasmarc", f"""[Settings]
FallbackTheme=default

[Wallpaper]
defaultWallpaperTheme={ident}
defaultFileSuffix=.jpg
defaultWidth=3840
defaultHeight=2160

[ContrastEffect]
enabled=false

[AdaptiveTransparency]
enabled=false
""")
    surface, line = ("#272c34", "#657384") if night else ("#eceef2", "#8490a2")
    # Keep dark labels legible by using yellow as an underline on dark panels.
    states = {
        "normal": ("#313844" if night else "#e2e7ef", line, None),
        "focus": ("#3a414f" if night else "#ffda56", "#b49126", "#ffcd36" if night else "#ce9715"),
        "hover": ("#34537a" if night else "#d7eaff", "#4385c8", None),
        "launcher-hover": ("#34537a" if night else "#d7eaff", "#4385c8", None),
        "focus-hover": ("#465773" if night else "#ffe288", "#4385c8", "#ffcd36" if night else "#ce9715"),
        "attention-hover": ("#693944" if night else "#ffe8de", "#d34b49", "#ef5346"),
        "minimized": ("#1e232c" if night else "#d5dbe4", line, None),
        "attention": ("#532e38" if night else "#ffded9", "#d34b49", "#ef5346"),
        "progress": ("#224d45" if night else "#afebd4", "#228b69", "#27a070"),
    }
    # Plasma uses the normal frame's hints for icons, labels and audio in
    # every state. Insets separate touching delegates by four logical pixels.
    parts = [frame(direction+state+"-", i*48, j*48, *args, inset=2,
                   margin=x_margin, vertical_margin=y_margin)
             for i, (state,args) in enumerate(states.items())
             for j, (direction, x_margin, y_margin) in enumerate((
                 ("", 10, 7), ("north-", 10, 7), ("east-", 7, 10), ("west-", 7, 10)))]
    store(style/"widgets/tasks.svg",svg(parts,len(states),4))
    for file in ("widgets/panel-background", "widgets/tooltip", "dialogs/background"):
        panel = "panel" in file
        pieces = [frame("",0,0,surface,line,margin=4 if panel else 10),
                  frame("mask-",48,0,"#000000","#000000")]
        if panel:
            pieces.append(frame("thick-",96,0,surface,line))
        else:
            pieces.append(controls.shadow(96, 0))
        data = svg(pieces, len(pieces), 1)
        store(style/(file+".svg"), data)
        if file == "dialogs/background":
            store(style/"solid/dialogs/background.svg", data)
    for name, data in controls.files(night, surface, line, frame, svg):
        store(style/name, data)


def build(mode):
    build_style(mode)
    night = mode == "Dark"
    label = f"BeNext {mode}"
    ident = "Beryllium"+mode
    key = "org.minibota.beryllium."+mode.lower()
    wall = ROOT/"wallpapers"/ident
    meta(wall, ident, label + " · Folds", version="0.8.2", KPackageStructure="Wallpaper/Images")
    package = ROOT/"plasma/look-and-feel"/key
    meta(package,key,label,version="0.8.2",KPackageStructure="Plasma/LookAndFeel",**{"X-Plasma-APIVersion":"2"})
    content=package/"contents"
    store(content/"layouts/org.kde.plasma.desktop-layout.js", (HERE/"desktop-layout.js").read_text())
    store(content/"defaults",f"""[kdeglobals][KDE]
widgetStyle=Beryllium

[kdeglobals][General]
ColorScheme={ident}

[kdeglobals][Icons]
Theme={'BerylliumDark' if night else 'Beryllium'}

[plasmarc][Theme]
name={ident}

[Wallpaper]
Image={ident}

[kcminputrc][Mouse]
cursorTheme=BerylliumCursors

[kwinrc][org.kde.kdecoration2]
library=org.minibota.beryllium

[KSplash]
Theme={key}
""")
    store(content/"splash/Splash.qml",(HERE/"Splash.qml.in").read_text().replace("@DARK@",str(night).lower()))
    subprocess.run(["convert",str(wall/"contents/images/3840x2160.jpg"),"-resize","1600x900",
                    "-quality","93",str(content/"splash/folds.jpg")], check=True)

if __name__ == "__main__":
    for variant in ["Light","Dark"]:
        build(variant)
