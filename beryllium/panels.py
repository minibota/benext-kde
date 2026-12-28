"""Install the unified Plasma layout, preserving an existing task panel."""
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

// Only the legacy single-panel layout ever moved an existing panel.
function restoreLegacy(all, previous, bar) {
    if (!previous) return
    var primary = all.filter(function (p) { return p.screen === 0 })
    var old = primary.filter(function (p) { return p.id === previous.id })[0]
    if (!old || old.locked || old.type !== "org.kde.panel" ||
        (old.location !== "top" && old.location !== "bottom") ||
        (visibility(old) !== "autohide" && visibility(old) !== previous.hiding) ||
        primary.some(function (p) { return p.location === "bottom" && p !== bar && p !== old }))
        throw new Error("El panel original o su espacio han cambiado. Revisa los paneles.")
    old.location = "bottom"
    old.hiding = previous.hiding
    if (old.location !== "bottom" || visibility(old) !== previous.hiding)
        throw new Error("Plasma no confirmó la posición del panel.")
}

function restore(state) {
    var all = panels()
    var owned = all.filter(function (p) { return berylliumOwner(p) === state.owner })
    var saved = state.created || []
    if (!state.version && state.created) {
        saved = [{id: state.created.id, edge: "bottom", widgets: state.created.widgets}]
    }
    // Validate the entire set before changing anything. A manually deleted panel
    // may be absent, but its ID must not belong to an unmarked panel.
    if (owned.length > saved.length || owned.some(function (p) {
        return !saved.some(function (record) { return record.id === p.id })
    })) throw new Error("Panel Beryllium duplicado o sin confirmar. Revisa los paneles antes de continuar.")
    saved.forEach(function (record) {
        var p = all.filter(function (candidate) { return candidate.id === record.id })[0]
        if (!p) return
        if (p.locked || p.type !== "org.kde.panel" || p.screen !== 0 ||
            p.location !== record.edge || berylliumOwner(p) !== state.owner ||
            JSON.stringify(berylliumWidgetIds(p)) !== JSON.stringify(record.widgets))
            throw new Error("El panel Beryllium ha cambiado. Revisa su posición, bloqueo y elementos.")
    })
    if (!state.version) restoreLegacy(all, state.old, owned[0])
    owned.forEach(function (p) { p.remove() })
    return {restored: true}
}

function manage(op, state) {
    if (locked) throw new Error("Plasma tiene los elementos gráficos bloqueados.")
    if (op === "restore") return restore(state)
    var reuse = berylliumPlan()
    if (op === "plan") return {reuse: reuse}
    if (op !== "install" || state.reuse !== reuse)
        throw new Error("La distribución cambió durante la preparación.")
    return {created: berylliumCreate(reuse, state.owner)}
}
try {
    print(JSON.stringify(manage(operation, snapshot)))
} catch (e) {
    print(JSON.stringify({error: String(e)}))
}
"""


def _valid_id(value):
    return type(value) is int and value > 0


def _valid_panel(panel):
    if not isinstance(panel, dict) or not _valid_id(panel.get("id")):
        return False
    ids = panel.get("widgets")
    return (isinstance(ids, list) and bool(ids) and all(map(_valid_id, ids))
            and len(set(ids)) == len(ids))


def _validate(state):
    invalid = ValueError("Copia de paneles no válida.")
    if not isinstance(state, dict) or not isinstance(state.get("owner"), str) or not re.fullmatch(
            "[0-9a-f]{32}", state["owner"]):
        raise invalid
    if set(state) == {"owner", "old", "created"}:  # 0.7.0
        old, created = state["old"], state["created"]
        if old is not None and not (
            isinstance(old, dict) and set(old) == {"id", "hiding"}
            and _valid_id(old["id"]) and old["hiding"] in VISIBILITY
        ):
            raise invalid
        if created is not None and not (
            _valid_panel(created) and set(created) == {"id", "widgets"}
            and (old is None or old["id"] != created["id"])
        ):
            raise invalid
        return state
    if set(state) != {"version", "owner", "reuse", "created"} or state["version"] != 2:
        raise invalid
    reuse, created = state["reuse"], state["created"]
    if reuse is not None and not _valid_id(reuse):
        raise invalid
    if created is not None:
        edges = ["top"] if reuse else ["bottom", "top"]
        if not isinstance(created, list) or len(created) != len(edges):
            raise invalid
        ids = {reuse}
        for entry, edge in zip(created, edges):
            if (not _valid_panel(entry) or set(entry) != {"id", "widgets", "edge"}
                    or entry["edge"] != edge or entry["id"] in ids):
                raise invalid
            ids.add(entry["id"])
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
        print("Restauraría los paneles." if restore else
              "Añadiría Workspaces y Pulse arriba (40 px) y conservaría un panel inferior compatible "
              "o crearía uno de 54 px.")
        return
    with _locked(state):
        if path.is_symlink():
            raise ValueError("La copia de paneles no puede ser un enlace.")
        if path.exists():
            snapshot = _validate(json.loads(path.read_text(encoding="utf-8")))
            if not restore:
                if "version" not in snapshot:
                    raise ValueError("Hay una distribución de 0.7.0. Ejecuta primero --restore-layout y luego --layout.")
                if not snapshot["created"]:
                    raise ValueError("Hay una instalación sin confirmar. Revisa los paneles y usa --restore-layout.")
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
            if "reuse" not in plan:
                raise ValueError("Plasma no confirmó la distribución actual.")
            snapshot = _validate(dict(version=2, owner=secrets.token_hex(16), reuse=plan["reuse"], created=None))
            # Persist the planned layout and a unique owner before modifying Plasma.
            write_backup(path, snapshot)
            result = _call("install", snapshot)
            if not result.get("created"):
                raise ValueError("Plasma no confirmó la distribución. Se conserva la copia.")
            snapshot["created"] = result["created"]
            write_backup(path, _validate(snapshot))
            print("Distribución Beryllium instalada. Copia en", path)
            if snapshot["reuse"]:
                print("Se conserva el panel inferior existente con sus preferencias.")
