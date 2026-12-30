import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import "Pulse.js" as Pulse

Rectangle {
    id: root
    required property var readings
    property var history: []
    property bool night: Kirigami.Theme.backgroundColor.hslLightness < .5
    property bool monitorError: false
    property bool showing: visible
    onShowingChanged: if (!showing) topCpu.checked = false
    signal openMonitor()
    readonly property color ink: night ? "#e7ecf2" : "#202630"
    readonly property color muted: night ? "#bdc9db" : "#4c5c6e"
    readonly property color line: night ? "#485563" : "#c5cfda"
    readonly property color accent: night ? "#81bdff" : "#115bbb"
    readonly property color warning: night ? "#ffcf57" : "#895100"
    color: night ? "#272c34" : "#eceef2"
    implicitWidth: 380
    implicitHeight: 520
    Layout.minimumWidth: 300
    Layout.minimumHeight: 425
    Layout.preferredWidth: implicitWidth
    Layout.preferredHeight: implicitHeight

    component Caption: Text {
        color: root.ink
        font.pixelSize: 14
        textFormat: Text.PlainText
        elide: Text.ElideRight
        maximumLineCount: 1
    }
    component Value: Caption {
        font.family: "monospace"
        font.weight: Font.DemiBold
    }
    component Rule: Rectangle {
        Layout.fillWidth: true
        implicitHeight: 1
        color: root.line
    }
    component Switch: QQC2.AbstractButton {
        id: control
        hoverEnabled: true
        focusPolicy: Qt.StrongFocus
        implicitWidth: label.implicitWidth + 18
        implicitHeight: 28
        Accessible.name: text
        contentItem: Caption {
            id: label
            text: control.text
            color: control.checked ? "#171b20" : root.ink
            font.pixelSize: 13
            font.weight: Font.DemiBold
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            transform: Translate { y: control.down ? 1 : 0 }
        }
        background: Rectangle {
            radius: 3
            color: control.checked ? (control.down ? "#e5aa13" : "#ffd447")
                : Qt.alpha(root.ink, control.down ? .2 : control.hovered ? .11 : .04)
            border.color: control.visualFocus ? root.accent : control.checked ? "#a77700" : Qt.alpha(root.ink, .38)
            border.width: control.visualFocus ? 2 : 1
        }
    }
    component Chart: History {
        Layout.fillWidth: true
        Layout.preferredHeight: 21
        samples: root.history
        ink: root.accent
    }
    component Transfer: ColumnLayout {
        required property string title
        required property string key
        Layout.fillWidth: true
        Layout.preferredWidth: 145
        spacing: 3
        RowLayout {
            Layout.fillWidth: true
            Caption { color: root.muted; text: parent.parent.title; font.pixelSize: 12 }
            Chart { metric: parent.parent.key }
        }
        Value { text: Pulse.rate(root.readings[parent.key]) }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 14
        anchors.rightMargin: 14
        anchors.topMargin: 4
        anchors.bottomMargin: 8
        spacing: 0

        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 42
            Caption { text: "Pulse"; font.pixelSize: 18; font.bold: true }
            Value {
                Layout.fillWidth: true
                color: root.muted
                font.pixelSize: 12
                text: "60 s"
            }
            Switch {
                id: topCpu
                objectName: "topCpu"
                text: "Top CPU"
                checkable: true
                QQC2.ToolTip.visible: hovered
                QQC2.ToolTip.text: "Top three processes by CPU usage (100% per core)"
            }
            Switch {
                objectName: "monitor"
                text: "Monitor ↗"
                onClicked: root.openMonitor()
                QQC2.ToolTip.visible: hovered || root.monitorError
                QQC2.ToolTip.text: root.monitorError ? "System Monitor is unavailable" : "Open Plasma System Monitor"
            }
        }
        Rule {}
        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 39
            Caption { text: "CPU"; font.bold: true }
            Value { text: Pulse.percent(root.readings.cpu); font.pixelSize: 16 }
            Chart { metric: "cpu"; maximum: 100 }
            Value {
                color: root.muted
                text: Pulse.valid(root.readings.temperature) ? Math.round(root.readings.temperature) + " °C" : "N/A"
            }
        }
        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumHeight: 62
            Layout.maximumHeight: 118
            Layout.bottomMargin: 10
            Meters {
                id: loadBars
                anchors.fill: parent
                visible: !topCpu.checked
                levels: Pulse.levels(root.readings, 24)
                ink: root.ink
            }
            Loader {
                id: processes
                objectName: "processes"
                anchors.fill: parent
                active: root.visible && root.showing && topCpu.checked
                source: "Processes.qml"
                Binding { target: processes.item; property: "ink"; value: root.ink; when: !!processes.item }
            }
            Caption {
                anchors.centerIn: parent
                visible: topCpu.checked ? processes.status === Loader.Error : loadBars.levels.length === 0
                text: topCpu.checked ? "Process data unavailable" : "CPU data unavailable"
                color: root.muted
            }
        }
        Rule {}
        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 38
            Caption { text: "RAM"; font.bold: true }
            Chart { metric: "ram"; maximum: 100 }
            Value { text: Pulse.size(root.readings.usedRam, true) + " / " + Pulse.size(root.readings.totalRam, true) }
        }
        Rule {}
        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 33
            Caption { text: "Disk space"; font.bold: true; Layout.fillWidth: true }
            Value {
                color: root.muted; font.pixelSize: 12
                text: volumes.count > 2 ? volumes.count + " volumes  ↕" : ""
            }
        }
        ListView {
            id: volumes
            Layout.fillWidth: true
            Layout.preferredHeight: 136
            Layout.minimumHeight: 112
            Layout.fillHeight: true
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            model: root.readings.volumes.length
            QQC2.ScrollBar.vertical: QQC2.ScrollBar { policy: volumes.contentHeight > volumes.height ? QQC2.ScrollBar.AsNeeded : QQC2.ScrollBar.AlwaysOff }
            Caption {
                anchors.centerIn: parent
                visible: volumes.count === 0
                text: "No disk data available"
                color: root.muted
            }
            delegate: ColumnLayout {
                id: volume
                required property int index
                readonly property var entry: root.readings.volumes[index]
                readonly property bool low: !!Pulse.critical(entry)
                width: volumes.width - (volumes.contentHeight > volumes.height ? 14 : 0)
                height: Math.max(56, Math.min(70, Math.floor(volumes.height / 2)))
                spacing: 2
                RowLayout {
                    Layout.fillWidth: true
                    Caption { text: volume.entry.name; font.bold: true; Layout.fillWidth: true }
                    Value {
                        text: (volume.low ? "! " : "") + Pulse.size(volume.entry.free, false) + " free"
                        color: volume.low ? root.warning : root.ink
                    }
                }
                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: 7
                    color: root.line
                    radius: 1
                    Rectangle {
                        width: parent.width * (1 - volume.entry.free / volume.entry.total)
                        height: parent.height
                        color: volume.low ? "#e8a221" : (root.night ? "#55a5fd" : "#257ad8")
                        radius: 1
                    }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Layout.bottomMargin: 6
                    Value {
                        Layout.fillWidth: true
                        text: Pulse.size(volume.entry.total - volume.entry.free, false) + " used"
                        font.pixelSize: 12
                        color: root.muted
                    }
                    Value { text: Pulse.size(volume.entry.total, false); font.pixelSize: 12; color: root.muted }
                }
            }
        }
        Rule {}
        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 57
            spacing: 20
            Transfer { title: "Disk read"; key: "read" }
            Transfer { title: "Disk write"; key: "write" }
        }
        Rule {}
        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 57
            spacing: 20
            Transfer { title: "Download"; key: "download" }
            Transfer { title: "Upload"; key: "upload" }
        }
    }
}
