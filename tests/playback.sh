#!/bin/sh
# Use a private socket, cookie and null sink. Never connect to the user's mixer.
set -eu
binary=${1:?Pass the activity-test executable}
profile=$(mktemp -d /tmp/benext-audio.XXXXXXXX)
trap 'rm -rf "$profile"' EXIT
export HOME="$profile" XDG_RUNTIME_DIR="$profile" XDG_CONFIG_HOME="$profile"
export PULSE_RUNTIME_PATH="$profile/runtime" PULSE_STATE_PATH="$profile/state"
export PULSE_SERVER="unix:$profile/playback"
export BENEXT_PRIVATE_PLAYBACK=1
unset DBUS_SESSION_BUS_ADDRESS DISPLAY WAYLAND_DISPLAY
pulseaudio -n --daemonize=no --exit-idle-time=-1 --log-target=stderr \
    -L "module-native-protocol-unix socket=$profile/playback" \
    -L "module-null-sink sink_name=benext" >"$profile/pulse.log" 2>&1 &
server=$!
trap 'kill "$server" 2>/dev/null || true; wait "$server" || true; rm -rf "$profile"' EXIT
i=0
until pactl info >/dev/null 2>&1; do
    i=$((i + 1))
    if [ "$i" -gt 50 ]; then cat "$profile/pulse.log"; exit 1; fi
    sleep 0.1
done
dbus-run-session -- "$binary"
