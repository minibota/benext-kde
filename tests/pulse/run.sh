#!/bin/sh
set -eu
tests=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software QT_SCALE_FACTOR=1
runner=${QMLTESTRUNNER:-qmltestrunner}
"$runner" -input "$tests/tst_pulse.qml"
if [ "${1-}" = --sensors ]; then
    "$runner" -input "$tests/tst_sensors.qml"
fi
