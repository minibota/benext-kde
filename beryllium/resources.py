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
        raise ValueError(f"Missing asset directory: {root}")
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Unexpected symbolic link in the assets: {path}")
        if path.is_file() and (path.suffix in suffixes or path.name in ("defaults", "plasmarc")):
            yield target / path.relative_to(root), path.read_bytes()


def icon_assets(data):
    for name in ("Beryllium", "BerylliumDark"):
        directory = Path("icons") / name
        yield from tree(SOURCE / directory, data / directory, {".theme", ".svg"})


def window_controls(data):
    """Only update client-side window controls in installed BeNext themes."""
    for theme in ("Beryllium", "BerylliumDark"):
        root = Path("icons") / theme
        if not (data / root / "index.theme").is_file():
            continue
        for action in ("minimize", "maximize", "restore", "close"):
            path = root / "actions/symbolic" / f"window-{action}-symbolic.svg"
            yield data / path, (SOURCE / path).read_bytes()


def extras(data, *, layout=True, office=True):
    if layout:
        # A standalone panel installation also works with Breeze and other icon themes.
        yield data / "icons/hicolor/scalable/apps/benext-launcher.svg", (SOURCE / "docs/benext.svg").read_bytes()
        for name in ("workspaces", "pulse"):
            package = Path("plasma/plasmoids") / f"org.minibota.beryllium.{name}"
            if not (SOURCE / package / "contents/ui/main.qml").is_file():
                raise ValueError(f"Missing Plasma component: {name}")
            yield from tree(SOURCE / package, data / package,
                            {".json", ".qml", ".xml", ".js", ".svg"})
        directory = Path("plasma/layout-templates/org.minibota.beryllium.panel")
        yield from tree(SOURCE / directory, data / directory, {".json", ".js"})
    if office:
        yield from tree(SOURCE / "office", data / "beryllium/office",
                        {".soc", ".png", ".oxt", ".md", ".json"})


def panel_assets(data):
    """Refresh installed Plasma styles and widgets without changing the selected theme."""
    yield from extras(data, office=False)
    for mode in MODES:
        directory = Path("plasma/desktoptheme") / ("Beryllium" + mode)
        if (data / directory / "metadata.json").is_file():
            yield from tree(SOURCE / directory, data / directory, {".svg", ".json"})


def assets(data):
    yield from extras(data)
    scripts = Path("kwin/scripts/benext-arrange")
    yield from tree(SOURCE / scripts, data / scripts, {".json", ".js"})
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
            raise ValueError(f"Unexpected cursor file: {f}")
        yield dest / "cursors" / f.name, f.read_bytes()


def unsafe_parent(root, path):
    """Do not follow links inside the destination tree when importing local changes."""
    for parent in path.parents:
        if parent == root:
            return False
        if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
            return True
    raise ValueError(f"Destination outside the data directory: {path}")


def cursor_links(data, *, preserve=None):
    src = SOURCE / "cursors" / CURSOR
    dest = data / "icons" / CURSOR
    # libXcursor may ignore XDG_DATA_HOME and search ~/.icons instead.
    legacy = Path.home() / ".icons" / CURSOR
    if preserve is not None and (unsafe_parent(data, dest) or dest.is_symlink()
                                 or (dest.exists() and not dest.is_dir())):
        preserve.add(dest)
        return
    if preserve is not None and (legacy.parent.is_symlink() or
                                 (legacy.parent.exists() and not legacy.parent.is_dir())):
        preserve.add(legacy)
    elif legacy.resolve() != dest.resolve():
        if legacy.is_symlink() or legacy.exists():
            if preserve is None:
                raise ValueError(f"A different theme already exists at {legacy}. Leaving it unchanged.")
            preserve.add(legacy)
        else:
            yield legacy, dest
    aliases = json.loads((src / "aliases.json").read_text())
    for name, target in aliases.items():
        if not all(re.fullmatch(r"[a-zA-Z0-9_-]+", key) for key in (name, target)):
            raise ValueError("Invalid cursor name")
        for family in ("cursors", "cursors_scalable"):
            if not (src / family / target).exists() or (src / family / name).exists():
                raise ValueError(f"Invalid alias: {name}")
            path = dest / family / name
            if preserve is not None and unsafe_parent(data, path):
                preserve.add(path)
                continue
            if path.is_symlink() and os.readlink(path) == target:
                continue
            if path.is_symlink() or path.exists():
                if preserve is not None:
                    preserve.add(path)
                    continue
                raise ValueError(f"Cursor alias already in use: {path}")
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
        raise ValueError("Unknown display manager")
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
                "Name=BeNext\n", f"Name=BeNext {mode}\n").replace(
                "Theme-Id=beryllium\n", f"Theme-Id={identifier}\n")
            yield target / "Main.qml", (theme / "Main.qml").read_bytes()
            yield target / "theme.conf", (theme / "theme.conf").read_text().replace(
                "Mode=Light", f"Mode={mode}").encode()
            yield target / "background.jpg", (wallpaper / WALL).read_bytes()
            yield target / "preview.png", (SOURCE / f"docs/sddm-{mode}.png").read_bytes()
            yield target / "metadata.desktop", meta.encode()


def _same_login_asset(path, content):
    installed = path.read_bytes()
    if installed == content:
        return True
    # Leave an existing greeter in place if only the package version changed.
    # Every other byte must match, including the theme name and identifier.
    if path.name == "metadata.desktop":
        version = rb"(?m)(?<=^Version=)\d+\.\d+\.\d+$"
    elif path.name == "metadata.json":
        version = rb'(?<="Version": ")\d+\.\d+\.\d+(?=")'
    else:
        return False
    return re.subn(version, b"<version>", installed, count=1) == re.subn(version, b"<version>", content, count=1)


def login_plan(manager, *, preserve=False):
    files = []
    for path, content in greeter_files(manager):
        unsafe = any(parent.is_symlink() or (parent.exists() and not parent.is_dir()) for parent in path.parents)
        if unsafe or path.is_symlink() or (path.exists() and not path.is_file()):
            if preserve:
                print("Keeping nonstandard login path", path)
                continue
            raise ValueError(f"Check the login theme destination: {path}")
        if path.exists() and not _same_login_asset(path, content):
            if preserve:
                print("Keeping customized login asset", path)
                continue
            raise ValueError(f"A different login asset exists at {path}. Leaving it unchanged.")
        if not path.exists():
            files.append((path, content))
    return files


def publish_login(manager, files, dry_run):
    if files and not dry_run and not shutil.which("sudo"):
        raise ValueError("Installing system-wide login assets requires sudo.")
    print("Login assets for", manager)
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
    print("Select the wallpaper or theme in System Settings. Your current display manager remains active.")
