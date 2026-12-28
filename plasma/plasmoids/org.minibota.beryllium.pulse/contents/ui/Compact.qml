import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "Pulse.js" as Pulse

Item {
    id: root
    required property var readings
    property bool night: Kirigami.Theme.backgroundColor.hslLightness < .5
    readonly property color ink: night ? "#e7ecf2" : "#202630"
    readonly property var volume: Pulse.priority(readings.volumes)
    readonly property bool low: !!Pulse.critical(volume)
    implicitWidth: 320
    implicitHeight: 34
    Layout.minimumWidth: 110
    Layout.preferredWidth: implicitWidth
    Layout.maximumWidth: implicitWidth

    component Caption: Text {
        color: root.ink
        font.pixelSize: 13
        font.weight: Font.DemiBold
        textFormat: Text.PlainText
        maximumLineCount: 1
        elide: Text.ElideRight
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 3
        anchors.rightMargin: 3
        spacing: 7

        Meters {
            visible: root.width >= 170 && levels.length > 0
            Layout.preferredWidth: 40
            Layout.preferredHeight: Math.min(24, root.height - 2)
            segments: 6
            levels: Pulse.levels(root.readings, 8)
            ink: root.ink
        }
        Caption {
            text: Pulse.percent(root.readings.cpu)
            Layout.minimumWidth: implicitWidth
        }
        Rectangle { width: 1; height: 18; opacity: .35; color: root.ink }
        Caption {
            visible: root.width >= 275
            text: "RAM " + Pulse.size(root.readings.usedRam, true)
            Layout.minimumWidth: implicitWidth
        }
        Rectangle { visible: root.width >= 275; width: 1; height: 18; opacity: .35; color: root.ink }
        Caption {
            visible: root.width >= 215 && root.volume !== null
            text: root.volume ? root.volume.name : ""
            Layout.fillWidth: true
            font.weight: Font.Normal
        }
        Rectangle {
            visible: root.low
            width: 17; height: 17; radius: 8.5
            color: "#ffc733"
            Caption { anchors.centerIn: parent; text: "!"; color: "#291d04"; font.bold: true }
        }
        Caption {
            text: root.volume ? Pulse.size(root.volume.free, false) : "s/d"
            color: root.low ? (root.night ? "#ffcf57" : "#895100") : root.ink
            Layout.minimumWidth: implicitWidth
        }
    }
}
