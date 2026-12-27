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

SOURCE = Path(__file__).resolve().parent
MODES = ("Light", "Dark")
PLUGIN = "org.minibota.beryllium"
PLUGIN_FILE = PLUGIN + ".so"
# KWin uses the previous group name even for KDecoration3 plugins.
KWIN_GROUP = ["--file", "kwinrc", "--group", "org.kde.kdecoration2"]


def assets(data):
    """Only distribute known files, even in a checkout with build directories."""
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
        print("Solo la instalación del módulo requiere sudo: <Qt6>/plugins/org.kde.kdecoration3/" + PLUGIN_FILE)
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
        key in {"ColorScheme", "library", "NoPlugin"} and isinstance(value, str)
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
    for key in ["ColorScheme", "library", "NoPlugin"]:
        if key in missing:
            args = ["--file", "kdeglobals", "--group", "General"] if key == "ColorScheme" else KWIN_GROUP
            saved[key] = subprocess.check_output(
                ["kreadconfig6", *args, "--key", key], text=True).strip()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as tmp:
        json.dump(saved, tmp, indent=2)
    os.replace(tmp.name, path)
    print("Configuración guardada en", path)


def apply_theme(mode, decoration, dry_run, restore=False):
    if restore:
        values = saved_appearance()
        if not values:
            raise ValueError("No hay una configuración guardada para restaurar.")
    else:
        values = {"ColorScheme": "Beryllium" + mode}
        if decoration:
            values.update(library=PLUGIN, NoPlugin="false")
    # If no scheme had been set explicitly, use the standard light fallback.
    commands = [["plasma-apply-colorscheme", values["ColorScheme"] or "BreezeLight"]]
    for key in ("library", "NoPlugin"):
        if key in values:
            commands.append(["kwriteconfig6", "--notify", *KWIN_GROUP, "--key", key,
                             values[key] or "--delete"])
    if dry_run:
        for cmd in commands:
            print("Simulación:", shlex.join(cmd))
        return
    for tool in {cmd[0] for cmd in commands} | {"kreadconfig6"}:
        if not shutil.which(tool):
            raise ValueError(f"Falta {tool}. Usa las Preferencias del sistema para cambiar la apariencia.")
    if not restore:
        remember(values)
        print("Para restaurar la apariencia: python3 install.py --restore")
    for cmd in commands:
        run(cmd)
    if len(commands) > 1:
        reconfigure()
    if restore:
        backup_path().unlink()
        print("Apariencia restaurada. Los archivos de ambos temas permanecen instalados.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=MODES,
                        help="Variante activa con --apply (Light por defecto). Siempre se instalan las dos.")
    parser.add_argument("--switch", choices=MODES, help="Cambiar solo la paleta sin reinstalar ni compilar")
    parser.add_argument("--restore", action="store_true", help="Restaurar la apariencia anterior")
    parser.add_argument("--apply", action="store_true", help="Activar la paleta y, si se instala, la decoración")
    parser.add_argument("--dry-run", action="store_true", help="Mostrar acciones sin compilar, copiar ni activar")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--skip-decoration", action="store_true", help="Omitir la compilación, sudo y los cambios de KWin")
    group.add_argument("--replace-decoration", action="store_true", help="Sustituir una versión anterior del módulo")
    args = parser.parse_args()
    if args.restore or args.switch:
        if ((args.restore and args.switch) or args.mode or args.apply
                or args.skip_decoration or args.replace_decoration):
            parser.error("--switch y --restore solo se pueden combinar con --dry-run.")
    if os.geteuid() == 0 and not args.dry_run:
        parser.error("Ejecuta el instalador como usuario normal, sin sudo.")
    data = Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local/share")
    if not data.is_absolute():
        parser.error("XDG_DATA_HOME debe ser absoluto.")
    dm = Path("/etc/systemd/system/display-manager.service")
    print("Gestor de acceso:", dm.resolve().name if dm.exists() else "sin detectar", "(sin cambios)")
    try:
        if args.restore:
            apply_theme(None, False, args.dry_run, restore=True)
            return
        if args.switch:
            if not (data / "color-schemes" / f"Beryllium{args.switch}.colors").is_file():
                raise ValueError("Instala ambas variantes con python3 install.py antes de cambiar.")
            apply_theme(args.switch, False, args.dry_run)
            return
        print("Variantes incluidas: Beryllium Light y Beryllium Dark")
        pending = plan_assets(data)
        if not args.skip_decoration:
            build_decoration(args.replace_decoration, args.dry_run)
        for path, content in pending.items():
            print("+", path)
            if not args.dry_run:
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as file:
                    file.write(content)
        for browser in ("chrome", "firefox"):
            print(browser, data / "beryllium" / browser, "(Light y Dark)")
        if args.apply:
            apply_theme(args.mode or "Light", not args.skip_decoration, args.dry_run)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
