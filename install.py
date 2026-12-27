#!/usr/bin/env python3
"""Instala Beryllium en Plasma 6. Ejecutar como usuario normal, sin sudo."""
import argparse
import io
import json
import os
from pathlib import Path
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
import zipfile

from beryllium import wallpaper
from beryllium.resources import (SOURCE, MODES, CURSOR, assets, cursor_links,
                                  detect_login, login_plan, publish_login)

PLUGIN = "org.minibota.beryllium"
PLUGIN_FILE = PLUGIN + ".so"
# KWin uses the previous group name even for KDecoration3 plugins.
SETTINGS = {
    "ColorScheme": ("kdeglobals", "General", "ColorScheme"),
    "library": ("kwinrc", "org.kde.kdecoration2", "library"),
    "NoPlugin": ("kwinrc", "org.kde.kdecoration2", "NoPlugin"),
    "Icons": ("kdeglobals", "Icons", "Theme"),
    "Cursor": ("kcminputrc", "Mouse", "cursorTheme"),
    "Desktop": ("plasmarc", "Theme", "name"),
    "Splash": ("ksplashrc", "KSplash", "Theme"),
}


def key_args(name):
    file, group, key = SETTINGS[name]
    return ["--file", file, "--group", group, "--key", key]


def data_home():
    data = Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local/share")
    if not data.is_absolute():
        raise ValueError("XDG_DATA_HOME debe ser absoluto.")
    return data


def matches(path, content):
    if path.suffix != ".zip":
        return path.read_bytes() == content
    # Version 0.1 archives used the checkout timestamp.
    try:
        with zipfile.ZipFile(path) as old, zipfile.ZipFile(io.BytesIO(content)) as new:
            return (old.namelist() == ["manifest.json"]
                    and old.infolist()[0].file_size == new.infolist()[0].file_size
                    and old.read("manifest.json") == new.read("manifest.json"))
    except (zipfile.BadZipFile, RuntimeError):
        return False


def plan_assets(data):
    pending = {}
    for path, content in assets(data):
        if path.is_symlink() or (path.exists() and not matches(path, content)):
            raise ValueError(f"Archivo distinto o enlace. Conserva tu copia antes de continuar: {path}")
        if not path.exists():
            pending[path] = content
    return pending


def run(cmd, **kwargs):
    print("+", shlex.join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True, **kwargs)


def staged_plugin(stage):
    plugins = list(stage.rglob(PLUGIN_FILE))
    if len(plugins) != 1:
        raise ValueError(f"Se esperaba una única copia de {PLUGIN_FILE} en {stage}")
    source = plugins[0]
    target = Path("/") / source.relative_to(stage)
    directory = r"/usr/lib(?:64)?/(?:[A-Za-z0-9_-]+/)?qt6/plugins/org\.kde\.kdecoration3"
    if not re.fullmatch(directory, str(target.parent)) or source.resolve() != source:
        raise ValueError(f"Ruta de instalación no admitida: {target}")
    if not source.is_file() or source.read_bytes()[:4] != b"\x7fELF":
        raise ValueError(f"No se generó una biblioteca ELF: {source}")
    return source, target


def deploy_plugin(source, target, replace):
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise ValueError(f"Destino de la decoración no válido: {target}")
    if target.exists():
        if target.read_bytes() == source.read_bytes():
            print("Decoración ya instalada:", target)
            return
        if not replace:
            raise ValueError(f"Ya existe otra versión de {target}. Usa --replace-decoration para actualizar.")
    # Keep KWin's existing mapping intact. Only install and rename a single file as root.
    if not shutil.which("sudo"):
        raise ValueError("Se necesita sudo para instalar el módulo. Usa --skip-decoration para omitirlo.")
    temporary = target.with_name(".beryllium-" + secrets.token_hex(12))
    run(["sudo", "/usr/bin/install", "-D", "-m", "0644", source, temporary])
    try:
        run(["sudo", "/usr/bin/mv", "-fT", temporary, target])
    except (OSError, subprocess.CalledProcessError):
        print("Si quedó un archivo temporal, retíralo:", temporary, file=sys.stderr)
        raise
    print("Decoración instalada:", target)
    print("Si KWin tenía cargada una versión anterior, vuelve a iniciar sesión.")


def build_decoration(replace, dry_run):
    if dry_run:
        print("Simulación: CMake compilará beryllium sin privilegios.")
        print("Módulo del sistema (sudo): <Qt6>/plugins/org.kde.kdecoration3/" + PLUGIN_FILE)
        return
    with tempfile.TemporaryDirectory(prefix="beryllium-") as tmp:
        build = Path(tmp).resolve() / "build"
        stage = build.parent / "stage"
        run(["cmake", "-S", SOURCE, "-B", build, "-DCMAKE_BUILD_TYPE=Release",
             "-DCMAKE_INSTALL_PREFIX=/usr", "-DBUILD_TESTING=OFF"])
        run(["cmake", "--build", build, "--target", "beryllium", "--parallel", "2"])
        run(["cmake", "--install", build], env={**os.environ, "DESTDIR": str(stage)})
        deploy_plugin(*staged_plugin(stage), replace)


def reconfigure():
    if shutil.which("gdbus"):
        result = subprocess.run(["gdbus", "call", "--session", "--dest", "org.kde.KWin",
                                 "--object-path", "/KWin", "--method", "org.kde.KWin.reconfigure"])
        if result.returncode == 0:
            return
    print("Si no se refleja el cambio de decoración, vuelve a iniciar sesión.")


def backup_path():
    root = Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local/state")
    if not root.is_absolute():
        raise ValueError("XDG_STATE_HOME debe ser absoluto.")
    return root / "beryllium/appearance.json"


def saved_appearance():
    path = backup_path()
    if not path.exists():
        return {}
    values = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(values, dict) or "ColorScheme" not in values or not all(
        key in SETTINGS and isinstance(value, str)
        for key, value in values.items()
    ):
        raise ValueError(f"Copia de apariencia no válida: {path}")
    return values


def remember(controls):
    path = backup_path()
    if path.is_symlink():
        raise ValueError(f"La copia no puede ser un enlace: {path}")
    saved = saved_appearance()
    missing = controls.keys() - saved.keys()
    if not missing:
        return
    for key in SETTINGS:
        if key in missing:
            saved[key] = subprocess.check_output(
                ["kreadconfig6", *key_args(key)], text=True).strip()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as tmp:
        json.dump(saved, tmp, indent=2)
    os.replace(tmp.name, path)
    print("Configuración guardada en", path)


def apply_theme(mode, decoration, dry_run, restore=False, keep_wallpaper=False):
    if restore:
        values = saved_appearance()
        if not values and backup_path().with_name("wallpapers.json").exists():
            if not dry_run:
                wallpaper.apply(data_home(), backup_path().parent, None, True)
            return
        if not values:
            raise ValueError("No hay una configuración guardada para restaurar.")
    else:
        values = {"ColorScheme": "Beryllium" + mode,
                  "Icons": "BerylliumDark" if mode == "Dark" else "Beryllium",
                  "Cursor": CURSOR, "Desktop": "Beryllium" + mode,
                  "Splash": "org.minibota.beryllium." + mode.lower()}
        if decoration:
            values.update(library=PLUGIN, NoPlugin="false")
    # If no scheme had been set explicitly, use the standard light fallback.
    commands = [["plasma-apply-colorscheme", values["ColorScheme"] or "BreezeLight"]]
    for key in SETTINGS:
        if key == "ColorScheme" or key not in values:
            continue
        if key == "Desktop" and values[key] and shutil.which("plasma-apply-desktoptheme"):
            commands.append(["plasma-apply-desktoptheme", values[key]])
        else:
            commands.append(["kwriteconfig6", "--notify", *key_args(key), values[key] or "--delete"])
    if dry_run:
        for cmd in commands:
            print("Simulación:", shlex.join(cmd))
        if not keep_wallpaper:
            print("Simulación: gestionar los fondos de imagen fija mediante Plasma.")
        return
    for tool in {cmd[0] for cmd in commands} | {"kreadconfig6"}:
        if not shutil.which(tool):
            raise ValueError(f"Falta {tool}. Usa las Preferencias del sistema para cambiar la apariencia.")
    if not restore:
        remember(values)
        print("Para restaurar la apariencia: python3 install.py --restore")
    for cmd in commands:
        run(cmd)
    if "library" in values:
        reconfigure()
    if not keep_wallpaper:
        wallpaper.apply(data_home(), backup_path().parent, mode, restore)
    print("Los iconos y cursores pueden requerir volver a iniciar sesión.")
    if restore:
        backup_path().unlink()
        print("Apariencia restaurada. Los archivos de ambos temas permanecen instalados.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=MODES,
                        help="Variante activa con --apply (Light por defecto). Siempre se instalan las dos.")
    parser.add_argument("--switch", choices=MODES, help="Cambiar la apariencia sin reinstalar ni compilar")
    parser.add_argument("--restore", action="store_true", help="Restaurar la apariencia anterior")
    parser.add_argument("--apply", action="store_true", help="Activar la apariencia del escritorio y la decoración si se instala")
    parser.add_argument("--dry-run", action="store_true", help="Mostrar acciones sin compilar, copiar ni activar")
    parser.add_argument("--keep-wallpaper", action="store_true", help="Conservar el fondo actual")
    parser.add_argument("--login", choices=["auto", "sddm", "plasmalogin", "both"], nargs="?", const="auto",
                        help="Instalar recursos de acceso globales sin cambiar el gestor ni activarlos")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--skip-decoration", action="store_true", help="Omitir el módulo de KWin. Con --login aún se requiere sudo.")
    group.add_argument("--replace-decoration", action="store_true", help="Sustituir una versión anterior del módulo")
    args = parser.parse_args()
    if args.restore and args.keep_wallpaper:
        parser.error("--restore también recupera los fondos que se cambiaron.")
    if args.restore or args.switch:
        if ((args.restore and args.switch) or args.mode or args.apply
                or args.login or args.skip_decoration or args.replace_decoration):
            parser.error("--switch y --restore no admiten opciones de instalación.")
    if os.geteuid() == 0 and not args.dry_run:
        parser.error("Ejecuta el instalador como usuario normal, sin sudo.")
    try:
        data = data_home()
        detected = detect_login()
        manager = detected if args.login == "auto" else args.login
        print("Gestor de acceso:", detected or "sin detectar", "(sin cambios)")
        if args.login and not manager:
            print("Se omiten los recursos de acceso. Usa --login sddm o --login plasmalogin si procede.")
        if args.restore:
            apply_theme(None, False, args.dry_run, restore=True)
            return
        if args.switch:
            required = [data / "color-schemes" / f"Beryllium{args.switch}.colors",
                        data / "plasma/desktoptheme" / f"Beryllium{args.switch}" / "metadata.json",
                        data / "icons" / CURSOR / "index.theme"]
            if not all(path.is_file() for path in required):
                raise ValueError("Instala ambas variantes con python3 install.py antes de cambiar.")
            apply_theme(args.switch, False, args.dry_run, keep_wallpaper=args.keep_wallpaper)
            return
        print("Variantes incluidas: Beryllium Light y Beryllium Dark")
        pending = plan_assets(data)
        links = list(cursor_links(data))
        managers = ("sddm", "plasmalogin") if manager == "both" else ([manager] if manager else [])
        greeters = {name: login_plan(name) for name in managers}
        if not args.skip_decoration:
            build_decoration(args.replace_decoration, args.dry_run)
        print(f"Recursos de usuario: {len(pending)} archivos y {len(links)} alias nuevos en {data}")
        for path, content in pending.items():
            if not args.dry_run:
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as file:
                    file.write(content)
        if not args.dry_run:
            for path, target in links:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(target)
        for name, files in greeters.items():
            publish_login(name, files, args.dry_run)
        for browser in ("chrome", "firefox"):
            print(browser, data / "beryllium" / browser, "(Light y Dark)")
        if args.apply:
            apply_theme(args.mode or "Light", not args.skip_decoration, args.dry_run, keep_wallpaper=args.keep_wallpaper)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
