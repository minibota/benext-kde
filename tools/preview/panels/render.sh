#!/bin/sh
# Render the two desktop popups without touching any running Plasma session.
set -eu
source_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo=$(CDPATH= cd -- "$source_dir/../../.." && pwd)
out=${1:-.}
mkdir -p "$out"
cd "$out"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
export QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software QT_SCALE_FACTOR=1
export HOME="$scratch" XDG_RUNTIME_DIR="$scratch/runtime"
export XDG_DATA_HOME="$scratch/share" XDG_CONFIG_HOME="$scratch/config"
export XDG_STATE_HOME="$scratch/state" XDG_CACHE_HOME="$scratch/cache"
unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
mkdir -m 700 "$XDG_RUNTIME_DIR" "$XDG_CONFIG_HOME" "$XDG_DATA_HOME"
ln -s "$repo/plasma" "$XDG_DATA_HOME/plasma"
ln -s "$repo/icons" "$XDG_DATA_HOME/icons"
cp "$source_dir/tst_panels.qml" "$source_dir/tst_layout.qml" "$scratch/"
for mode in Light Dark; do
    printf '[Theme]\nname=Beryllium%s\n' "$mode" > "$XDG_CONFIG_HOME/plasmarc"
    cp "$repo/Beryllium$mode.colors" "$XDG_CONFIG_HOME/kdeglobals"
    "${QMLTESTRUNNER:-qmltestrunner}" -input "$scratch"
done
python3 -B "$source_dir/../office.py" "$PWD"
