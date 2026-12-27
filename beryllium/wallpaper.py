"""Preserve each image desktop separately through Plasma's own scripting API."""
import ast
import json
import os
import shutil
import subprocess
import tempfile

from .resources import WALL

READ = """var entries = {}, list = desktops();
for (var i = 0; i < list.length; i++) {
    var d = list[i];
    if (d.wallpaperPlugin !== "org.kde.image") continue;
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    var image = d.readConfig("Image", "");
    if (typeof image === "string") entries[String(d.id)] = image;
}
print(JSON.stringify(entries));"""

WRITE = """var entries = %s, list = desktops(), changed = [];
for (var i = 0; i < list.length; i++) {
    var d = list[i], key = String(d.id);
    if (d.wallpaperPlugin !== "org.kde.image" || !(key in entries)) continue;
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", entries[key]);
    if (d.readConfig("Image", "") === entries[key]) changed.push(key);
}
print(JSON.stringify(changed));"""


def evaluate(script):
    cmd = ["gdbus", "call", "--session", "--dest", "org.kde.plasmashell",
           "--object-path", "/PlasmaShell", "--method", "org.kde.PlasmaShell.evaluateScript",
           json.dumps(script)]
    result = subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=10)
    response, = ast.literal_eval(result.stdout.strip())
    return json.loads(response)


def validate(items):
    if not isinstance(items, dict) or not all(
        key.isdigit() and isinstance(value, str) for key, value in items.items()
    ):
        raise ValueError("Configuración de fondos no válida")
    return items


def write_backup(path, items):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as handle:
        json.dump(items, handle)
    os.replace(handle.name, path)


def apply(data, state, mode, restore):
    path = state / "wallpapers.json"
    if restore and not path.exists():
        return
    if not os.getenv("DBUS_SESSION_BUS_ADDRESS") or not shutil.which("gdbus"):
        print("Sin conexión a Plasma. Fondo sin cambiar.")
        return
    try:
        if path.is_symlink():
            raise ValueError("El historial de fondos no debe ser un enlace")
        old = validate(json.loads(path.read_text())) if path.exists() else {}
        if restore:
            targets = old
        else:
            current = validate(evaluate(READ))
            if not current:
                print("Sin escritorios de imagen fija. Se conservan los fondos actuales.")
                return
            image = data / "wallpapers" / ("Beryllium" + mode) / WALL
            if not image.is_file():
                raise ValueError("No se encontró el fondo instalado")
            write_backup(path, {**current, **old})
            targets = dict.fromkeys(current, image.as_uri())
        changed = evaluate(WRITE % json.dumps(targets))
        if not isinstance(changed, list) or not all(k in targets for k in changed):
            raise ValueError("Respuesta inesperada de Plasma")
        if restore:
            remaining = {k: v for k, v in old.items() if k not in changed}
            if remaining:
                write_backup(path, remaining)
                print("Quedan fondos de otros escritorios en", path)
            else:
                path.unlink()
        elif len(changed) != len(targets):
            print("Algunos escritorios no confirmaron el cambio. Se conserva la copia en", path)
        print("Fondos actualizados:", len(changed))
    except (OSError, ValueError, SyntaxError, TypeError, subprocess.SubprocessError) as err:
        print("No se pudo completar el cambio de fondo. Revisa las preferencias del escritorio.",
              type(err).__name__)
