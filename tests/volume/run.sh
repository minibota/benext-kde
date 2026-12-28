#!/bin/sh
# Launch each variant in a fresh process. KSVG caches the Plasma theme.
set -eu
tests=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo=$(CDPATH= cd -- "$tests/../.." && pwd)
sandbox=$(mktemp -d)
trap 'rm -rf -- "$sandbox"' EXIT
# Qt Quick Test 6.8 crops grabImage() in physical pixels at fractional scale.
export QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software QT_SCALE_FACTOR=1
export HOME="$sandbox" XDG_RUNTIME_DIR="$sandbox/runtime"
export XDG_DATA_HOME="$sandbox/share" XDG_CONFIG_HOME="$sandbox/config"
export XDG_STATE_HOME="$sandbox/state" XDG_CACHE_HOME="$sandbox/cache"
unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
mkdir -m 700 "$XDG_RUNTIME_DIR" "$XDG_CONFIG_HOME" "$XDG_DATA_HOME"
ln -s "$repo/plasma" "$XDG_DATA_HOME/plasma"

for variant in BerylliumLight BerylliumDark; do
    echo "Testing $variant"
    printf '[Theme]\nname=%s\n' "$variant" > "$XDG_CONFIG_HOME/plasmarc"
    "${QMLTESTRUNNER:-qmltestrunner}" -input "$tests"
done
