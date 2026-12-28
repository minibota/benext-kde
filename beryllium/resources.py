"""Static assets, relative cursor aliases and optional greeter deployment."""
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

SOURCE = Path(__file__).resolve().parents[1]
MODES = ("Light", "Dark")
CURSOR = "BerylliumCursors"
WALL = Path("contents/images/3840x2160.jpg")


def tree(root, target, suffixes):
    if not root.is_dir():
        raise ValueError(f"No se encontró {root}")
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Enlace inesperado en los recursos: {path}")
        if path.is_file() and (path.suffix in suffixes or path.name in ("defaults", "plasmarc")):
            yield target / path.relative_to(root), path.read_bytes()


def icon_assets(data):
    for name in ("Beryllium", "BerylliumDark"):
        directory = Path("icons") / name
        yield from tree(SOURCE / directory, data / directory, {".theme", ".svg"})


def extras(data, *, layout=True, office=True):
    if layout:
        for name in ("workspaces", "pulse"):
            package = Path("plasma/plasmoids") / f"org.minibota.beryllium.{name}"
            if not (SOURCE / package / "contents/ui/main.qml").is_file():
                raise ValueError(f"Falta el componente de Plasma {name}.")
            yield from tree(SOURCE / package, data / package,
                            {".json", ".qml", ".xml", ".js", ".svg"})
        directory = Path("plasma/layout-templates/org.minibota.beryllium.panel")
        yield from tree(SOURCE / directory, data / directory, {".json", ".js"})
    if office:
        yield from tree(SOURCE / "office", data / "beryllium/office",
                        {".soc", ".png", ".oxt", ".md", ".json"})


def assets(data):
    yield from extras(data)
    yield from icon_assets(data)
    for mode in MODES:
        scheme = f"Beryllium{mode}.colors"
        yield data / "color-schemes" / scheme, (SOURCE / scheme).read_bytes()
        terminal = Path("konsole") / f"Beryllium{mode}.colorscheme"
        yield data / terminal, (SOURCE / terminal).read_bytes()
        for browser in ("chrome", "firefox"):
            path = Path(browser) / mode / "manifest.json"
            manifest = (SOURCE / path).read_bytes()
            yield data / "beryllium" / path, manifest
            if browser == "firefox":
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w") as archive:
                    archive.writestr(zipfile.ZipInfo("manifest.json"), manifest)
                yield data / "beryllium/firefox" / f"{mode}-unsigned.zip", buf.getvalue()

        theme = "Beryllium" + mode
        for directory in (
            Path("plasma/desktoptheme") / theme,
            Path("plasma/look-and-feel") / ("org.minibota.beryllium." + mode.lower()),
            Path("wallpapers") / theme,
        ):
            yield from tree(SOURCE / directory, data / directory,
                            {".theme", ".svg", ".qml", ".js", ".json", ".png", ".jpg"})

    src = SOURCE / "cursors" / CURSOR
    dest = data / "icons" / CURSOR
    yield dest / "index.theme", (src / "index.theme").read_bytes()
    yield from tree(src / "cursors_scalable", dest / "cursors_scalable", {".svg", ".json"})
    for f in sorted((src / "cursors").iterdir()):
        if f.is_symlink() or not f.is_file() or not re.fullmatch(r"[a-zA-Z0-9_-]+", f.name):
            raise ValueError(f"Cursor inesperado: {f}")
        yield dest / "cursors" / f.name, f.read_bytes()


def cursor_links(data):
    src = SOURCE / "cursors" / CURSOR
    dest = data / "icons" / CURSOR
    # libXcursor may ignore XDG_DATA_HOME and search ~/.icons instead.
    legacy = Path.home() / ".icons" / CURSOR
    if legacy.resolve() != dest.resolve():
        if legacy.is_symlink() or legacy.exists():
            raise ValueError(f"Hay otro tema en {legacy}. No se sobrescribirá.")
        yield legacy, dest
    aliases = json.loads((src / "aliases.json").read_text())
    for name, target in aliases.items():
        if not all(re.fullmatch(r"[a-zA-Z0-9_-]+", key) for key in (name, target)):
            raise ValueError("Nombre de cursor no válido")
        for family in ("cursors", "cursors_scalable"):
            if not (src / family / target).exists() or (src / family / name).exists():
                raise ValueError(f"Alias no válido: {name}")
            path = dest / family / name
            if path.is_symlink() and os.readlink(path) == target:
                continue
            if path.is_symlink() or path.exists():
                raise ValueError(f"Alias de cursor ya ocupado: {path}")
            yield path, target


def detect_login(service=Path("/etc/systemd/system/display-manager.service")):
    name = service.resolve().name
    if name == "sddm.service":
        return "sddm"
    if name in {"plasmalogin.service", "plasma-login-manager.service", "plasma-login.service"}:
        return "plasmalogin"
    return None


def greeter_files(manager):
    """Fixed destinations only. Leave selection, authentication and service state to KDE."""
    if manager not in ("sddm", "plasmalogin"):
        raise ValueError("Gestor de acceso desconocido")
    for mode in MODES:
        identifier = "Beryllium" + mode
        wallpaper = SOURCE / "wallpapers" / identifier
        if manager == "plasmalogin":
            target = Path("/usr/share/wallpapers") / identifier
            for rel in (Path("metadata.json"), WALL):
                yield target / rel, (wallpaper / rel).read_bytes()
        else:
            target = Path("/usr/share/sddm/themes") / identifier
            theme = SOURCE / "sddm/Beryllium"
            meta = (theme / "metadata.desktop").read_text().replace(
                "Name=Beryllium\n", f"Name=Beryllium {mode}\n").replace(
                "Theme-Id=beryllium\n", f"Theme-Id={identifier}\n")
            yield target / "Main.qml", (theme / "Main.qml").read_bytes()
            yield target / "theme.conf", (theme / "theme.conf").read_text().replace(
                "Mode=Light", f"Mode={mode}").encode()
            yield target / "background.jpg", (wallpaper / WALL).read_bytes()
            yield target / "preview.png", (SOURCE / f"docs/sddm-{mode}.png").read_bytes()
            yield target / "metadata.desktop", meta.encode()


def login_plan(manager):
    files = []
    for path, content in greeter_files(manager):
        if any(parent.is_symlink() for parent in path.parents):
            raise ValueError(f"Hay un enlace en la ruta de acceso. Revisa el destino: {path}")
        if path.is_symlink() or (path.exists() and path.read_bytes() != content):
            raise ValueError(f"Destino de acceso modificado: {path}. No se sobrescribirá.")
        if not path.exists():
            files.append((path, content))
    return files


def publish_login(manager, files, dry_run):
    if files and not dry_run and not shutil.which("sudo"):
        raise ValueError("Se necesita sudo para instalar los recursos de inicio de sesión.")
    print("Recursos para", manager)
    if dry_run:
        for path, _ in files:
            print("+", path)
        return
    with tempfile.TemporaryDirectory() as work:
        for i, (path, content) in enumerate(files):
            print("+", path)
            src = Path(work) / str(i)
            src.write_bytes(content)
            subprocess.run(["sudo", "/usr/bin/install", "-D", "-m", "0644", src, path], check=True)
    print("Selecciona el fondo o tema en Preferencias del sistema. El gestor actual sigue activo.")
