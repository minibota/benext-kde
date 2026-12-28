import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    id: root

    Layout.fillHeight: true
    Layout.minimumWidth: Math.min(strip.implicitWidth, 84)
    Layout.preferredWidth: strip.implicitWidth
    Layout.maximumWidth: strip.implicitWidth
    toolTipMainText: Plasmoid.title
    toolTipSubText: failure.running ? "KWin no pudo completar la petición." : ""

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: Plasmoid.configuration.compact ? "Mostrar números y nombres" : "Mostrar solo números"
            icon.name: "view-list-icons"
            onTriggered: Plasmoid.configuration.compact = !Plasmoid.configuration.compact
        }
    ]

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
        alerts: backend.alerts
        compact: Plasmoid.configuration.compact
        addEnabled: backend.canAdd
        onActivate: position => backend.activate(position)
        onAddDesktop: backend.append()
    }
}
