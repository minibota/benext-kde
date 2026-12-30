"""Install one bottom panel and desktop Pulse through the live Plasma session."""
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
MERGE = SOURCE / "beryllium/merge-panels.js"
TOP_WIDGETS = ("org.minibota.beryllium.workspaces", "org.kde.plasma.panelspacer", "org.minibota.beryllium.pulse")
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
        throw new Error("The original panel or its position has changed. Check your panels.")
    old.location = "bottom"
    old.hiding = previous.hiding
    if (old.location !== "bottom" || visibility(old) !== previous.hiding)
        throw new Error("Plasma did not confirm the panel position.")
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
    })) throw new Error("Duplicate or unconfirmed BeNext panel. Check your panels before continuing.")
    saved.forEach(function (record) {
        var p = all.filter(function (candidate) { return candidate.id === record.id })[0]
        if (!p) return
        if (p.locked || p.type !== "org.kde.panel" || p.screen !== 0 ||
            p.location !== record.edge || berylliumOwner(p) !== state.owner ||
            JSON.stringify(berylliumWidgetIds(p)) !== JSON.stringify(record.widgets))
            throw new Error("The BeNext panel has changed. Check its position, lock state and widgets.")
    })
    if (!state.version) restoreLegacy(all, state.old, owned[0])
    owned.forEach(function (p) { p.remove() })
    return {restored: true}
}

// Upgrade the original 0.8.1 launcher in place. Never replace a custom
// launcher or touch its favorites, shortcuts, panel ID or neighboring widgets.
function refreshLauncher(state) {
    var lower = panels().filter(function (p) { return p.screen === 0 && p.location === "bottom" })
    if (lower.length !== 1 || lower[0].type !== "org.kde.panel" || lower[0].locked)
        return {launcher: "No single unlocked bottom panel found. Launcher unchanged."}
    if (state.owner && berylliumOwner(lower[0]) !== state.owner)
        return {launcher: "Keeping the existing panel's launcher."}
    var items = lower[0].widgets().filter(function (w) { return w.type === "org.kde.plasma.kickoff" })
    if (items.length !== 1) return {launcher: "No unique Kickoff widget found. Launcher unchanged."}
    var item = items[0], config = layoutItems[0][1]
    item.currentConfigGroup = ["General"]
    var icon = item.readConfig("icon", ""), label = item.readConfig("menuLabel", "")
    if (icon === config.icon && label === config.menuLabel)
        return {launcher: "The icon-only BeNext launcher is already configured."}
    if (icon !== "start-here-kde-symbolic" || (label !== "Men\\u00fa" && label !== "Menu"))
        return {launcher: "Custom Kickoff settings detected. Launcher unchanged."}
    function setButton(name, text) {
        item.writeConfig("icon", name)
        item.writeConfig("menuLabel", text)
        if (typeof item.reloadConfig === "function") item.reloadConfig()
    }
    try {
        setButton(config.icon, config.menuLabel)
        if (item.readConfig("icon", "") !== config.icon || item.readConfig("menuLabel", "") !== "")
            throw new Error("Plasma could not confirm the icon-only launcher.")
    } catch (e) {
        setButton(icon, label)
        throw e
    }
    return {launcher: "Kickoff now uses the BeNext icon without a text label."}
}

function manage(op, state) {
    if (locked) throw new Error("Plasma widgets are locked.")
    if (op === "refresh") return refreshLauncher(state)
    if (op === "restore") {
        if (state.version === 4) return restoreSingle(state)
        if (state.version === 3) {
            var remove = oldTop(state, false)
            if (remove) remove()
            return {restored: true}
        }
        return restore(state)
    }
    if (op === "plan") {
        var live = berylliumPlan()
        checkBottom(state.previous, live.bar)
        oldTop(state.previous, true)
        return live.plan
    }
    if (op === "install") return installSingle(state)
    if (op === "recover") return recoverSingle(state)
    throw new Error("Unknown layout operation.")
}
try {
    print(JSON.stringify(manage(operation, snapshot)))
} catch (e) {
    print(JSON.stringify({error: e.message || String(e)}))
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
    invalid = ValueError("Invalid panel layout backup.")
    if not isinstance(state, dict) or not isinstance(state.get("owner"), str) or not re.fullmatch(
            "[0-9a-f]{32}", state["owner"]):
        raise invalid
    if state.get("version") == 4:
        if set(state) != {"version", "owner", "plan", "previous", "created"}:
            raise invalid
        previous = state["previous"]
        if previous is not None:
            if not isinstance(previous, dict) or previous.get("version") == 4:
                raise invalid
            _validate(previous)
        plan = state["plan"]
        if (not isinstance(plan, dict) or set(plan) != {"reuse", "desktop", "menu", "missing", "monitor"}
                or type(plan["monitor"]) is not bool or not isinstance(plan["missing"], list)
                or not _valid_id(plan["desktop"]) or (plan["reuse"] is not None and not _valid_id(plan["reuse"]))):
            raise invalid
        menu = plan["menu"]
        if menu is not None and (not plan["reuse"] or not isinstance(menu, dict)
                or set(menu) != {"id", "icon", "label"} or not _valid_id(menu["id"])
                or menu["icon"] not in ("start-here-kde-symbolic", "start-here-kde", "")
                or menu["label"] not in ("Menu", "Men\u00fa", "")):
            raise invalid
        types = {TOP_WIDGETS[0], TOP_WIDGETS[2], "org.kde.plasma.kickoff", "org.kde.plasma.digitalclock"}
        if not plan["reuse"]:
            types.update({"org.kde.plasma.taskmanager", "org.kde.plasma.systemtray",
                          "org.kde.plasma.marginsseparator"})
        if (not all(isinstance(item, str) and item in types for item in plan["missing"])
                or len(set(plan["missing"])) != len(plan["missing"])
                or (not plan["reuse"] and set(plan["missing"]) != types)):
            raise invalid
        created = state["created"]
        if created is not None:
            if (not isinstance(created, dict) or set(created) != {"id", "pulse", "widgets"}
                    or (created["pulse"] is not None) != plan["monitor"]
                    or not _valid_id(created["id"]) or (plan["reuse"] and plan["reuse"] != created["id"])
                    or (created["pulse"] is not None and not _valid_id(created["pulse"]))
                    or not isinstance(created["widgets"], list)):
                raise invalid
            types = set(plan["missing"])
            ids = set()
            for item in created["widgets"]:
                if (not isinstance(item, dict) or set(item) != {"id", "type"}
                        or not _valid_id(item["id"]) or item["id"] in ids
                        or not isinstance(item["type"], str) or item["type"] not in types):
                    raise invalid
                types.remove(item["type"])
                ids.add(item["id"])
            if types:
                raise invalid
        return state
    if state.get("version") == 3:
        if (set(state) != {"version", "owner", "target", "bottom", "plugins", "created"}
                or not _valid_id(state["target"]) or not _valid_id(state["bottom"])
                or state["target"] == state["bottom"]):
            raise invalid
        plugins, created = state["plugins"], state["created"]
        if (not isinstance(plugins, list) or not plugins
                or plugins != [item for item in TOP_WIDGETS if item in plugins]
                or (TOP_WIDGETS[1] in plugins and plugins != list(TOP_WIDGETS))):
            raise invalid
        if created is not None:
            if not isinstance(created, list) or len(created) != len(plugins):
                raise invalid
            seen = set()
            for entry, name in zip(created, plugins):
                if (not isinstance(entry, dict) or set(entry) != {"id", "type"}
                        or not _valid_id(entry["id"]) or entry["id"] in seen or entry["type"] != name):
                    raise invalid
                seen.add(entry["id"])
        return state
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


def clock_family():
    # Some Plasma versions render the family and weight but ignore fontStyleName.
    # Use the condensed face's family alias only when Fontconfig resolves it.
    face = "Noto Sans Condensed Medium"
    try:
        names = subprocess.check_output(["fc-match", "--format=%{family}", face], text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return "Noto Sans"
    return face if face in names.split(",") else "Noto Sans"


def _call(operation, state):
    merge_script = MERGE.read_text(encoding="utf-8")
    family = clock_family() if operation == "install" else None
    script = ("(function (operation, snapshot) {\nvar berylliumInstaller = true\n"
              + "var berylliumClockFamily = " + json.dumps(family) + "\n"
              + TEMPLATE.read_text(encoding="utf-8") + "\n" + merge_script + "\n" + MANAGE
              + "})(" + json.dumps(operation) + ", " + json.dumps(state) + ")")
    try:
        result = evaluate(script)
    except (OSError, ValueError, TypeError, SyntaxError, subprocess.SubprocessError) as err:
        raise ValueError("Plasma did not respond. Check your session and gdbus before retrying.") from err
    if not isinstance(result, dict):
        raise ValueError("Invalid response from Plasma.")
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


def owned_bottom(state):
    """Only migrate settings on a bottom panel that BeNext actually created."""
    path = state / "panels.json"
    if path.is_symlink() or not path.is_file():
        return None
    snapshot = _validate(json.loads(path.read_text(encoding="utf-8")))
    if snapshot.get("version") == 4:
        created = snapshot["created"]
        if not created:
            return None
        if not snapshot["plan"]["reuse"]:
            return {"id": created["id"], "owner": snapshot["owner"],
                    "edge": "bottom", "widgets": sorted(entry["id"] for entry in created["widgets"])}
        snapshot = snapshot["previous"] or {}
    if snapshot.get("version") == 2 and not snapshot["reuse"] and snapshot["created"]:
        return {**snapshot["created"][0], "owner": snapshot["owner"]}
    if "version" not in snapshot and snapshot.get("created"):
        return {**snapshot["created"], "owner": snapshot["owner"]}
    return None


def refresh(state, dry_run=False, *, owner=None):
    if dry_run:
        print("Dry run: update the original BeNext launcher in place. Keep existing panels and custom launchers.")
        return
    with _locked(state):
        result = _call("refresh", {"owner": owner} if owner else {})
        if not isinstance(result.get("launcher"), str):
            raise ValueError("Plasma did not confirm the launcher settings.")
        print(result["launcher"])
        print("Sign out and back in to reload the Plasma widgets and task button frames.")


def _revert_plan(path, previous):
    if previous:
        write_backup(path, previous)
    else:
        path.unlink()


def apply(state, restore=False, dry_run=False, merge=False):
    """Install or upgrade in one pass. The former merge flag is a compatibility alias."""
    path = state / "panels.json"
    if dry_run:
        print("Dry run: remove managed BeNext panels and widgets." if restore else
              "Dry run: use one bottom panel and desktop Pulse. Migrate the previous BeNext layout.")
        return
    with _locked(state):
        if path.is_symlink():
            raise ValueError("The panel layout backup must not be a symbolic link.")
        previous = _validate(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else None
        if previous and previous.get("version") == 4 and previous["created"] is None:
            result = _call("recover", previous)
            if result.get("retry") is True:
                previous = previous["previous"]
                _revert_plan(path, previous)
            elif result.get("created"):
                previous["created"] = result["created"]
                write_backup(path, _validate(previous))
            else:
                raise ValueError("Plasma could not confirm the layout. The backup has been kept.")
        if restore:
            if previous is None:
                print("No BeNext panel changes to undo.")
                return
            if _call("restore", previous).get("restored") is not True:
                raise ValueError("Plasma did not confirm the restore. The backup has been kept.")
            path.unlink()
            print("Previous panel layout restored.")
            return
        if previous and previous.get("version") == 4:
            print("The single-panel layout is already installed. Keeping your changes.")
            return
        if previous and not previous["created"]:
            raise ValueError("Unconfirmed 0.x layout. Check the panels and run --restore-layout first.")
        plan = _call("plan", {"previous": previous})
        snapshot = _validate(dict(version=4, owner=secrets.token_hex(16),
                                  plan=plan, previous=previous, created=None))
        # Persist the original IDs and ownership token before the live operation.
        write_backup(path, snapshot)
        result = _call("install", snapshot)
        if result.get("rolledBack"):
            _revert_plan(path, previous)
            raise ValueError(result["rolledBack"])
        if not result.get("created"):
            raise ValueError("Plasma did not confirm the layout. The backup has been kept.")
        snapshot["created"] = result["created"]
        write_backup(path, _validate(snapshot))
        print("BeNext bottom panel and desktop Pulse installed. Backup saved to", path)
