"""Install a second, identifiable Plasma panel. Keep all existing applets in place."""
from contextlib import contextmanager
import fcntl
import json
import os
import re
import secrets
import subprocess

from .resources import SOURCE
from .wallpaper import evaluate, write_backup

TEMPLATE = SOURCE / "plasma/layout-templates/org.minibota.beryllium.panel/contents/layout.js"
VISIBILITY = ("none", "autohide", "dodgewindows", "windowsgobelow")

# Plasma owns its live configuration. Only read state and change panels through it.
MANAGE = """
function visibility(p) {
    // Plasma 6.3 reports WindowsGoBelow as "none" in the scripting API.
    if (p.hiding === "none") {
        var views = new ConfigFile("plasmashellrc", "PlasmaViews")
        var group = new ConfigFile(views, "Panel " + p.id)
        if (Number(group.readEntry("panelVisibility")) === 3) return "windowsgobelow"
    }
    return p.hiding
}

function position(p, edge, hiding) {
    p.location = edge
    p.hiding = hiding
    if (p.location !== edge || visibility(p) !== hiding)
        throw new Error("Plasma no confirmó la posición del panel.")
}

function widgetIds(p) {
    return p.widgets().map(function (w) { return w.id }).sort()
}

function manage(op, state) {
    if (locked) throw new Error("Plasma tiene los elementos gráficos bloqueados.")
    var all = panels()
    var primary = all.filter(function (p) { return p.screen === 0 })
    var bottom = primary.filter(function (p) { return p.location === "bottom" })
    var previous = state.old
    var bar, old

    if (op === "restore") {
        var owned = all.filter(function (p) { return berylliumOwner(p) === state.owner })
        bar = owned[0]
        if (owned.length > 1 || (bar && (bar.locked || bar.screen !== 0 ||
            bar.location !== "bottom" || bar.type !== "org.kde.panel")))
            throw new Error("Se ha movido, bloqueado o duplicado el panel Beryllium.")
        if (bar && (!state.created || bar.id !== state.created.id ||
            JSON.stringify(widgetIds(bar)) !== JSON.stringify(state.created.widgets)))
            throw new Error("Revisa el panel Beryllium modificado o sin confirmar. Retíralo manualmente para continuar.")
        if (!bar && state.created && all.some(function (p) { return p.id === state.created.id }))
            throw new Error("No se pudo identificar con seguridad el panel Beryllium.")
        if (previous) {
            old = primary.filter(function (p) { return p.id === previous.id })[0]
            if (!old || old.locked || old.type !== "org.kde.panel" ||
                (old.location !== "top" && old.location !== "bottom") ||
                (visibility(old) !== "autohide" && visibility(old) !== previous.hiding) ||
                bottom.some(function (p) { return p !== bar && p !== old }))
                throw new Error("El panel original o su espacio han cambiado. Revisa los paneles.")
            position(old, "bottom", previous.hiding)
        }
        if (bar) bar.remove()
        return {restored: true}
    }

    berylliumCheck()
    if (all.some(berylliumOwner)) throw new Error("Ya existe un panel Beryllium.")
    old = bottom[0]
    if (old && (old.locked || old.type !== "org.kde.panel" || bottom.length > 1 ||
        primary.some(function (p) { return p.location === "top" })))
        throw new Error("Se necesita un borde horizontal libre y como máximo un panel inferior desbloqueado.")

    var plan = old ? {id: old.id, hiding: visibility(old)} : null
    if (op === "plan") return {old: plan}
    if (op !== "install" || JSON.stringify(previous) !== JSON.stringify(plan))
        throw new Error("La distribución cambió durante la preparación.")
    bar = new Panel()
    if (!bar || !bar.id) throw new Error("No se pudo crear el panel.")
    var movingOld = false
    try {
        berylliumBuild(bar, "bottom", state.owner)
        var ids = widgetIds(bar)
        if (bar.screen !== 0 || bar.location !== "bottom" || ids.length !== berylliumWidgets.length)
            throw new Error("Plasma no confirmó el panel Beryllium.")
        if (old) {
            movingOld = true
            position(old, "top", "autohide")
        }
        return {created: {id: bar.id, widgets: ids}}
    } catch (e) {
        bar.remove()
        if (movingOld) position(old, "bottom", previous.hiding)
        throw e
    }
}
try {
    print(JSON.stringify(manage(operation, snapshot)))
} catch (e) {
    print(JSON.stringify({error: String(e)}))
}
"""


def _valid_id(value):
    return type(value) is int and value > 0


def _validate(state):
    invalid = ValueError("Copia de paneles no válida.")
    if not isinstance(state, dict) or set(state) != {"owner", "old", "created"}:
        raise invalid
    owner, old, created = state["owner"], state["old"], state["created"]
    if not isinstance(owner, str) or not re.fullmatch("[0-9a-f]{32}", owner):
        raise invalid
    if old is not None and not (
        isinstance(old, dict) and set(old) == {"id", "hiding"}
        and _valid_id(old["id"]) and old["hiding"] in VISIBILITY
    ):
        raise invalid
    if created is not None and not (
        isinstance(created, dict) and set(created) == {"id", "widgets"}
        and _valid_id(created["id"]) and isinstance(created["widgets"], list)
        and created["widgets"] and all(map(_valid_id, created["widgets"]))
        and (old is None or old["id"] != created["id"])
    ):
        raise invalid
    return state


def _call(operation, state):
    script = ("(function (operation, snapshot) {\nvar berylliumInstaller = true\n"
              + TEMPLATE.read_text(encoding="utf-8") + "\n" + MANAGE
              + "})(" + json.dumps(operation) + ", " + json.dumps(state) + ")")
    try:
        result = evaluate(script)
    except (OSError, ValueError, TypeError, SyntaxError, subprocess.SubprocessError) as err:
        raise ValueError("Plasma no respondió. Comprueba la sesión y gdbus antes de reintentar.") from err
    if not isinstance(result, dict):
        raise ValueError("Respuesta de Plasma no válida.")
    if "error" in result:
        raise ValueError(result["error"])
    return result


@contextmanager
def _locked(directory):
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def apply(state, restore=False, dry_run=False):
    path = state / "panels.json"
    if dry_run:
        print("Restauraría los paneles." if restore else "Añadiría el panel inferior Beryllium de 54 px.")
        return
    with _locked(state):
        if path.is_symlink():
            raise ValueError("La copia de paneles no puede ser un enlace.")
        if path.exists():
            snapshot = _validate(json.loads(path.read_text(encoding="utf-8")))
            if not restore:
                print("Ya hay una copia de los paneles. Usa --restore-layout antes de volver a instalarlos.")
                return
            if _call("restore", snapshot).get("restored") is not True:
                raise ValueError("Plasma no confirmó la restauración. Se conserva la copia.")
            path.unlink()
            print("Distribución de paneles restaurada.")
        elif restore:
            print("No hay paneles de Beryllium pendientes de restaurar.")
        else:
            plan = _call("plan", {})
            if "old" not in plan:
                raise ValueError("Plasma no confirmó la distribución actual.")
            snapshot = _validate(dict(owner=secrets.token_hex(16), old=plan["old"], created=None))
            # Persist the original visibility and unique owner before modifying Plasma.
            write_backup(path, snapshot)
            result = _call("install", snapshot)
            if not result.get("created"):
                raise ValueError("Plasma no confirmó el panel nuevo. Se conserva la copia.")
            snapshot["created"] = result["created"]
            write_backup(path, _validate(snapshot))
            print("Panel Beryllium instalado. Copia en", path)
            if snapshot["old"]:
                print("El panel anterior sigue disponible al acercar el puntero al borde superior.")
