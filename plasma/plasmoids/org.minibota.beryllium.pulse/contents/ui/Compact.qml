import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import "Pulse.js" as Pulse

Item {
    id: root
    required property var readings
    property bool night: Kirigami.Theme.backgroundColor.hslLightness < .5
    property bool pressed: false
    property bool quiet: false
    readonly property color ink: night ? "#e7ecf2" : "#202630"
    readonly property var volume: Pulse.priority(readings.volumes)
    readonly property bool low: !!Pulse.critical(volume)
    implicitWidth: 106
    implicitHeight: 38
    Layout.minimumWidth: 80
    Layout.preferredWidth: implicitWidth
    Layout.maximumWidth: implicitWidth

    Text {
        objectName: "focusLabel"
        visible: root.quiet
        anchors.centerIn: parent
        anchors.verticalCenterOffset: root.pressed ? 1 : 0
        text: "Focus"
        color: root.ink
        font.pixelSize: 13
        font.weight: Font.DemiBold
    }
    Column {
        visible: !root.quiet
        width: parent.width
        height: Math.min(38, parent.height)
        anchors.verticalCenter: parent.verticalCenter
        anchors.verticalCenterOffset: root.pressed ? 1 : 0
        Repeater {
            model: 2
            delegate: RowLayout {
                id: row
                required property int index
                readonly property real reading: index ? Pulse.ramPercent(root.readings)
                                                      : (Pulse.valid(root.readings.cpu) ? root.readings.cpu : -1)
                readonly property int size: Math.max(9, Math.min(13, height - 3, Math.floor(width / 7.5)))
                width: parent.width
                height: parent.height / 2
                spacing: 3
                Text {
                    color: root.ink
                    text: row.index ? "RAM" : "CPU"
                    font.pixelSize: row.size
                    font.weight: Font.DemiBold
                }
                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: 5
                    color: Qt.alpha(root.ink, .16)
                    Rectangle {
                        width: parent.width * Math.max(0, Math.min(100, row.reading)) / 100
                        height: parent.height
                        color: root.night ? "#81bdff" : "#1463c5"
                    }
                }
                Text {
                    objectName: row.index ? "ram" : "cpu"
                    color: root.ink
                    text: Pulse.percent(row.reading).replace(" ", "")
                    horizontalAlignment: Text.AlignRight
                    font.family: "monospace"
                    font.pixelSize: row.size
                    font.weight: Font.DemiBold
                    Layout.preferredWidth: Math.ceil(row.size * 2.6)
                }
                Item { implicitWidth: 12 }
            }
        }
    }

    Rectangle {
        objectName: "diskAlarm"
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        width: 12
        height: 18
        radius: 2
        visible: root.low
        color: "#ffc733"
        border.color: "#81510a"
        Text {
            anchors.centerIn: parent
            text: "!"
            color: "#291d04"
            font.bold: true
            font.pixelSize: 13
        }
    }
}
