import QtQuick
import org.kde.plasma.plasmoid 2.0
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.workspace.dbus as DBus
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

    // Use the same registered desktop action as Plasma's Meta+Esc shortcut.
    property DBus.DBusPendingReply launch
    Timer { id: failed; interval: 3500 }
    Timer {
        interval: 4500
        running: !!applet.launch
        onTriggered: {
            applet.launch = null
            failed.restart()
        }
    }
    Connections {
        target: applet.launch
        function onFinished() {
            if (applet.launch.isError) failed.restart()
            applet.launch = null
        }
    }

    DBus.DBusServiceWatcher {
        id: focusMode
        watchedService: "org.minibota.BeNext.Focus"
        busType: DBus.BusType.Session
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
        quiet: focusMode.registered
        pressed: tap.pressed
        TapHandler { id: tap; onTapped: applet.expanded = !applet.expanded }
    }
    fullRepresentation: Details {
        readings: monitor.readings
        history: monitor.history
        showing: applet.expanded || Plasmoid.formFactor === PlasmaCore.Types.Planar
        monitorError: failed.running
        onOpenMonitor: {
            if (applet.launch) return
            applet.launch = DBus.SessionBus.asyncCall({
                service: "org.kde.kglobalaccel",
                path: "/component/org_kde_plasma_systemmonitor_desktop",
                iface: "org.kde.kglobalaccel.Component",
                member: "invokeShortcut", signature: "(s)", arguments: ["_launch"]
            })
        }
    }
}
