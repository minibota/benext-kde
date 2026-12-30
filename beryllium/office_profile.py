"""Edit only the four LibreOffice appearance preferences in a closed user profile."""
import json
import os
from pathlib import Path
import tempfile
from xml.dom import Node, minidom
from xml.parsers.expat import ExpatError

from .wallpaper import write_backup

BACKUP = "libreoffice.json"
OOR = "http://openoffice.org/2001/registry"
PATHS = {
    "CurrentColorScheme": "/org.openoffice.Office.UI/ColorScheme",
    "SymbolStyle": "/org.openoffice.Office.Common/Misc",
    "LibreOfficeTheme": "/org.openoffice.Office.Common/Appearance",
    "ApplicationAppearance": "/org.openoffice.Office.Common/Appearance",
}
EMPTY = (f'<?xml version="1.0" encoding="UTF-8"?>\n<oor:items xmlns:oor="{OOR}" '
         'xmlns:xs="http://www.w3.org/2001/XMLSchema" '
         'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">\n</oor:items>\n').encode()


def preferences(variant, version):
    if variant not in ("Light", "Dark"):
        raise ValueError("Invalid LibreOffice variant.")
    return {"CurrentColorScheme": "BeNext " + variant,
            "SymbolStyle": "beryllium_" + variant.lower(),
            # Common.xcs changed this from a boolean to a three-state short in 25.8.
            "LibreOfficeTheme": "true" if version < (25, 8) else "1",
            "ApplicationAppearance": "2" if variant == "Dark" else "1"}


def profile_for(kind):
    if kind == "flatpak":
        root = Path.home() / ".var/app/org.libreoffice.LibreOffice/config"
    elif kind == "native":
        root = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
        if not root.is_absolute():
            raise ValueError("XDG_CONFIG_HOME must be absolute.")
        if not root.is_dir():
            root = Path.home() / ".config"
    else:
        raise ValueError("Unknown LibreOffice installation.")
    return root / "libreoffice/4"


def check_closed(profile):
    for directory in (profile, profile / "user"):
        if directory.is_symlink():
            raise ValueError("Refusing to edit a linked LibreOffice profile.")
        lock = directory / ".lock"
        if lock.exists() or lock.is_symlink():
            raise ValueError("LibreOffice profile is locked. Close all LibreOffice windows and retry.")


def backup(path):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("Expected a regular LibreOffice preferences backup.")
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or set(data) != {"version", "kind", "profile", "values"}
            or data["version"] != 1 or data["kind"] not in ("native", "flatpak")
            or data["profile"] != str(profile_for(data["kind"]))
            or not isinstance(data["values"], dict) or data["values"].keys() != PATHS.keys()
            or not all(v is None or (isinstance(v, str) and len(v) <= 4096 and (not v or v.isprintable()))
                       for v in data["values"].values())):
        raise ValueError("Invalid LibreOffice backup or a different profile is active.")
    return data


def _read(path):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("Expected a regular registrymodifications.xcu file.")
    return path.read_bytes() if path.exists() else None


def preflight(kind):
    profile = profile_for(kind)
    check_closed(profile)
    # Even unopkg list can update a profile. Check its structure before calling it.
    return _parse(_read(profile / "user/registrymodifications.xcu"))[2]


def _parse(raw):
    # Keep prefixes and declarations, including prefixes used only in attribute values.
    if raw is not None and (b"<!DOCTYPE" in raw or b"\x00" in raw):
        raise ValueError("Unsupported LibreOffice XML format.")
    try:
        doc = minidom.parseString(EMPTY if raw is None else raw)
    except ExpatError as err:
        raise ValueError("Cannot parse LibreOffice preferences.") from err
    root = doc.documentElement
    if root.tagName != "oor:items" or root.namespaceURI != OOR:
        raise ValueError("Unexpected LibreOffice profile format.")
    values = dict.fromkeys(PATHS)
    nodes = {}
    for item in root.childNodes:
        if item.nodeType != Node.ELEMENT_NODE or item.tagName != "item":
            continue
        path = item.getAttributeNS(OOR, "path")
        if path not in PATHS.values():
            continue
        for prop in item.childNodes:
            if prop.nodeType != Node.ELEMENT_NODE or prop.tagName != "prop":
                continue
            key = prop.getAttributeNS(OOR, "name")
            if PATHS.get(key) != path:
                continue
            children = [v for v in prop.childNodes if v.nodeType == Node.ELEMENT_NODE]
            if (key in nodes or len(children) != 1 or children[0].tagName != "value"
                    or children[0].hasAttributes() or prop.getAttributeNS(OOR, "op") not in ("", "fuse")
                    or any(v.nodeType != Node.TEXT_NODE for v in children[0].childNodes)):
                raise ValueError(f"Unexpected LibreOffice preference: {key}")
            nodes[key] = prop
            values[key] = "".join(v.data for v in children[0].childNodes)
    return doc, nodes, values


def _render(doc, nodes, target):
    root = doc.documentElement
    for key, text in target.items():
        prop = nodes.get(key)
        if text is None:
            if prop is not None:
                item = prop.parentNode
                item.removeChild(prop)
                if not any(n.nodeType == Node.ELEMENT_NODE for n in item.childNodes):
                    root.removeChild(item)
            continue
        if prop is None:
            item = doc.createElement("item")
            item.setAttributeNS(OOR, "oor:path", PATHS[key])
            prop = doc.createElement("prop")
            prop.setAttributeNS(OOR, "oor:name", key)
            prop.setAttributeNS(OOR, "oor:op", "fuse")
            item.appendChild(prop)
            root.appendChild(item)
            root.appendChild(doc.createTextNode("\n"))
        value = doc.createElement("value")
        if text:
            value.appendChild(doc.createTextNode(text))
        if prop.hasChildNodes():
            prop.replaceChild(value, prop.getElementsByTagName("value")[0])
        else:
            prop.appendChild(value)
    output = doc.toxml(encoding="UTF-8").replace(b"\r", b"&#13;")
    parsed, _, values = _parse(output)
    if values != target or parsed.toxml() != doc.toxml():
        raise ValueError("LibreOffice preferences did not round-trip.")
    return output


def apply(state, kind, target, *, restore=False):
    profile = profile_for(kind)
    check_closed(profile)
    path = profile / "user/registrymodifications.xcu"
    saved = state / BACKUP
    previous = backup(saved)
    if previous and previous["kind"] != kind:
        raise ValueError("A different LibreOffice profile has saved preferences.")
    raw = _read(path)
    if restore and (not previous or raw is None):
        raise ValueError("Cannot restore a missing LibreOffice profile or backup.")
    doc, nodes, current = _parse(raw)
    if current != target:
        content = _render(doc, nodes, target)
        if previous is None:
            if any(v and (not v.isprintable() or len(v) > 4096) for v in current.values()):
                raise ValueError("Unsupported LibreOffice preference. No changes were made.")
            write_backup(saved, {"version": 1, "kind": kind, "profile": str(profile), "values": current})
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            tmp = Path(handle.name)
            try:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
                check_closed(profile)
                if _read(path) != raw:
                    raise ValueError("LibreOffice preferences changed during installation. Retry when closed.")
                os.replace(tmp, path)
            finally:
                tmp.unlink(missing_ok=True)
        if _parse(_read(path))[2] != target:
            raise ValueError("LibreOffice preferences changed. The backup has been kept.")
    if restore:
        saved.unlink()
