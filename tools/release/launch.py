"""Install BeNext KDE from an embedded source snapshot."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess as sp
import sys
import tempfile
import zipfile

VERSION = "1.1.0"
REV = "__REVISION__"
DIGEST = "__SOURCE_SHA256__"
SOURCE = "source.zip"
PACKAGE_VERSION = Path("/usr/share/benext-native/version")
BUILD = {
    "dnf": ["gcc-c++", "cmake", "make", "extra-cmake-modules", "qt6-qtbase-devel",
            "kf6-kcoreaddons-devel", "kdecoration-devel"],
    "apt-get": ["build-essential", "cmake", "extra-cmake-modules", "qt6-base-dev",
                "libkf6coreaddons-dev", "libkdecorations3-dev"],
}
RUNTIME = {
    "dnf": ["libksysguard", "ksystemstats", "glib2", "pulseaudio-utils", "plasma-systemmonitor"],
    "apt-get": ["qml6-module-org-kde-ksysguard", "ksystemstats", "libglib2.0-bin",
                "pulseaudio-utils", "plasma-systemmonitor"],
}
# Only this exit code from install.py --update permits a first installation.
NOT_INSTALLED = 3


def run(cmd, **kwargs):
    return sp.run(cmd, check=True, **kwargs)


def output(cmd, **kwargs):
    return run(cmd, text=True, stdout=sp.PIPE, **kwargs).stdout.strip()


def require(test, message):
    if not test:
        raise RuntimeError(message)


def session():
    require(shutil.which("gdbus") and os.getenv("DBUS_SESSION_BUS_ADDRESS")
            and (os.getenv("WAYLAND_DISPLAY") or os.getenv("DISPLAY")),
            "Run this launcher from Konsole in your Plasma 6 desktop session.")
    for name in ("org.kde.plasmashell", "org.kde.KWin"):
        result = output(["gdbus", "call", "--session", "--dest", "org.freedesktop.DBus",
                         "--object-path", "/org/freedesktop/DBus", "--method",
                         "org.freedesktop.DBus.NameHasOwner", name], timeout=8)
        require(result == "(true,)", f"{name} is unavailable in this session.")
    for cmd in ("plasma-apply-colorscheme", "kwriteconfig6", "kreadconfig6"):
        require(shutil.which(cmd), "Missing Plasma 6 utility: " + cmd)


def package_manager():
    try:
        distro = platform.freedesktop_os_release().get("ID", "")
    except OSError:
        return None
    if distro == "fedora" and not Path("/run/ostree-booted").exists():
        return "dnf"
    if distro in ("debian", "ubuntu"):
        return "apt-get"
    return None


def missing_fonts(manager):
    families = ("Noto Sans", "Noto Sans Mono")
    packages = (("fonts-noto-core", "fonts-noto-mono") if manager == "apt-get" else
                ("google-noto-sans-vf-fonts", "google-noto-sans-mono-vf-fonts"))
    if not shutil.which("fc-match"):
        return ["fontconfig", *packages]
    return [pkg for family, pkg in zip(families, packages)
            if family not in output(["fc-match", "-f", "%{family}", family]).split(",")]


def installed(manager, package):
    if manager == "dnf":
        return sp.run(["rpm", "-q", "--quiet", package]).returncode == 0
    status = sp.run(["dpkg-query", "-W", "-f=${db:Status-Status}", package],
                    text=True, capture_output=True)
    return status.returncode == 0 and status.stdout.strip() == "installed"


def dependencies(*, fonts_only=False, dry_run=False):
    manager = package_manager()
    if manager is None:
        print("Use your distribution's packages for Qt 6, KDecoration3, Plasma and Noto fonts. "
              "See docs/INSTALL.md. Automatic dependency installation is unavailable.")
        if not dry_run:
            require(not missing_fonts(None), "Install Fontconfig, Noto Sans and Noto Sans Mono first.")
            if not fonts_only and not PACKAGE_VERSION.is_file():
                require(shutil.which("cmake"), "Install CMake and the native build dependencies first.")
        return
    required = [] if fonts_only else RUNTIME[manager]
    if not fonts_only and not PACKAGE_VERSION.is_file():
        required = BUILD[manager] + required
    packages = required + missing_fonts(manager)
    if dry_run:
        print(f"Packages to check with {manager}:", " ".join(packages))
        return
    query = "rpm" if manager == "dnf" else "dpkg-query"
    require(shutil.which(query), f"Missing package query tool: {query}")
    missing = [pkg for pkg in packages if not installed(manager, pkg)]
    if missing:
        require(shutil.which(manager) and shutil.which("sudo"),
                "Install these missing packages first: " + " ".join(missing))
        print("Missing packages:", ", ".join(missing), flush=True)
        run(["sudo", manager, "install", *missing])


def payload():
    with zipfile.ZipFile(Path(sys.argv[0]).resolve()) as archive:
        require(archive.namelist().count(SOURCE) == 1, "Missing or duplicate source archive.")
        data = archive.read(SOURCE)
    require(hashlib.sha256(data).hexdigest() == DIGEST,
            "The embedded source failed verification. Download the launcher again.")
    return data


def unpack(folder, data):
    """Only materialize regular files below a private, newly created directory."""
    repo = folder / "benext-kde"
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(archive.comment == REV.encode("ascii"), "The source revision does not match the release.")
        seen = set()
        for item in archive.infolist():
            name = item.orig_filename
            require(name == item.filename and name not in seen and "\\" not in name
                    and not {"", ".", "..", ".git"}.intersection(name.split("/"))
                    and stat.S_ISREG(item.external_attr >> 16),
                    f"Invalid file in source snapshot: {name!r}")
            seen.add(name)
        require("install.py" in seen, "The release is missing install.py.")
        repo.mkdir(mode=0o700)
        for item in archive.infolist():
            path = repo / item.filename
            path.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(item) as src, path.open("xb") as dest:
                shutil.copyfileobj(src, dest)
            if (item.external_attr >> 16) & stat.S_IXUSR:
                path.chmod(0o700)
    return repo


def installer(repo, *args):
    run([sys.executable, "-E", "-s", "-B", "install.py", *args], cwd=repo)


def install_or_update(repo, *, update_only=False, dry_run=False):
    preview = ["--dry-run"] if dry_run else []
    state = Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local/state") / "beryllium"
    # Check the existing installation before asking for build dependencies.
    # Older full installations stored the original KWin settings only.
    managed = (state / "native.json").is_file()
    backup = state / "appearance.json"
    if not managed and backup.is_file() and not backup.is_symlink():
        saved = json.loads(backup.read_text())
        managed = isinstance(saved, dict) and {"library", "WidgetStyle"} <= saved.keys()
    try:
        installer(repo, "--update", *(["--dry-run"] if managed else preview))
    except sp.CalledProcessError as error:
        # Never reset the desktop in response to an update error.
        if error.returncode != NOT_INSTALLED:
            raise
        require(not update_only, "No BeNext desktop installation found. Run without --update to install.")
    else:
        if managed:
            dependencies(dry_run=dry_run)
            if not dry_run:
                installer(repo, "--update")
        return
    print("First installation of BeNext KDE.", flush=True)
    dependencies(dry_run=dry_run)
    if dry_run:
        installer(repo, "Light", "--apply", "--layout", "--fonts", "--office", "--dry-run")
    else:
        appearance(repo)


def appearance(repo):
    installer(repo, "Light", "--apply", "--fonts", "--office", "--dry-run")
    installer(repo, "Light", "--apply", "--fonts", "--office")
    for args, value in [(["--file", "kdeglobals", "--group", "General", "--key", "ColorScheme"], "BerylliumLight"),
                        (["--file", "kwinrc", "--group", "org.kde.kdecoration2", "--key", "library"],
                         "org.minibota.beryllium")]:
        require(output(["kreadconfig6", *args]) == value,
                "Could not verify BeNext Light settings. Use --restore to restore saved preferences.")
    print("BeNext Light is active. Dark is also installed.", flush=True)


def panels(repo, merge=False):
    retry = "--merge-panels" if merge else "--panels"
    try:
        installer(repo, "--layout", *(["--merge-panels"] if merge else []))
    except sp.CalledProcessError:
        print("Could not verify the panel layout. If Plasma cannot find the widgets, "
              f"log out and back in, then run this launcher with {retry}.", file=sys.stderr)
        raise


def run_job(command):
    """Run an explicitly supplied command with an optional local result signal."""
    require(command, "Use --run followed by the command and its arguments.")
    status = sp.call(command)
    service, path = (os.getenv(key) for key in ("KONSOLE_DBUS_SERVICE", "KONSOLE_DBUS_SESSION"))
    if service and path and shutil.which("gdbus"):
        try:
            sp.run(["gdbus", "emit", "--session", "--object-path", "/org/minibota/BeNext",
                    "--signal", "org.minibota.BeNext.Result", service, path, str(status if status >= 0 else 128 - status)],
                   capture_output=True, timeout=2)
        except (OSError, sp.SubprocessError):
            pass
    return status if status >= 0 else 128 - status


def main():
    parser = argparse.ArgumentParser(
        description=f"BeNext KDE {VERSION} for KDE Plasma 6. Update an existing installation in place. On first install, "
                    "install both variants, activate Light and set up a single bottom panel and desktop Pulse.", allow_abbrev=False)
    parser.add_argument("--version", action="version", version=f"BeNext KDE {VERSION} ({REV})")
    parser.add_argument("--fonts", action="store_true", help="Apply the preview fonts alone or with --refresh-panels")
    group = parser.add_mutually_exclusive_group()
    parser.add_argument("--dry-run", action="store_true", help="Preview installation, updates, UI, Office or login changes")
    group.add_argument("--run", nargs=argparse.REMAINDER, help="Run a Konsole command and report its exit status on the title tab")
    group.add_argument("--update", action="store_true",
                       help="Update an existing desktop and migrate its BeNext panel")
    group.add_argument("--office", nargs="?", choices=("Light", "Dark", "auto"), const="auto",
                       help="Apply only the LibreOffice theme and icons. Default: follow BeNext")
    group.add_argument("--restore-office", action="store_true", help="Restore only the previous LibreOffice appearance")
    group.add_argument("--login", nargs="?", choices=("auto", "sddm", "plasmalogin", "both"), const="auto",
                       help="Install only login assets for manual selection in System Settings")
    group.add_argument("--refresh-ui", action="store_true", help="Update BeNext window controls, Plasma labels and the primary bottom clock")
    group.add_argument("--restore-panel-fonts", action="store_true", help="Restore the previous Plasma and clock fonts")
    group.add_argument("--switch", choices=("Light", "Dark"), help="Switch between installed variants without rebuilding")
    group.add_argument("--restore", action="store_true", help="Restore saved preferences, panels and wallpapers")
    group.add_argument("--panels", action="store_true", help="Apply only the panel layout")
    group.add_argument("--merge-panels", action="store_true", help=argparse.SUPPRESS)
    group.add_argument("--refresh-panels", action="store_true", help="Refresh the BeNext launcher, task buttons and widgets in place")
    group.add_argument("--restore-fonts", action="store_true", help="Restore only the previous desktop fonts")
    group.add_argument("--restore-panels", action="store_true", help="Restore only the saved panel layout")
    args = parser.parse_args()
    if args.run is not None:
        if args.dry_run or args.fonts:
            parser.error("Use --run on its own.")
        raise SystemExit(run_job(args.run))
    if args.dry_run and any(v for k, v in vars(args).items()
                            if k not in ("dry_run", "update", "refresh_ui", "office", "restore_office", "login")):
        parser.error("Use --dry-run alone or with --update, --refresh-ui, --office, --restore-office or --login.")
    if args.fonts and any(v for k, v in vars(args).items() if k not in ("fonts", "refresh_panels")):
        parser.error("Use --fonts on its own or with --refresh-panels.")
    if not args.dry_run:
        require(os.geteuid() != 0, "Run this launcher as a regular user without sudo.")
        if not (args.office or args.restore_office or args.login):
            session()
    with tempfile.TemporaryDirectory(prefix="benext-kde-") as tmp:
        repo = unpack(Path(tmp), payload())
        preview = ["--dry-run"] if args.dry_run else []
        if args.office:
            installer(repo, "--office", args.office, *preview)
        elif args.restore_office:
            installer(repo, "--restore-office", *preview)
        elif args.login:
            installer(repo, "--login-only", args.login, *preview)
        elif args.refresh_ui:
            installer(repo, "--refresh-ui", *preview)
        elif args.restore_panel_fonts:
            installer(repo, "--restore-panel-fonts")
        elif args.switch:
            installer(repo, "--switch", args.switch, "--office")
        elif args.restore_fonts:
            installer(repo, "--restore-fonts")
        elif args.refresh_panels or args.fonts:
            flags = ["--refresh-panels"] if args.refresh_panels else []
            if args.fonts:
                dependencies(fonts_only=True)
                flags.append("--fonts")
            installer(repo, *flags)
        elif args.restore or args.restore_panels:
            installer(repo, "--restore-layout" if args.restore_panels else "--restore")
        elif args.panels or args.merge_panels:
            panels(repo, args.merge_panels)
        else:
            install_or_update(repo, update_only=args.update, dry_run=args.dry_run)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, sp.SubprocessError) as exc:
        sys.exit("BeNext: " + str(exc))
