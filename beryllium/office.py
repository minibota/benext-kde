"""Opt-in LibreOffice registration in the current user's profile only."""
from pathlib import Path
import os
import re
import shutil
import subprocess


IDENTIFIER = "org.minibota.beryllium.office"
VERSION = "0.8.2"


def _run(*cmd):
    return subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL,
                          env={**os.environ, "LC_ALL": "C"}, capture_output=True,
                          timeout=45, text=True, errors="replace").stdout


def _installed(tool):
    packages = _run(tool, "list")
    # Check the package itself, not just its individual configuration files.
    for block in re.split(r"(?m)^Identifier:\s*", packages)[1:]:
        if block.partition("\n")[0].strip() == IDENTIFIER:
            metadata = {line.strip() for line in block.partition("Media-Type:")[0].splitlines()}
            return "Version: " + VERSION in metadata and "is registered: yes" in metadata
    return False


def register(data, dry_run=False):
    extension = data / "beryllium/office/BerylliumIcons.oxt"
    if dry_run:
        print("Dry run: register this extension in your LibreOffice profile:", extension)
        return
    try:
        tool = shutil.which("unopkg")
        if not tool:
            raise ValueError("Could not find unopkg.")
        # An Apache OpenOffice installation may also provide unopkg.
        binary = Path(tool).resolve().with_name("soffice")
        match = re.search(r"LibreOffice\s+(\d+)\.(\d+)", _run(str(binary), "--version"))
        if not match or tuple(map(int, match.groups())) < (25, 2):
            raise ValueError("LibreOffice 25.2 or later is required.")
        if not _installed(tool):
            _run(tool, "add", "--suppress-license", str(extension))
            if not _installed(tool):
                raise ValueError("unopkg did not confirm that BeNext was registered in your profile.")
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print("Could not verify extension registration.", error)
        print("Restart LibreOffice and check the Extension Manager. To install manually, open", extension)
        return
    print("Extension registered. Restart LibreOffice and select BeNext in its settings.")
