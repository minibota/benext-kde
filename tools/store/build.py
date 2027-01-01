#!/usr/bin/env python3
"""Build standalone KDE downloads in a Git checkout without installing them."""

import argparse
import configparser
import gzip
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[2]
URL = "https://github.com/minibota/benext-kde"
GPL = "GPL-3.0-or-later"
MIXED = GPL + " AND CC-BY-SA-4.0"


def tracked_files():
    """Limit input to tracked assets. Reject links, including linked parents."""
    names = subprocess.check_output([
        "git", "ls-files", "-z", "--", "icons", "plasma/desktoptheme", "plasma/plasmoids",
        "kwin/scripts", "cursors", "*.colors", "CMakeLists.txt", "LICENSES", "LICENSE.md",
        "ATTRIBUTIONS.md",
    ], cwd=ROOT).decode().split("\0")
    result = {}
    for name in filter(None, names):
        path = ROOT / name
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"Expected a regular source file: {name}")
        result[name] = path.read_bytes()
    return result


def subtree(source, directory):
    prefix = directory + "/"
    return {path[len(prefix):]: data for path, data in source.items() if path.startswith(prefix)}


def ini(data, section, **changes):
    config = configparser.ConfigParser(interpolation=None)
    config.optionxform = str
    config.read_string(data.decode())
    if changes:
        config[section].update(changes)
    else:
        config.remove_section(section)
    out = io.StringIO()
    config.write(out, space_around_delimiters=False)
    return out.getvalue().encode()


def metadata(package, version, kind, identifier, license_id, **changes):
    meta = json.loads(package["metadata.json"])
    plugin = meta["KPlugin"]
    if plugin["Version"] != version or meta.get("KPackageStructure", kind) != kind:
        raise ValueError(f"Check package version and structure: {identifier}")
    meta["KPackageStructure"] = kind
    plugin.update(Id=identifier, Name=plugin["Name"] + " (Standalone)", License=license_id,
                  Authors=[{"Name": "BeNext KDE contributors"}], Website=URL, **changes)
    package["metadata.json"] = (json.dumps(meta, indent=2, ensure_ascii=False) + "\n").encode()


def archive(path, files):
    """Fixed order, modes, timestamps and gzip header. Never archive links."""
    if path.name.endswith(".tar.gz"):
        root = path.name.removesuffix(".tar.gz")
        with path.open("wb") as stream, gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode="w", format=tarfile.USTAR_FORMAT) as tar:
                for name, data in sorted(files.items()):
                    entry = tarfile.TarInfo(root + "/" + name)
                    entry.size = len(data)
                    entry.mode = 0o644
                    tar.addfile(entry, io.BytesIO(data))
    else:
        # Applet and KWin installers expect metadata.json in the ZIP root.
        with zipfile.ZipFile(path, "w") as out:
            for name, data in sorted(files.items()):
                entry = zipfile.ZipInfo(name)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                out.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)


def cursors(source):
    package = subtree(source, "cursors/BerylliumCursors")
    aliases = json.loads(package.pop("aliases.json"))
    package["index.theme"] = ini(package["index.theme"], "Icon Theme", Name="BeNext Cursors (Standalone)")
    # Materialize both alias formats. Archive extractors need no link support.
    for name, target in aliases.items():
        if not all(re.fullmatch(r"[a-zA-Z0-9_-]+", key) for key in (name, target)):
            raise ValueError("Invalid cursor alias")
        if "cursors/" + name in package or "cursors_scalable/" + name + "/metadata.json" in package:
            raise ValueError(f"Duplicate cursor: {name}")
        frames = subtree(package, "cursors_scalable/" + target)
        if "metadata.json" not in frames:
            raise ValueError(f"Missing scalable cursor: {target}")
        package["cursors/" + name] = package["cursors/" + target]
        for frame, data in frames.items():
            package[f"cursors_scalable/{name}/{frame}"] = data
    return package


def arrange(script):
    # The final Focus action calls the full installation's C++ plugin.
    # Require the known suffix so an upstream change cannot drop other bindings.
    base, marker, tail = script.partition(b'registerShortcut("BeNext-focus"')
    if not marker or tail.count(b"\n") != 3 or b'"toggleFocus"' not in tail or not tail.endswith(b"});\n"):
        raise ValueError("Review the standalone Arrange bindings")
    return base.replace(b'registerShortcut("BeNext-"', b'registerShortcut("BeNext-Standalone-"').replace(
        b'"BeNext: " + label', b'"BeNext Standalone: " + label')


def build(output):
    source = tracked_files()
    version = re.search(rb"project\(BeNext VERSION (\d+\.\d+\.\d+) ", source["CMakeLists.txt"])[1].decode()
    credits = {key: source[key] for key in ("LICENSE.md", "ATTRIBUTIONS.md")}
    credits.update({path: data for path, data in source.items() if path.startswith("LICENSES/")})
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        staging = Path(temp)
        for mode, directory in (("Light", "Beryllium"), ("Dark", "BerylliumDark")):
            name = "BeNext" + mode
            title = f"BeNext {mode} (Standalone)"
            palette = ini(source[f"Beryllium{mode}.colors"], "General", Name=title, ColorScheme=name)
            notice = (f"# SPDX-FileCopyrightText: 2026 BeNext KDE contributors\n"
                      f"# SPDX-License-Identifier: {GPL}\n# {URL}\n").encode()
            (staging / (name + ".colors")).write_bytes(notice + palette)

            style = subtree(source, "plasma/desktoptheme/Beryllium" + mode)
            metadata(style, version, "Plasma/Theme", name, MIXED,
                     Description="BeOS-inspired panels, task buttons and controls for Plasma 6")
            style["plasmarc"] = ini(style["plasmarc"], "Wallpaper")
            style["colors"] = palette
            archive(staging / (name + ".tar.gz"), {**style, **credits})

            icons = subtree(source, "icons/" + directory)
            icons["index.theme"] = ini(icons["index.theme"], "Icon Theme", Name=title)
            archive(staging / f"BeNextIcons{mode}.tar.gz", {**icons, **credits})

        archive(staging / "BeNextCursors.tar.gz", {**cursors(source), **credits})
        for component in ("pulse", "workspaces"):
            widget = subtree(source, "plasma/plasmoids/org.minibota.beryllium." + component)
            metadata(widget, version, "Plasma/Applet", "org.minibota.benext." + component, GPL)
            archive(staging / f"BeNext{component.title()}.plasmoid", {**widget, **credits})

        script = subtree(source, "kwin/scripts/benext-arrange")
        metadata(script, version, "KWin/Script", "benext-arrange-standalone", GPL,
                 Description="Tile, reserve space, stack, cycle or restore windows with Meta+Ctrl+Alt and T, D, S, N or R")
        script["contents/code/main.js"] = arrange(script["contents/code/main.js"])
        archive(staging / "BeNextArrange.kwinscript", {**script, **credits})

        for path in sorted(staging.iterdir()):
            path.replace(output / path.name)
            print(path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="directory for the individual downloads")
    build(parser.parse_args().output)
