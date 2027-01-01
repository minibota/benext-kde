#!/usr/bin/env python3
"""Install BeNext KDE for Plasma 6. Run as your regular user without sudo."""
import argparse
import io
import hashlib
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

from beryllium import audit, fonts, office, panels, panel_fonts, upgrade, wallpaper
from beryllium.resources import (SOURCE, MODES, CURSOR, assets, extras, panel_assets, icon_assets, window_controls, cursor_links,
                                  detect_login, login_plan, publish_login, unsafe_parent)

PLUGIN = "org.minibota.beryllium"
PLUGIN_FILE = PLUGIN + ".so"
STYLE_FILE = "berylliumstyle.so"
DESTINATIONS = {PLUGIN_FILE: "org.kde.kdecoration3", STYLE_FILE: "styles"}
PACKAGE_VERSION = Path("/usr/share/benext-native/version")
PACKAGE_ROOTS = (Path("/usr/lib/x86_64-linux-gnu/qt6/plugins"), Path("/usr/lib64/qt6/plugins"))

# KWin uses the previous group name even for KDecoration3 plugins.
SETTINGS = {
    "ColorScheme": ("kdeglobals", "General", "ColorScheme"),
    "library": ("kwinrc", "org.kde.kdecoration2", "library"),
    "NoPlugin": ("kwinrc", "org.kde.kdecoration2", "NoPlugin"),
    "Icons": ("kdeglobals", "Icons", "Theme"),
    "Cursor": ("kcminputrc", "Mouse", "cursorTheme"),
    "Desktop": ("plasmarc", "Theme", "name"),
    "Splash": ("ksplashrc", "KSplash", "Theme"),
    "WidgetStyle": ("kdeglobals", "KDE", "widgetStyle"),
}


def key_args(name):
    file, group, key = SETTINGS[name]
    return ["--file", file, "--group", group, "--key", key]


def data_home():
    data = Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local/share")
    if not data.is_absolute():
        raise ValueError("XDG_DATA_HOME must be an absolute path.")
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


def plan_assets(data, *, icons_only=False, subset=None, preserve=None):
    # Only replace known unmodified files from the previous releases.
    previous = json.loads((SOURCE / "beryllium/previous.json").read_text())
    pending = {}
    unsafe = {}
    if subset is None:
        subset = icon_assets(data) if icons_only else assets(data)
    for path, content in subset:
        old_hash = None
        if preserve is not None:
            if path.parent not in unsafe:
                unsafe[path.parent] = unsafe_parent(data, path)
            if unsafe[path.parent] or path.is_symlink() or (path.exists() and not path.is_file()):
                preserve.add(path)
                continue
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f"Invalid destination for a file: {path}")
        if path.exists():
            if matches(path, content):
                continue
            old_hash = hashlib.sha256(path.read_bytes()).hexdigest()
            if old_hash not in previous.get(path.relative_to(data).as_posix(), []):
                if preserve is not None:
                    preserve.add(path)
                    continue
                raise ValueError(f"Local changes detected in {path}. Back up the file and move it aside before retrying.")
        pending[path] = (content, old_hash)
    return pending


def publish_assets(pending):
    for path, (content, old_hash) in pending.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if old_hash is None:
            with path.open("xb") as file:
                file.write(content)
            continue
        # Same-directory rename keeps an already running application on the old file.
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
            tmp = Path(out.name)
            out.write(content)
        try:
            if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != old_hash:
                raise ValueError(f"File changed during installation: {path}")
            tmp.chmod(path.stat().st_mode & 0o777)
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def run(cmd, **kwargs):
    print("+", shlex.join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True, **kwargs)


def staged_plugin(stage, filename=PLUGIN_FILE):
    if filename not in DESTINATIONS:
        raise ValueError("Unknown plugin.")
    plugins = list(stage.rglob(filename))
    if len(plugins) != 1:
        raise ValueError(f"Expected exactly one copy of {filename} in {stage}.")
    source = plugins[0]
    target = Path("/") / source.relative_to(stage)
    directory = r"/usr/lib(?:64)?/(?:[A-Za-z0-9_-]+/)?qt6/plugins/" + re.escape(DESTINATIONS[filename])
    if not re.fullmatch(directory, str(target.parent)) or source.resolve() != source:
        raise ValueError(f"Unsupported plugin installation path: {target}")
    if not source.is_file() or source.read_bytes()[:4] != b"\x7fELF":
        raise ValueError(f"The build did not produce an ELF library at {source}.")
    return source, target


def check_plugin(source, target, replace):
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise ValueError(f"Invalid plugin destination: {target}")
    if target.exists():
        if target.read_bytes() == source.read_bytes():
            print("Plugin already installed:", target)
            return False
        if not replace:
            raise ValueError(f"A different version of {target} is installed. Use --replace-plugins to update it.")
    return True


def deploy_plugin(source, target, replace):
    if not check_plugin(source, target, replace):
        return
    # Keep KWin's existing mapping intact. Only install and rename a single file as root.
    if not shutil.which("sudo"):
        raise ValueError("Installing native plugins requires sudo. Use --skip-plugins to skip both plugins.")
    temporary = target.with_name(".beryllium-" + secrets.token_hex(12))
    run(["sudo", "/usr/bin/install", "-D", "-m", "0644", source, temporary])
    try:
        run(["sudo", "/usr/bin/mv", "-fT", temporary, target])
    except (OSError, subprocess.CalledProcessError):
        print("If this temporary file remains, remove it:", temporary, file=sys.stderr)
        raise
    print("Plugin installed:", target)


def save_legacy_plugins(plugins):
    """0.x activation recorded ownership of both settings but no build receipt."""
    directory = backup_path().parent / "legacy-plugins"
    for src, dst in plugins:
        if not dst.exists() or dst.is_symlink() or not dst.is_file():
            raise ValueError(f"Missing or nonstandard legacy plugin: {dst}. Check the system installation.")
        content = dst.read_bytes()
        marker = b"BerylliumFactory" if dst.name == PLUGIN_FILE else b"BerylliumStylePlugin"
        if not content.startswith(b"\x7fELF") or marker not in content:
            raise ValueError(f"Unrecognized native plugin at {dst}. Keeping both plugins.")
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        if directory.is_symlink():
            raise ValueError("Invalid legacy backup directory.")
        backup = directory / dst.name
        if backup.exists() or backup.is_symlink():
            if backup.is_symlink() or (content != src.read_bytes() and content != backup.read_bytes()):
                raise ValueError(f"Legacy plugin changed since backup: {dst}")
        else:
            with backup.open("xb") as out:
                out.write(content)
    print("Saved the previous native plugins to", directory)


def packaged_plugins():
    """Keep the system package manager in control of both libraries."""
    if PACKAGE_VERSION.is_symlink() or (PACKAGE_VERSION.exists() and not PACKAGE_VERSION.is_file()):
        raise ValueError("Invalid benext-native package record. Repair the system package first.")
    if not PACKAGE_VERSION.exists():
        return False
    expected = json.loads((SOURCE / "decoration/beryllium.json").read_text())["KPlugin"]["Version"]
    if PACKAGE_VERSION.read_text().strip() != expected:
        raise ValueError(f"Install benext-native {expected} with your package manager before running this installer.")
    for root in PACKAGE_ROOTS:
        paths = [root / folder / name for name, folder in DESTINATIONS.items()]
        if all(path.is_file() and not path.is_symlink() for path in paths):
            for path in paths:
                with path.open("rb") as stream:
                    if stream.read(4) != b"\x7fELF":
                        raise ValueError(f"Invalid native plugin at {path}. Reinstall benext-native.")
            return True
    raise ValueError("Incomplete benext-native package. Reinstall it with your package manager.")


def build_plugins(replace, dry_run, *, managed=None, legacy=False):
    if packaged_plugins():
        print("Using the installed benext-native package. No local build needed.")
        return
    if dry_run:
        print("Dry run: CMake would build the BeNext plugins as your current user.")
        for name, folder in DESTINATIONS.items():
            print(f"System plugin (requires sudo): <Qt6>/plugins/{folder}/{name}")
        return
    with tempfile.TemporaryDirectory(prefix="beryllium-") as tmp:
        build = Path(tmp).resolve() / "build"
        stage = build.parent / "stage"
        run(["cmake", "-S", SOURCE, "-B", build, "-DCMAKE_BUILD_TYPE=Release",
             "-DCMAKE_INSTALL_PREFIX=/usr", "-DBUILD_TESTING=OFF"])
        run(["cmake", "--build", build, "--target", "beryllium", "berylliumstyle", "--parallel", "2"])
        run(["cmake", "--install", build], env={**os.environ, "DESTDIR": str(stage)})
        plugins = [staged_plugin(stage, name) for name in DESTINATIONS]
        if legacy:
            save_legacy_plugins(plugins)
            replace = True
        if managed is not None:
            # A user record can identify a previous build, never select a system path.
            for src, dst in plugins:
                if (dst.is_symlink() or not dst.is_file()
                        or hashlib.sha256(dst.read_bytes()).hexdigest() != managed[dst.name]):
                    raise ValueError(f"Unverified or modified native plugin at {dst}. Keeping both plugins.")
            replace = True
        todo = [(src, dst) for src, dst in plugins if check_plugin(src, dst, replace)]
        for src, dst in todo:
            deploy_plugin(src, dst, replace)
        receipt = {src.name: hashlib.sha256(src.read_bytes()).hexdigest() for src, _ in plugins}
        receipt["source"] = upgrade.native_source()
        wallpaper.write_backup(backup_path().with_name("native.json"), receipt)


def reconfigure():
    if shutil.which("gdbus"):
        result = subprocess.run(["gdbus", "call", "--session", "--dest", "org.kde.KWin",
                                 "--object-path", "/KWin", "--method", "org.kde.KWin.reconfigure"])
        if result.returncode == 0:
            return
    print("If the window decoration has not changed, log out and back in.")


def backup_path():
    root = Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local/state")
    if not root.is_absolute():
        raise ValueError("XDG_STATE_HOME must be an absolute path.")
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
        raise ValueError(f"Invalid appearance backup: {path}")
    return values


def remember(controls):
    path = backup_path()
    if path.is_symlink():
        raise ValueError(f"The backup file must not be a symbolic link: {path}")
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
    print("Saved previous settings to", path)


def apply_theme(mode, decoration, dry_run, restore=False, keep_wallpaper=False):
    if restore:
        values = saved_appearance()
        if not values and backup_path().with_name("wallpapers.json").exists():
            if not dry_run:
                wallpaper.apply(data_home(), backup_path().parent, None, True)
            return
        if not values:
            raise ValueError("No saved appearance settings to restore.")
    else:
        values = {"ColorScheme": "Beryllium" + mode,
                  "Icons": "BerylliumDark" if mode == "Dark" else "Beryllium",
                  "Cursor": CURSOR, "Desktop": "Beryllium" + mode,
                  "Splash": "org.minibota.beryllium." + mode.lower()}
        if decoration:
            values.update(library=PLUGIN, NoPlugin="false", WidgetStyle="Beryllium")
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
            print("Dry run:", shlex.join(cmd))
        if not keep_wallpaper:
            print("Dry run: update static wallpapers through Plasma.")
        return
    for tool in {cmd[0] for cmd in commands} | {"kreadconfig6"}:
        if not shutil.which(tool):
            raise ValueError(f"Could not find {tool}. You can change the appearance in System Settings.")
    if not restore:
        remember(values)
        print("To restore your previous appearance, run python3 install.py --restore")
    for cmd in commands:
        run(cmd)
    if "library" in values:
        reconfigure()
    if not keep_wallpaper:
        wallpaper.apply(data_home(), backup_path().parent, mode, restore)
    print("Restart applications to refresh menus. You may need to log out and back in to refresh icons and cursors.")
    if restore:
        backup_path().unlink()
        print("Previous appearance restored. Both themes remain installed.")


def activate_extras(args, data):
    if args.fonts:
        fonts.apply(backup_path().parent, dry_run=args.dry_run)
    if args.refresh_panels:
        panels.refresh(backup_path().parent, dry_run=args.dry_run)
    if args.office:
        variant = args.mode or ("Light" if args.apply else None)
        if args.office != "auto":
            variant = args.office
        office.register(data / "beryllium/office/BerylliumIcons.oxt", backup_path().parent,
                        variant, dry_run=args.dry_run, optional=args.apply)
    if args.layout:
        state = backup_path().parent
        panels.apply(state, dry_run=args.dry_run, merge=args.merge_panels)
        if args.apply and args.fonts:
            panel_fonts.apply(state, dry_run=args.dry_run, preserve=True, bottom=panels.owned_bottom(state))


def refresh_ui(data, dry_run):
    controls = list(window_controls(data))
    pending = plan_assets(data, subset=controls)
    if not controls:
        print("No BeNext icon theme installed in the user profile. Skipping window controls.")
    else:
        print("BeNext window controls to update:", len(pending))
        if not dry_run:
            publish_assets(pending)
            for root in {path.parents[2] for path in pending}:
                # GTK uses the theme directory timestamp to invalidate its icon cache.
                os.utime(root, follow_symlinks=False)
            print("Fully quit and reopen Firefox and other GTK applications to reload the icons.")
    panel_fonts.apply(backup_path().parent, dry_run=dry_run)


def update_plugins(state, dry_run):
    if packaged_plugins():
        print("Using the installed benext-native package. Both plugins remain package-managed.")
        return
    receipt = upgrade.native_receipt(state, DESTINATIONS)
    if not receipt:
        if {"library", "WidgetStyle"} <= saved_appearance().keys():
            print("Migrating the previous BeNext native plugins with a backup.")
            build_plugins(False, dry_run, legacy=True)
        else:
            print("No managed native installation. Leaving system plugins in place.")
    elif receipt["source"] == upgrade.native_source():
        print("Native plugin sources unchanged. No rebuild needed.")
    else:
        build_plugins(False, dry_run, managed=receipt)


def update_panels(state, active, dry_run):
    panels.apply(state, dry_run=dry_run)
    bottom = panels.owned_bottom(state)
    if bottom:
        panels.refresh(state, dry_run=dry_run, owner=bottom["owner"])
    if active:
        panel_fonts.apply(state, dry_run=dry_run, preserve=True, bottom=bottom)


def update_login(dry_run):
    manager = detect_login()
    if not manager:
        print("No supported display manager detected. Login assets unchanged.")
        return
    files = login_plan(manager, preserve=True)
    if files:
        publish_login(manager, files, dry_run)
    else:
        print(f"No new login assets needed for {manager}.")


def update(data, dry_run):
    """Refresh a desktop in place without resetting the active appearance."""
    state = backup_path().parent
    # Fail before any desktop writes if the system package and installer differ.
    packaged_plugins()
    if not upgrade.installed(data, state):
        # Reserved for the launcher. Every other failure must stop automatic setup.
        print("No installed BeNext desktop detected.")
        raise SystemExit(3)
    kept = set()
    pending = plan_assets(data, preserve=kept)
    links = list(cursor_links(data, preserve=kept))
    print("Dry run." if dry_run else "Update.", len(pending), "asset changes,", len(links),
          "new cursor aliases,", len(kept), "custom or linked paths preserved.")
    for path in sorted(kept)[:12]:
        print("Keeping", path)
    if not dry_run:
        publish_assets(pending)
        for path, target in links:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.symlink_to(target)
        for theme in ("Beryllium", "BerylliumDark"):
            directory = data / "icons" / theme
            if any(path.is_relative_to(directory) for path in pending):
                os.utime(directory, follow_symlinks=False)

    try:
        active = office.desktop_variant(fallback=False)
    except (OSError, subprocess.SubprocessError) as error:
        print(f"Could not read the active color scheme: {error}", file=sys.stderr)
        active = None
    print("Current BeNext variant:", active or "inactive", "(unchanged)")
    extension = data / "beryllium/office/BerylliumIcons.oxt"
    if extension in kept:
        print("Keeping the local Office extension. Skipping automatic registration.")
    else:
        office.register(SOURCE / "office/BerylliumIcons.oxt", state, active,
                        dry_run=dry_run, optional=True, preserve=True)

    # Try all components even if Plasma is locked. Never treat a partial
    # migration as success or let the launcher fall back to a clean install.
    incomplete = []
    for name, action, args in (("Plasma panels", update_panels, (state, active)),
                               ("Native plugins", update_plugins, (state,)),
                               ("Login assets", update_login, ())):
        try:
            action(*args, dry_run=dry_run)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            print(f"{name} update incomplete: {error}", file=sys.stderr)
            if name != "Login assets":
                incomplete.append(name)
    if incomplete:
        raise ValueError("Incomplete update (" + ", ".join(incomplete) + "). Fix the error and rerun the installer.")
    if not dry_run:
        print("Desktop assets updated. Reopen applications and sign out and back in to reload Plasma.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=MODES,
                        help="Variant to activate with --apply (default: Light). Both variants are installed.")
    parser.add_argument("--switch", choices=MODES, help="Switch between installed variants without rebuilding")
    parser.add_argument("--restore", action="store_true", help="Restore the previous appearance and any saved panel layout")
    parser.add_argument("--apply", action="store_true", help="Apply the desktop theme and, if installed, the window decoration")
    parser.add_argument("--dry-run", action="store_true", help="Show planned actions without building, copying or applying anything")
    parser.add_argument("--update", action="store_true",
                        help="Update an installed desktop in place and preserve local customizations")
    parser.add_argument("--layout", action="store_true", help="Install the BeNext bottom panel and desktop Pulse")
    parser.add_argument("--merge-panels", action="store_true",
                        help="Compatibility alias used with --layout")
    parser.add_argument("--refresh-panels", action="store_true",
                        help="Update the widgets, task buttons and original Kickoff icon without rebuilding panels")
    parser.add_argument("--fonts", action="store_true", help="Apply the preview typography with Noto Sans and Noto Sans Mono")
    parser.add_argument("--restore-fonts", action="store_true", help="Restore only your previous desktop fonts")
    parser.add_argument("--refresh-ui", action="store_true",
                        help="Update BeNext window controls, the Plasma shell font and the primary bottom clock")
    parser.add_argument("--restore-panel-fonts", action="store_true",
                        help="Restore the Plasma shell and clock fonts without changing other settings")
    parser.add_argument("--restore-layout", action="store_true", help="Restore only the previous panel layout")
    parser.add_argument("--office", nargs="?", const="auto", choices=(*MODES, "auto"),
                        help="Install and activate LibreOffice colors and icons, defaulting to the active BeNext variant")
    parser.add_argument("--restore-office", action="store_true", help="Restore only the previous LibreOffice appearance")
    parser.add_argument("--keep-wallpaper", action="store_true", help="Keep the current wallpaper")
    parser.add_argument("--login", choices=["auto", "sddm", "plasmalogin", "both"], nargs="?", const="auto",
                        help="Install system-wide login assets without changing the display manager or activating the assets")
    parser.add_argument("--login-only", choices=["auto", "sddm", "plasmalogin", "both"], nargs="?", const="auto",
                        help="Install only login assets. Keep the desktop and sign-in configuration unchanged")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--skip-decoration", "--skip-plugins", action="store_true", help="Skip the KWin and Qt style plugins. Installing login assets still requires sudo.")
    group.add_argument("--replace-decoration", "--replace-plugins", action="store_true", help="Replace existing versions of the native plugins")
    icons = parser.add_mutually_exclusive_group()
    icons.add_argument("--icons-only", action="store_true",
                       help="Install only the Light and Dark icons, leaving preferences unchanged")
    icons.add_argument("--audit-icons", action="store_true",
                       help="Check icon coverage for local launchers without installing anything")
    args = parser.parse_args()
    for option in ("update", "refresh_ui", "restore_panel_fonts", "restore_office", "login_only"):
        if getattr(args, option) and any(v for k, v in vars(args).items() if k not in (option, "dry_run")):
            parser.error("Use --" + option.replace("_", "-") + " on its own or with --dry-run.")
    if args.merge_panels and not args.layout:
        parser.error("Use --layout for the BeNext bottom panel.")
    if args.apply:
        args.layout = True
    optional = args.layout or args.office or args.refresh_panels or args.fonts
    if args.restore_fonts and any(v for k, v in vars(args).items() if k not in ("restore_fonts", "dry_run")):
        parser.error("Use --restore-fonts on its own.")
    if args.refresh_panels and any(v for k, v in vars(args).items() if k not in ("refresh_panels", "fonts", "dry_run")):
        parser.error("Use --refresh-panels on its own or with --fonts.")
    if args.restore_layout and (optional or args.apply or args.restore or args.switch or args.mode
                                or args.login or args.skip_decoration or args.replace_decoration or args.keep_wallpaper):
        parser.error("Use --restore-layout on its own.")
    if (args.icons_only or args.audit_icons) and (optional or args.restore_layout or
            args.mode or args.apply or args.restore or args.switch or args.keep_wallpaper
            or args.login or args.skip_decoration or args.replace_decoration):
        parser.error("Use --icons-only or --audit-icons on its own, without desktop options.")
    if args.restore and args.keep_wallpaper:
        parser.error("--restore also restores saved wallpapers. Omit --keep-wallpaper.")
    if args.office and args.office != "auto" and (args.apply or args.mode or args.switch):
        parser.error("Use --office Light or --office Dark separately, or omit its variant to follow the desktop.")
    if args.restore or args.switch:
        if ((args.restore and args.switch) or args.layout or args.refresh_panels or args.fonts
                or (args.restore and args.office) or args.mode or args.apply
                or args.login or args.skip_decoration or args.replace_decoration):
            parser.error("Use --switch or --restore separately, without installation options.")
    if os.geteuid() == 0 and not (args.dry_run or args.audit_icons):
        parser.error("Run the installer as your regular user without sudo.")
    try:
        data = data_home()
        if args.update:
            update(data, args.dry_run)
            return
        if args.restore_office:
            office.restore(backup_path().parent, dry_run=args.dry_run)
            return
        if args.refresh_ui:
            refresh_ui(data, args.dry_run)
            return
        if args.restore_panel_fonts:
            panel_fonts.apply(backup_path().parent, restore=True, dry_run=args.dry_run)
            return
        if args.audit_icons:
            audit.report(data)
            return
        if args.icons_only:
            pending = plan_assets(data, icons_only=True)
            print(f"Light and Dark icons in {data / 'icons'} · {len(pending)} files to install")
            if not args.dry_run:
                publish_assets(pending)
                print("Icon themes installed. Your preferences are unchanged.")
                print("To check local icon coverage, run python3 install.py --audit-icons")
            return
        if args.restore_layout:
            panels.apply(backup_path().parent, restore=True, dry_run=args.dry_run)
            return
        if args.restore_fonts:
            fonts.apply(backup_path().parent, restore=True, dry_run=args.dry_run)
            return
        if optional and not (args.apply or args.mode or args.switch or args.login or args.keep_wallpaper
                             or args.skip_decoration or args.replace_decoration):
            files = panel_assets(data) if args.refresh_panels else extras(data, layout=args.layout, office=args.office)
            pending = plan_assets(data, subset=files)
            print(f"Optional assets in {data} · {len(pending)} files to install")
            if not args.dry_run:
                publish_assets(pending)
            activate_extras(args, data)
            return
        detected = detect_login()
        requested = args.login_only or args.login
        manager = detected if requested == "auto" else requested
        print("Display manager:", detected or "not detected", "(unchanged)")
        if requested and not manager:
            print("No supported login manager detected. Choose sddm or plasmalogin explicitly if appropriate.")
        managers = ("sddm", "plasmalogin") if manager == "both" else ([manager] if manager else [])
        greeters = {name: login_plan(name) for name in managers}
        if args.login_only:
            for name, files in greeters.items():
                publish_login(name, files, args.dry_run)
            return
        if args.restore:
            state = backup_path().parent
            extras_saved = (state / "fonts.json").exists() or (state / "panels.json").exists()
            if (state / office.profile.BACKUP).exists():
                office.restore(state, dry_run=args.dry_run)
                extras_saved = True
            if (state / panel_fonts.BACKUP).exists():
                panel_fonts.apply(state, restore=True, dry_run=args.dry_run)
                extras_saved = True
            if (state / "fonts.json").exists():
                fonts.apply(state, restore=True, dry_run=args.dry_run)
            if (state / "panels.json").exists():
                panels.apply(state, restore=True, dry_run=args.dry_run)
            if extras_saved and not (backup_path().exists() or (state / "wallpapers.json").exists()):
                return
            apply_theme(None, False, args.dry_run, restore=True)
            return
        if args.switch:
            required = [data / "color-schemes" / f"Beryllium{args.switch}.colors",
                        data / "plasma/desktoptheme" / f"Beryllium{args.switch}" / "metadata.json",
                        data / "icons" / CURSOR / "index.theme"]
            if not all(path.is_file() for path in required):
                raise ValueError("Run python3 install.py to install both variants before switching.")
            apply_theme(args.switch, False, args.dry_run, keep_wallpaper=args.keep_wallpaper)
            state = backup_path().parent
            if args.office or (state / office.profile.BACKUP).exists():
                office.register(SOURCE / "office/BerylliumIcons.oxt", state, args.switch,
                                dry_run=args.dry_run, optional=True)
            return
        print("Included variants: BeNext Light and BeNext Dark")
        pending = plan_assets(data)
        links = list(cursor_links(data))
        if not args.skip_decoration:
            build_plugins(args.replace_decoration, args.dry_run)
        updates = sum(old is not None for _, old in pending.values())
        print(f"Assets in {data}: {len(pending) - updates} new files, {updates} updates and {len(links)} new aliases")
        if not args.dry_run:
            publish_assets(pending)
            for path, target in links:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(target)
        for name, files in greeters.items():
            publish_login(name, files, args.dry_run)
        if not args.dry_run:
            print("To check local icon coverage, run python3 install.py --audit-icons")
        for browser in ("chrome", "firefox"):
            print(browser, data / "beryllium" / browser, "(Light and Dark)")
        print("LibreOffice and OpenOffice", data / "beryllium/office")
        print("Workspaces and Pulse", data / "plasma/plasmoids")
        if not args.layout:
            print("Use --apply to activate BeNext or --layout to set up the bottom panel.")
        if args.apply:
            apply_theme(args.mode or "Light", not args.skip_decoration, args.dry_run, keep_wallpaper=args.keep_wallpaper)
        activate_extras(args, data)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
