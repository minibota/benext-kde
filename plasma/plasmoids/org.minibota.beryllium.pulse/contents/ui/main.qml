import QtQuick
import org.kde.plasma.plasmoid 2.0
import org.kde.plasma.core as PlasmaCore
import "Pulse.js" as Pulse

PlasmoidItem {
    id: applet
    preferredRepresentation: Plasmoid.formFactor === PlasmaCore.Types.Planar ? fullRepresentation : compactRepresentation
    toolTipMainText: Plasmoid.title
    toolTipSubText: {
        const r = monitor.readings
        const v = Pulse.priority(r.volumes)
        return "CPU " + Pulse.percent(r.cpu) + " · RAM " + Pulse.size(r.usedRam, true)
            + (v ? "\n" + v.name + " · " + Pulse.size(v.free, false) + " free" : "\nDisk data unavailable")
    }

    SensorSource { id: monitor }
    compactRepresentation: Compact {
        readings: monitor.readings
        activeFocusOnTab: true
        Accessible.role: Accessible.Button
        Accessible.name: applet.toolTipMainText + " " + applet.toolTipSubText
        Accessible.onPressAction: applet.expanded = !applet.expanded
        Keys.onSpacePressed: applet.expanded = !applet.expanded
        Keys.onReturnPressed: applet.expanded = !applet.expanded
        TapHandler { onTapped: applet.expanded = !applet.expanded }
    }
    fullRepresentation: Details { readings: monitor.readings }
}
