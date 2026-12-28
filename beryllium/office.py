"""Opt-in LibreOffice registration in the current user's profile only."""
from pathlib import Path
import os
import re
import shutil
import subprocess


IDENTIFIER = "org.minibota.beryllium.office"
VERSION = "0.7.0"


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
        print("Intentaría registrar en el perfil de LibreOffice", extension)
        return
    try:
        tool = shutil.which("unopkg")
        if not tool:
            raise ValueError("No se encontró unopkg.")
        # An Apache OpenOffice installation may also provide unopkg.
        binary = Path(tool).resolve().with_name("soffice")
        match = re.search(r"LibreOffice\s+(\d+)\.(\d+)", _run(str(binary), "--version"))
        if not match or tuple(map(int, match.groups())) < (25, 2):
            raise ValueError("Se necesita LibreOffice 25.2 o posterior.")
        if not _installed(tool):
            _run(tool, "add", "--suppress-license", str(extension))
            if not _installed(tool):
                raise ValueError("unopkg no confirmó Beryllium en el perfil de usuario.")
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print("No se pudo confirmar el registro de la extensión.", error)
        print("Cierra LibreOffice y comprueba el gestor de extensiones. Puedes abrir", extension)
        return
    print("Extensión registrada. Reinicia LibreOffice y elige Beryllium en sus preferencias.")
