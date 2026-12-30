#!/usr/bin/env bash
# Package the committed main branch, without staging, committing or contacting a remote.
set -euo pipefail
if (( $# < 2 || $# > 3 )); then
    echo "Usage: $0 REPOSITORY OUTPUT_DIRECTORY [EXPECTED_MAIN_SHA]" >&2
    exit 2
fi
root=$(cd -- "$(dirname -- "$0")" && pwd)
python3 -I -B - "$root/launch.py" "$@" <<'PY'
from pathlib import Path
import hashlib
import runpy
import subprocess as sp
import sys
import tempfile
from zipfile import ZipFile, ZIP_STORED

template, repo, output = (Path(arg).resolve() for arg in sys.argv[1:4])
settings = runpy.run_path(str(template))
version = settings["VERSION"]
prefix = settings["REPO"] + "/"
branch = "refs/heads/main"


def git(*args):
    return sp.check_output(["git", *args], cwd=repo)


def snapshot():
    return git("rev-parse", "--verify", branch + "^{commit}").decode().strip()


def require(condition, message):
    if not condition:
        raise SystemExit(message)


rev = snapshot()
require(len(sys.argv) == 4 or sys.argv[4] == rev, f"Expected a different main revision. Current main is {rev}.")
require(output != repo and repo not in output.parents, "Choose an output directory outside the source repository.")
output.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(prefix=".benext-", dir=output) as temp:
    staging = Path(temp)
    bundle = staging / settings["BUNDLE"]
    app = staging / f"BeNext-{version}.pyz"
    source = staging / f"benext-kde-{version}.zip"
    git("bundle", "create", str(bundle), branch)
    git("bundle", "verify", str(bundle))
    require(git("bundle", "list-heads", str(bundle)).decode().splitlines() == [rev + " " + branch],
            "Unexpected bundle contents or changed main revision.")
    git("archive", "--prefix=" + prefix, "--format=zip", "-o", str(source), rev)
    tree = {}
    for entry in git("ls-tree", "-r", "-z", rev).split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, kind, oid = meta.split()
        require(kind == b"blob", "Unsupported non-file entry: " + name.decode())
        tree[prefix + name.decode()] = oid.decode()
    with ZipFile(source) as archive:
        files = [info for info in archive.infolist() if not info.is_dir()]
        require(len(files) == len(tree) and {info.filename for info in files} == set(tree),
                "Source ZIP paths differ from the main commit.")
        for info in files:
            blob = archive.read(info)
            header = f"blob {len(blob)}\0".encode()
            oid = hashlib.sha1(header + blob, usedforsecurity=False).hexdigest()
            require(oid == tree[info.filename], "Source ZIP content differs for " + info.filename)
    digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
    code = template.read_text(encoding="utf-8")
    for marker, value in (("__MAIN_SHA__", rev), ("__BUNDLE_SHA256__", digest)):
        require(code.count(marker) == 1, "Invalid launcher placeholder: " + marker)
        code = code.replace(marker, value)
    compile(code, "__main__.py", "exec")
    with ZipFile(app, "w", compression=ZIP_STORED) as archive:
        archive.writestr("__main__.py", code.encode())
        archive.write(bundle, bundle.name)
    with ZipFile(app) as archive:
        require(archive.read("__main__.py") == code.encode()
                and hashlib.sha256(archive.read(bundle.name)).hexdigest() == digest,
                "The launcher failed its integrity check.")
    require(snapshot() == rev, "Main changed during packaging. Rebuild the release.")
    print(f"Verified {len(tree)} files from main at {rev}.")
    for item in (app, bundle, source):
        dest = item.replace(output / item.name)
        print(hashlib.sha256(dest.read_bytes()).hexdigest(), dest.name, sep="  ")
PY
