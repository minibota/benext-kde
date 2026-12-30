import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.workspace.dbus as DBus

PlasmoidItem {
    id: root

    Layout.fillHeight: true
    Layout.minimumWidth: Math.min(strip.implicitWidth, 84)
    Layout.preferredWidth: strip.implicitWidth
    Layout.maximumWidth: strip.implicitWidth
    toolTipMainText: Plasmoid.title
    toolTipSubText: failure.running ? "KWin could not complete the request." : ""

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: "Add virtual desktop"
            icon.name: "list-add"
            enabled: backend.canAdd && !backend.pending
            onTriggered: backend.append()
        },
        PlasmaCore.Action {
            text: Plasmoid.configuration.compact ? "Show numbers and names" : "Show numbers only"
            icon.name: "view-list-icons"
            onTriggered: Plasmoid.configuration.compact = !Plasmoid.configuration.compact
        }
    ]

    DBus.DBusServiceWatcher {
        id: focusMode
        watchedService: "org.minibota.BeNext.Focus"
        busType: DBus.BusType.Session
    }
    Timer { id: failure; interval: 4500 }
    DesktopBackend {
        id: backend
        onFailed: failure.restart()
    }
    WorkspaceStrip {
        id: strip
        anchors.fill: parent
        desktopNames: backend.names
        activeIndex: backend.current
        alerts: focusMode.registered ? [] : backend.alerts
        compact: Plasmoid.configuration.compact
        onActivate: position => backend.activate(position)
    }
}
