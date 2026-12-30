#!/usr/bin/env bash
# Package the committed HEAD, including detached and shallow checkouts.
set -euo pipefail
if (( $# < 2 || $# > 3 )); then
    echo "Usage: $0 REPOSITORY OUTPUT_DIRECTORY [EXPECTED_COMMIT_SHA]" >&2
    exit 2
fi
python3 -I -B - "$0" "$@" <<'PY'
from pathlib import Path
import hashlib
import re
import subprocess as sp
import sys
import tempfile
from zipfile import ZipFile, ZipInfo

script, repo, output = (Path(arg).resolve() for arg in sys.argv[1:4])


def git(*args):
    return sp.check_output(["git", "--no-replace-objects", *args], cwd=repo)


def snapshot():
    return git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def write_entry(archive, name, data, mode=0o100644):
    # Fixed ZIP metadata and uncompressed bytes keep builds identical across
    # time zones, file creation masks and compression library versions.
    entry = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    entry.create_system = 3
    entry.external_attr = mode << 16
    archive.writestr(entry, data)


rev = snapshot()
require(len(sys.argv) == 4 or sys.argv[4] == rev, f"Expected a different revision. HEAD is {rev}.")
require(output != repo and repo not in output.parents, "Choose an output directory outside the source repository.")
require(script.read_bytes() == git("show", rev + ":tools/release/pack.sh"),
        "Run the packaging script from the release commit.")
tree = {}
for row in git("ls-tree", "--full-tree", "-r", "-z", rev).split(b"\0"):
    if not row:
        continue
    meta, name = row.split(b"\t", 1)
    mode, kind, oid = meta.split()
    require(kind == b"blob" and mode in (b"100644", b"100755"), f"Unsupported file: {name!r}")
    require(b"\\" not in name and not {b"", b".", b"..", b".git"}.intersection(name.split(b"/")),
            f"Unsupported path: {name!r}")
    tree[name.decode()] = (int(mode, 8), oid.decode())

output.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(prefix=".benext-", dir=output) as temp:
    staging = Path(temp)
    raw = staging / "archive.zip"
    source = staging / "source.zip"
    app = staging / "BeNext.pyz"
    checksums = staging / "SHA256SUMS"
    git("archive", "--format=zip", "-0", "-o", str(raw), rev)
    with ZipFile(raw) as files, ZipFile(source, "w") as archive:
        paths = [item.filename for item in files.infolist() if not item.is_dir()]
        require(len(paths) == len(tree) and set(paths) == set(tree), "Archive paths differ from the commit.")
        archive.comment = rev.encode("ascii")
        for path, (mode, expected) in tree.items():
            data = files.read(path)
            header = f"blob {len(data)}\0".encode()
            oid = hashlib.sha1(header + data, usedforsecurity=False).hexdigest()
            require(oid == expected, "Source content differs for " + path)
            write_entry(archive, path, data, mode)

    with ZipFile(source) as archive:
        require("install.py" in archive.namelist(), "Missing installer entry point.")
        code = archive.read("tools/release/launch.py").decode()
        project = archive.read("CMakeLists.txt").decode()
        version = re.search(r'^VERSION = "(\d+\.\d+\.\d+)"$', code, re.MULTILINE)
        require(version and re.search(r"project\(BeNext\s+VERSION\s+" + re.escape(version[1]) + r"\s", project),
                "Launcher version does not match the CMake project.")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    for marker, value in (("__REVISION__", rev), ("__SOURCE_SHA256__", digest)):
        require(code.count(marker) == 1, "Invalid launcher placeholder: " + marker)
        code = code.replace(marker, value)
    compile(code, "__main__.py", "exec")
    with ZipFile(app, "w") as archive:
        write_entry(archive, "__main__.py", code.encode())
        write_entry(archive, source.name, source.read_bytes())
    with ZipFile(app) as archive:
        require(archive.read("__main__.py") == code.encode()
                and hashlib.sha256(archive.read(source.name)).hexdigest() == digest,
                "The launcher failed its integrity check.")
    require(snapshot() == rev, "HEAD changed during packaging. Rebuild the release.")
    checksums.write_text(hashlib.sha256(app.read_bytes()).hexdigest() + "  " + app.name + "\n", encoding="ascii")
    print(f"Verified {len(tree)} files from {rev} for BeNext KDE {version[1]}.")
    print(checksums.read_text(encoding="ascii"), end="")
    for item in (app, checksums):
        item.replace(output / item.name)
PY
