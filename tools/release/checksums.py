"""Refuse incomplete or unexpected release artifacts before publishing."""
import argparse
import hashlib
from pathlib import Path
import re


def package_names(version):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Invalid version")
    return sorted([
        "BeNextLight.tar.gz", "BeNextDark.tar.gz", "BeNextCursors.tar.gz",
        "BeNextIconsLight.tar.gz", "BeNextIconsDark.tar.gz",
        "BeNextLight.colors", "BeNextDark.colors",
        "BeNextPulse.plasmoid", "BeNextWorkspaces.plasmoid", "BeNextArrange.kwinscript",
        f"benext-native_{version}-1+deb13_amd64.deb", f"benext-native-{version}-1.fc44.x86_64.rpm",
    ])


def line(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"Expected a nonempty regular file at {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.name + "\n"


def prepare(directory, version):
    packages = package_names(version)
    expected = set(packages) | {"BeNext.pyz", "SHA256SUMS"}
    actual = {p.name for p in directory.iterdir()}
    if expected != actual:
        raise ValueError(f"Missing or unexpected release assets: {sorted(expected ^ actual)}")
    sums = directory / "SHA256SUMS"
    if sums.is_symlink() or not sums.is_file() or sums.read_text() != line(directory / "BeNext.pyz"):
        raise ValueError("Installer checksum mismatch")
    # Keep the original two-file verification flow working for installer users.
    manifest = "".join(line(directory / name) for name in packages)
    with (directory / "PACKAGES.sha256").open("x", encoding="ascii") as output:
        output.write(manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("version")
    args = parser.parse_args()
    prepare(args.directory, args.version)
