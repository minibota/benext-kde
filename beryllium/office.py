"""Install the BeNext extension and select its UI theme and icons as the current user."""
from dataclasses import dataclass
from pathlib import Path
import os
import re
import shutil
import subprocess

from . import office_profile as profile
from .panels import _locked

IDENTIFIER = "org.minibota.beryllium.office"
VERSION = "0.8.3"
FLATPAK = "org.libreoffice.LibreOffice"


def _run(*cmd):
    return subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL,
                          env={**os.environ, "LC_ALL": "C"}, capture_output=True,
                          timeout=45, text=True, errors="replace").stdout


@dataclass(frozen=True)
class Installation:
    kind: str
    version: tuple
    tool: str

    def packages(self, action, *options, extension=None):
        if self.kind == "native":
            cmd = [self.tool, action, *options]
            if extension:
                cmd.append(str(extension))
        else:
            # Forward just this file through the document portal.
            cmd = [self.tool, "run", "--env=LC_ALL=C", "--command=/app/libreoffice/program/unopkg"]
            if extension:
                cmd.append("--file-forwarding")
            cmd.extend([FLATPAK, action, *options])
            if extension:
                cmd.extend(["@@", str(extension), "@@"])
        return _run(*cmd)


def _version(label):
    match = re.search(r"\bLibreOffice\s+(\d+)\.(\d+)\b", label)
    return tuple(map(int, match.groups())) if match else None


def detect(kind=None):
    if kind != "flatpak":
        # Fedora and Debian may install unopkg beside soffice without adding it to PATH.
        binary = shutil.which("libreoffice") or shutil.which("soffice")
        tool = shutil.which("unopkg")
        if binary:
            sibling = Path(binary).resolve().with_name("unopkg")
            if sibling.is_file() and os.access(sibling, os.X_OK):
                tool = str(sibling)
        if not tool:
            for directory in ("/usr/lib64/libreoffice/program", "/usr/lib/libreoffice/program"):
                candidate = Path(directory) / "unopkg"
                if candidate.is_file() and os.access(candidate, os.X_OK):
                    tool = str(candidate)
                    break
        if tool:
            adjacent = Path(tool).resolve().with_name("soffice")
            if adjacent.is_file():
                binary = str(adjacent)
        if binary:
            version = _version(_run(binary, "--version"))
            if version:
                return Installation("native", version, tool or "")
    if kind != "native":
        flatpak = shutil.which("flatpak")
        if flatpak:
            try:
                _run(flatpak, "info", FLATPAK)
            except subprocess.CalledProcessError:
                return None
            version = _version(_run(flatpak, "run", FLATPAK, "--version"))
            if version:
                return Installation("flatpak", version, flatpak)
    return None


def desktop_variant():
    reader = shutil.which("kreadconfig6")
    if reader:
        scheme = _run(reader, "--file", "kdeglobals", "--group", "General", "--key", "ColorScheme").strip()
        if scheme.replace(" ", "") in ("BerylliumDark", "BeNextDark"):
            return "Dark"
        if scheme.replace(" ", "") in ("BerylliumLight", "BeNextLight"):
            return "Light"
    print("Could not identify an active BeNext color scheme. Using Light.")
    return "Light"


def _package(app):
    for block in re.split(r"(?m)^Identifier:\s*", app.packages("list"))[1:]:
        if block.partition("\n")[0].strip() == IDENTIFIER:
            metadata = block.partition("Media-Type:")[0]
            match = re.search(r"(?m)^\s*Version:\s*([0-9]+(?:\.[0-9]+)*)\s*$", metadata)
            if not match:
                raise ValueError("Unrecognized BeNext extension version. Check Tools → Extensions.")
            version = tuple(map(int, match[1].split(".")))
            return version, "is registered: yes" in {line.strip() for line in metadata.splitlines()}
    return None


def _install(app, extension):
    required = tuple(map(int, VERSION.split(".")))
    current = _package(app)
    if current and not current[1]:
        raise ValueError("The BeNext extension is disabled. Enable it in Tools → Extensions.")
    if current and current[0] >= required:
        return
    if not extension.is_file() or extension.is_symlink():
        raise ValueError("Missing or invalid BeNext extension.")
    profile.check_closed(profile.profile_for(app.kind))
    app.packages("add", "--suppress-license", *(["--force"] if current else []), extension=extension)
    if _package(app) != (required, True):
        raise ValueError("unopkg did not confirm BeNext registration. Check Tools → Extensions.")


def register(extension, state, variant=None, *, dry_run=False, optional=False):
    """Skip unavailable Office integrations during a desktop install or switch."""
    app = None
    try:
        variant = variant or desktop_variant()
        saved = profile.backup(state / profile.BACKUP)
        app = detect(saved["kind"] if saved else None)
        if not app:
            raise ValueError("LibreOffice was not found.")
        label = ".".join(map(str, app.version))
        print(f"Detected LibreOffice {label} ({app.kind}).")
        if app.version < (25, 2):
            raise ValueError("BeNext requires LibreOffice 25.2 or later.")
        if not app.tool:
            raise ValueError("Could not find unopkg for this LibreOffice installation.")
        settings = profile.preferences(variant, app.version)
        if dry_run:
            print(f"Dry run: register BeNext and select BeNext {variant} with {settings['SymbolStyle']} icons.")
            return
        with _locked(state):
            profile.preflight(app.kind)
            _install(app, extension)
            profile.apply(state, app.kind, settings)
        print(f"LibreOffice: BeNext {variant} and {settings['SymbolStyle']} icons selected.")
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        message = f"LibreOffice setup incomplete. {error}"
        if not optional:
            raise ValueError(message) from error
        print(message)
        if app and app.version >= (25, 2):
            print(f"To retry, close LibreOffice and run the installer with --office {variant}.")


def restore(state, *, dry_run=False):
    path = state / profile.BACKUP
    saved = profile.backup(path)
    if not saved:
        print("No LibreOffice preferences to restore.")
        return
    if dry_run:
        print("Dry run: restore the previous LibreOffice theme and icons.")
        return
    with _locked(state):
        profile.apply(state, saved["kind"], saved["values"], restore=True)
    print("Restored previous LibreOffice preferences. The extension remains installed.")
