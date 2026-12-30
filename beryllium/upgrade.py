"""Recognize installed BeNext packages without relying on the active theme."""
import hashlib
import json
from pathlib import Path
import re

from .resources import MODES, SOURCE, unsafe_parent


def _version(label):
    if not isinstance(label, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", label):
        raise ValueError(f"Unrecognized BeNext version: {label!r}. Check the installed metadata.")
    return tuple(map(int, label.split(".")))


def installed(data, state):
    """Return False only when there is no evidence of an installed desktop."""
    versions = set()
    markers = []
    for mode in MODES:
        style = "Beryllium" + mode
        packages = (("desktoptheme", style), ("look-and-feel", "org.minibota.beryllium." + mode.lower()))
        for folder, identifier in packages:
            relative = Path("plasma") / folder / identifier / "metadata.json"
            path = data / relative
            if unsafe_parent(data, path) or path.is_symlink():
                markers.append(path)
                continue
            if not path.exists():
                continue
            markers.append(path)
            if not path.is_file():
                continue
            try:
                plugin = json.loads(path.read_text(encoding="utf-8"))["KPlugin"]
            except (KeyError, TypeError, ValueError):
                continue
            if isinstance(plugin, dict) and plugin.get("Id") == identifier:
                versions.add(_version(plugin.get("Version")))
        scheme = data / "color-schemes" / (style + ".colors")
        if scheme.is_symlink() or scheme.exists():
            markers.append(scheme)
    if not versions:
        if markers or (state / "appearance.json").exists():
            raise ValueError("Incomplete BeNext desktop detected. Check the Plasma package metadata. "
                             "No first-install settings were applied.")
        return False

    current = json.loads((SOURCE / "plasma/desktoptheme/BerylliumLight/metadata.json").read_text())
    target = current["KPlugin"]["Version"]
    labels = ", ".join(".".join(map(str, value)) for value in sorted(versions))
    if max(versions) > _version(target):
        raise ValueError(f"Installed BeNext {labels} is newer than {target}. Refusing to downgrade.")
    print(f"Detected BeNext KDE {labels}. Updating in place from the {target} package.")
    return True


def native_source():
    """Fingerprint the inputs to both native plugin builds, independent of the checkout path."""
    digest = hashlib.sha256()
    files = [SOURCE / "CMakeLists.txt"]
    for folder in ("decoration", "style"):
        files.extend(sorted(path for path in (SOURCE / folder).iterdir() if path.suffix in (".h", ".cpp", ".json")))
    for path in files:
        digest.update(path.relative_to(SOURCE).as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def native_receipt(state, names):
    path = state / "native.json"
    if path.is_symlink():
        raise ValueError("Invalid native plugin record.")
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    if (not isinstance(data, dict) or set(data) != {"source", *names}
            or not all(isinstance(s, str) and re.fullmatch("[0-9a-f]{64}", s) for s in data.values())):
        raise ValueError("Invalid native plugin record.")
    return data
