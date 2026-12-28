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
cp "$source_dir/tst_panels.qml" "$scratch/"
for theme in breeze breeze-dark; do
    # Link this installation's fallback action icons only in the scratch profile.
    for size in 22 24 16; do
        directory="${BREEZE_ICONS_ROOT:-/usr/share/icons}/$theme/actions/$size"
        if [ -f "$directory/configure.svg" ] && [ -f "$directory/window-close.svg" ] &&
           [ -f "$directory/window-pin.svg" ]; then
            ln -s "$directory" "$scratch/$theme"
            break
        fi
    done
    if [ ! -d "$scratch/$theme" ]; then
        echo "Missing $theme action icons. Set BREEZE_ICONS_ROOT to the parent icons directory." >&2
        exit 1
    fi
done
for mode in Light Dark; do
    printf '[Theme]\nname=Beryllium%s\n' "$mode" > "$XDG_CONFIG_HOME/plasmarc"
    cp "$repo/Beryllium$mode.colors" "$XDG_CONFIG_HOME/kdeglobals"
    "${QMLTESTRUNNER:-qmltestrunner}" -input "$scratch/tst_panels.qml"
done
