"""Install BeNext KDE from the embedded Git bundle. Publishing requires an explicit option."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess as sp
import sys
import tempfile
import zipfile

VERSION = "0.8.2"
REV = "__MAIN_SHA__"
DIGEST = "__BUNDLE_SHA256__"
BASE = "e13385b72d47efc619585e92375f5fe47e011550"
BUNDLE = f"benext-kde-{VERSION}.bundle"
OWNER, REPO = "minibota", "benext-kde"
FULL = OWNER + "/" + REPO
URL = "https://github.com/" + FULL
PACKAGES = ["gcc-c++", "cmake", "make", "extra-cmake-modules", "qt6-qtbase-devel",
            "kf6-kcoreaddons-devel", "kdecoration-devel", "libksysguard", "ksystemstats", "glib2"]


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


def packages(pkgs):
    if not pkgs:
        return
    require(platform.freedesktop_os_release().get("ID") == "fedora" and
            shutil.which("dnf") and shutil.which("rpm") and not Path("/run/ostree-booted").exists(),
            "Automatic dependency installation requires Fedora with DNF. See the README for dependencies.")
    missing = [p for p in pkgs if sp.run(["rpm", "-q", "--quiet", p]).returncode != 0]
    if missing:
        print("Missing Fedora packages:", ", ".join(missing), flush=True)
        run(["sudo", "dnf", "install", *missing])


def git(*args):
    return ["git", "-c", "push.followTags=false", *args]


def missing_fonts():
    if not shutil.which("fc-match"):
        return ["fontconfig", "google-noto-sans-vf-fonts", "google-noto-sans-mono-vf-fonts"]
    missing = []
    for family, package in (("Noto Sans", "google-noto-sans-vf-fonts"),
                            ("Noto Sans Mono", "google-noto-sans-mono-vf-fonts")):
        names = output(["fc-match", "-f", "%{family}", family]).split(",")
        if family not in names:
            missing.append(package)
    return missing


def payload():
    with zipfile.ZipFile(Path(sys.argv[0]).resolve()) as archive:
        data = archive.read(BUNDLE)
    require(hashlib.sha256(data).hexdigest() == DIGEST,
            "The embedded bundle failed verification. Download the launcher again.")
    return data


def checkout(folder, data):
    require(shutil.which("git"), "Git is required to read the release bundle.")
    src = folder / BUNDLE
    src.write_bytes(data)
    repo = folder / REPO
    run(git("clone", "-q", "--no-local", "--branch", "main", "--single-branch", str(src), str(repo)))
    require(output(git("rev-parse", "HEAD"), cwd=repo) == REV, "The Git revision does not match the release.")
    run(git("fsck", "--full", "--no-dangling"), cwd=repo)
    return repo


def installer(repo, *args):
    run([sys.executable, "-E", "-s", "-B", "install.py", *args], cwd=repo)


def appearance(repo):
    installer(repo, "Light", "--apply", "--fonts", "--dry-run")
    installer(repo, "Light", "--apply", "--fonts")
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


def api(endpoint):
    result = sp.run(["gh", "api", "--hostname", "github.com", endpoint],
                    stdout=sp.PIPE, stderr=sp.PIPE, text=True, timeout=45)
    require(result.returncode == 0, result.stderr.strip() or "GitHub API request failed.")
    return json.loads(result.stdout)


def publish(repo):
    """Update only the existing public main branch, without force or tags."""
    if not shutil.which("gh"):
        packages(["gh"])
    if sp.run(["gh", "auth", "status", "--hostname", "github.com"],
              stdout=sp.DEVNULL, stderr=sp.DEVNULL).returncode:
        run(["gh", "auth", "login", "--hostname", "github.com", "--web", "--git-protocol", "https"])
    user = api("user")
    require(user["login"] == OWNER and user["id"] == 1483356, "Select the minibota account in GitHub CLI.")
    endpoint = "repos/" + FULL
    target = api(endpoint)
    require(target["full_name"] == FULL and target["owner"]["id"] == user["id"]
            and target["visibility"] == "public" and not target["fork"] and not target["archived"]
            and target["default_branch"] == "main",
            "The destination does not match the expected public repository. Publishing canceled.")
    ref = endpoint + "/git/ref/heads/main"
    current = api(ref)["object"]["sha"]
    require(isinstance(current, str) and len(current) == 40 and all(c in "0123456789abcdef" for c in current),
            "GitHub did not return a valid main commit.")
    if current != REV:
        # Only commits in the verified bundle between the last release and this release are eligible.
        for old, new in ((BASE, current), (current, REV)):
            result = sp.run(git("merge-base", "--is-ancestor", old, new), cwd=repo, stderr=sp.PIPE)
            require(result.returncode == 0, "Remote main is incompatible with this release. Publishing canceled.")
        auth = ["-c", "credential.helper=", "-c", "credential.https://github.com.helper=!gh auth git-credential"]
        remote = URL + ".git"
        refs = output(git(*auth, "ls-remote", "--refs", remote, "refs/heads/main"), cwd=repo, timeout=60)
        require(refs == current + "\trefs/heads/main", "Remote main changed. Publishing canceled.")
        print(f"Fast-forwarding {FULL} main to {REV}.", flush=True)
        run(git(*auth, "push", "--no-follow-tags", remote, REV + ":refs/heads/main"), cwd=repo, timeout=600)
        require(api(ref)["object"]["sha"] == REV, "Could not verify the published commit.")
    print("Verified on GitHub:", URL + "/tree/" + REV, flush=True)


def main():
    parser = argparse.ArgumentParser(
        description=f"BeNext KDE {VERSION} for Fedora KDE. By default, install both variants, "
                    "activate Light with Noto fonts and apply the two-panel layout.", allow_abbrev=False)
    parser.add_argument("--fonts", action="store_true", help="Apply the preview fonts alone or with --refresh-panels")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--dry-run", action="store_true", help="Verify the bundle and preview installation without changes")
    group.add_argument("--restore", action="store_true", help="Restore saved preferences, panels and wallpapers")
    group.add_argument("--panels", action="store_true", help="Apply only the panel layout")
    group.add_argument("--merge-panels", action="store_true", help="Merge the layout into existing panels without reinstalling")
    group.add_argument("--refresh-panels", action="store_true", help="Refresh the BeNext launcher, task buttons and widgets in place")
    group.add_argument("--restore-fonts", action="store_true", help="Restore only the previous desktop fonts")
    group.add_argument("--restore-panels", action="store_true", help="Restore only the saved panel layout")
    group.add_argument("--publish", action="store_true", help="Activate Light, apply panels and publish main to " + FULL)
    group.add_argument("--publish-only", action="store_true", help="Publish main to " + FULL + " without changing the desktop")
    args = parser.parse_args()
    if args.fonts and any(v for k, v in vars(args).items() if k not in ("fonts", "refresh_panels")):
        parser.error("Use --fonts on its own or with --refresh-panels.")
    require(os.geteuid() != 0, "Run this launcher as a regular user without sudo.")
    data = payload()
    desktop = not args.publish_only and not args.dry_run
    full_install = desktop and not (args.panels or args.merge_panels or args.restore_panels or args.restore
                                    or args.refresh_panels or args.fonts or args.restore_fonts)
    if desktop:
        session()
    if not args.dry_run:
        needed = [] if shutil.which("git") else ["git-core"]
        if full_install:
            needed.extend(PACKAGES)
        if full_install or args.fonts:
            needed.extend(missing_fonts())
        packages(needed)
    with tempfile.TemporaryDirectory(prefix="benext-kde-") as tmp:
        repo = checkout(Path(tmp), data)
        if args.dry_run:
            installer(repo, "Light", "--apply", "--layout", "--fonts", "--dry-run")
            print("Fedora packages for BeNext:", " ".join(PACKAGES))
            return
        if args.restore_fonts:
            installer(repo, "--restore-fonts")
            return
        if args.refresh_panels or args.fonts:
            flags = ["--refresh-panels"] if args.refresh_panels else []
            if args.fonts:
                flags.append("--fonts")
            installer(repo, *flags)
            return
        if args.restore or args.restore_panels:
            installer(repo, "--restore-layout" if args.restore_panels else "--restore")
            return
        issues = []
        if desktop:
            try:
                if full_install:
                    appearance(repo)
                panels(repo, args.merge_panels)
            except (OSError, RuntimeError, sp.SubprocessError) as err:
                issues.append("Desktop: " + str(err))
        if args.publish or args.publish_only:
            try:
                publish(repo)
            except (OSError, ValueError, KeyError, RuntimeError, sp.SubprocessError) as err:
                issues.append("GitHub: " + str(err))
        if issues:
            raise RuntimeError("\n".join(issues))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError, zipfile.BadZipFile, sp.SubprocessError) as exc:
        sys.exit("BeNext: " + str(exc))
