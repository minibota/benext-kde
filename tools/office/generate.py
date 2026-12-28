#!/usr/bin/env python3
"""Build both Office variants. Requires rsvg-convert from librsvg."""
import configparser
import io
import subprocess
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[2]
COMMANDS = runpy.run_path(str(Path(__file__).with_name("commands.py")))["COMMANDS"]
OUTPUT = ROOT / "office"
LO_PATHS = {16: "cmd/sc_", 24: "cmd/lc_", 32: "cmd/32/"}
VARIANTS = ("Light", "Dark")

DESCRIPTION = """<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006"
             xmlns:lo="http://libreoffice.org/extensions/description/2011">
  <identifier value="org.minibota.beryllium.office"/>
  <version value="0.7.0"/>
  <dependencies>
    <lo:LibreOffice-minimal-version value="25.2" lo:name="LibreOffice 25.2"/>
  </dependencies>
  <display-name>
    <name lang="en">Beryllium Light and Dark · Icons and colours</name>
    <name lang="es">Beryllium Light y Dark · Iconos y colores</name>
  </display-name>
</description>
"""

MANIFEST = """<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="http://openoffice.org/2001/manifest">
  <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="paths.xcu"/>
  <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="colors.xcu"/>
</manifest:manifest>
"""

PATHS = """<?xml version="1.0" encoding="UTF-8"?>
<oor:component-data xmlns:oor="http://openoffice.org/2001/registry" oor:name="Paths" oor:package="org.openoffice.Office">
  <node oor:name="Paths">
    <node oor:name="Iconset" oor:op="fuse">
      <node oor:name="InternalPaths">
        <node oor:name="%origin%/iconsets" oor:op="fuse"/>
      </node>
    </node>
    <node oor:name="Palette" oor:op="fuse">
      <node oor:name="InternalPaths">
        <node oor:name="%origin%/palettes" oor:op="fuse"/>
      </node>
    </node>
  </node>
</oor:component-data>
"""

# Only application chrome. Do not recolour document text, page or cells.
UI_TOKENS = {
    "window": "WindowColor ButtonColor FaceColor MenuBarColor MenuColor InactiveColor DisabledColor",
    "ink": "WindowTextColor ButtonTextColor MenuBarTextColor MenuTextColor",
    "paper": "BaseColor FieldColor",
    "blue": "AccentColor",
    "muted": "DisabledTextColor InactiveTextColor",
    "line": "ShadowColor SeparatorColor ActiveBorderColor MenuBorderColor InactiveBorderColor",
    "gold": "ActiveColor MenuBarHighlightColor MenuHighlightColor",
    "onGold": "ActiveTextColor MenuBarHighlightTextColor MenuHighlightTextColor",
}


def colors(variant):
    scheme = configparser.ConfigParser()
    scheme.read(ROOT / f"Beryllium{variant}.colors")

    def get(section, key):
        return "#" + "".join(f"{int(v):02x}" for v in scheme[section][key].split(","))

    light = variant == "Light"
    return {
        "window": get("Colors:Window", "BackgroundNormal"),
        "ink": get("Colors:View", "ForegroundNormal"),
        "paper": get("Colors:View", "BackgroundNormal"),
        "muted": get("Colors:View", "ForegroundInactive"),
        "gold": get("WM", "activeBackground"),
        "onGold": get("WM", "activeForeground"),
        "line": "#bbc5d1" if light else "#47505d",
        "blue": get("Colors:Selection", "BackgroundNormal") if light else get("Colors:View", "ForegroundLink"),
        "green": "#00744e" if light else "#62deac",
        "red": "#bf2532" if light else "#ff8b89",
    }


def appearance():
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<oor:component-data xmlns:oor="http://openoffice.org/2001/registry" oor:name="UI" oor:package="org.openoffice.Office">',
            '  <node oor:name="ColorScheme">', '    <node oor:name="ColorSchemes">']
    for variant in VARIANTS:
        tokens = colors(variant)
        rows.append(f'      <node oor:name="Beryllium {variant}" oor:op="replace">')
        for token, keys in UI_TOKENS.items():
            value = int(tokens[token][1:], 16)
            for key in keys.split():
                rows.append(f'        <node oor:name="{key}">')
                # 25.2 has separate Light and Dark fields. Newer versions use Color.
                for field in ("Light", "Dark", "Color"):
                    rows.append(f'          <prop oor:name="{field}"><value>{value}</value></prop>')
                rows.append('        </node>')
        rows.append('      </node>')
    rows.extend(['    </node>', '  </node>', '</oor:component-data>', ''])
    return "\n".join(rows)


def palette(variant):
    c = colors(variant)
    swatches = [
        ("Fondo", c["window"]), ("Superficie", c["paper"]), ("Texto", c["ink"]),
        ("Secundario", c["muted"]), ("Borde", c["line"]), ("Pestaña", c["gold"]),
        ("Grafito", c["onGold"]), ("Azul", c["blue"]), ("Verde", c["green"]), ("Rojo", c["red"]),
    ]
    accents = {
        "Trigo": "fff1bd ffdc67 a47908", "Naranja": "ffe2cb f49545 a5480b",
        "Coral": "ffdad6 ec7468 9e372f", "Rosa": "ffdaeb de72a7 97295f",
        "Violeta": "ebdeff a57ade 654397", "Índigo": "dfe4ff 7a88e9 39499e",
        "Cielo": "daecff 589beb 145ab3", "Turquesa": "c1f3f0 31bcb6 006863",
        "Menta": "ccf4de 46bd81 126446", "Oliva": "e6efc8 9db756 506621",
    }
    for level, tone in enumerate(("claro", "medio", "oscuro")):
        swatches.extend((f"{name} {tone}", "#" + codes.split()[level]) for name, codes in accents.items())
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<ooo:color-table xmlns:ooo="http://openoffice.org/2004/office"',
            ' xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"',
            ' xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0"',
            ' xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:svg="http://www.w3.org/2000/svg">']
    rows.extend(f'  <draw:color draw:name="{name}" draw:color="{color}"/>' for name, color in swatches)
    rows.extend(["</ooo:color-table>", ""])
    return "\n".join(rows).encode()


def archive(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as out:
        for name, data in sorted(files.items()):
            # Fixed timestamps allow reproducible builds with the same renderer.
            out.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)
    return stream.getvalue()


def render(svg, size):
    return subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size)],
                          input=svg.encode(), stdout=subprocess.PIPE, check=True).stdout


def icons(variant):
    folder = OUTPUT / "OpenOffice" / variant
    for size in (16, 26):
        (folder / str(size)).mkdir(exist_ok=True, parents=True)
    colorset = colors(variant)
    files = {}

    def render_set(pair):
        keys, body = pair
        body = body.replace("currentColor", colorset["ink"])
        for token in ("blue", "red", "green", "gold"):
            body = body.replace(f'"{token}"', f'"{colorset[token]}"')
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
               f'<g stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>')
        return keys.split(), {size: render(svg, size) for size in (16, 24, 26, 32)}

    with ThreadPoolExecutor(max_workers=4) as pool:
        for commands, png in pool.map(render_set, COMMANDS.items()):
            for size in (16, 26):
                (folder / str(size) / (commands[0] + ".png")).write_bytes(png[size])
            for name in commands:
                for size, prefix in LO_PATHS.items():
                    files[f"{prefix}{name}.png"] = png[size]
    return archive(files)


def main():
    OUTPUT.mkdir(exist_ok=True)
    files = {"description.xml": DESCRIPTION, "META-INF/manifest.xml": MANIFEST,
             "paths.xcu": PATHS, "colors.xcu": appearance()}
    for variant in VARIANTS:
        name = f"Beryllium{variant}.soc"
        files[f"palettes/{name}"] = data = palette(variant)
        (OUTPUT / name).write_bytes(data)
        files[f"iconsets/images_beryllium_{variant.lower()}.zip"] = icons(variant)
    (OUTPUT / "BerylliumIcons.oxt").write_bytes(archive(files))
    print(f"Built {len(COMMANDS)} groups, {sum(len(keys.split()) for keys in COMMANDS)} UNO commands per variant.")


if __name__ == "__main__":
    main()
