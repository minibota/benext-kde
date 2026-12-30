import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import "Pulse.js" as Pulse

Rectangle {
    id: root
    required property var readings
    property bool night: Kirigami.Theme.backgroundColor.hslLightness < .5
    readonly property color ink: night ? "#e7ecf2" : "#202630"
    readonly property color muted: night ? "#bdc9db" : "#4c5c6e"
    readonly property color line: night ? "#485563" : "#c5cfda"
    readonly property color accent: night ? "#81bdff" : "#115bbb"
    readonly property color warning: night ? "#ffcf57" : "#895100"
    color: night ? "#272c34" : "#eceef2"
    implicitWidth: 360
    implicitHeight: 464
    Layout.minimumWidth: 300
    Layout.minimumHeight: 428
    Layout.preferredWidth: implicitWidth
    Layout.preferredHeight: implicitHeight

    component Caption: Text {
        color: root.ink
        font.pixelSize: 14
        textFormat: Text.PlainText
        elide: Text.ElideRight
        maximumLineCount: 1
    }
    component Metric: RowLayout {
        property string title
        property string value
        Layout.fillWidth: true
        Layout.preferredHeight: 36
        Caption { text: parent.title; Layout.fillWidth: true }
        Caption { text: parent.value; font.bold: true }
    }
    component Rule: Rectangle {
        Layout.fillWidth: true
        implicitHeight: 1
        color: root.line
    }
    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 16
        anchors.rightMargin: 16
        spacing: 0

        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 49
            Caption { text: "CPU"; font.pixelSize: 23; font.bold: true }
            Caption {
                Layout.fillWidth: true
                color: root.muted
                font.pixelSize: 12
                text: root.readings.cores.length > 0 ? root.readings.cores.length + (root.readings.cores.length === 1 ? " logical CPU" : " logical CPUs") : ""
            }
            Caption { text: Pulse.percent(root.readings.cpu); font.pixelSize: 23; font.bold: true }
        }
        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumHeight: 64
            Layout.bottomMargin: 12
            Meters {
                id: loadBars
                anchors.fill: parent
                levels: Pulse.levels(root.readings, 24)
                ink: root.ink
            }
            Caption {
                anchors.centerIn: parent
                visible: loadBars.levels.length === 0
                text: "CPU data unavailable"
                color: root.muted
            }
        }
        Rule {}
        Metric {
            title: "Peak temperature"
            value: Pulse.valid(root.readings.temperature) ? Math.round(root.readings.temperature) + " °C" : "N/A"
        }
        Rule {}
        Metric {
            title: "Memory"
            value: Pulse.size(root.readings.usedRam,true) + " / " + Pulse.size(root.readings.totalRam,true)
        }
        Rule {}
        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 38
            Caption { text: "Disk space"; font.bold: true; Layout.fillWidth: true }
            Caption {
                color: root.muted; font.pixelSize: 12
                text: volumes.count > 2 ? volumes.count + " volumes  ↕" : ""
            }
        }
        ListView {
            id: volumes
            Layout.fillWidth: true
            Layout.preferredHeight: 143
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            model: root.readings.volumes.length
            QQC2.ScrollBar.vertical: QQC2.ScrollBar { policy: volumes.count > 2 ? QQC2.ScrollBar.AsNeeded : QQC2.ScrollBar.AlwaysOff }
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
                width: volumes.width - (volumes.count > 2 ? 14 : 0)
                height: 71
                spacing: 3
                RowLayout {
                    Layout.fillWidth: true
                    Caption { text: volume.entry.name; font.bold: true; Layout.fillWidth: true }
                    Caption {
                        text: (volume.low ? "⚠  " : "") + Pulse.size(volume.entry.free, false) + " free"
                        color: volume.low ? root.warning : root.ink
                        font.bold: true
                    }
                }
                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: 9
                    color: root.line
                    radius: 3
                    Rectangle {
                        width: parent.width * (1 - volume.entry.free / volume.entry.total)
                        height: parent.height
                        color: volume.low ? "#e8a221" : (root.night ? "#55a5fd" : "#257ad8")
                        radius: 3
                    }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Layout.bottomMargin: 9
                    Caption {
                        Layout.fillWidth: true
                        text: Pulse.size(volume.entry.total - volume.entry.free,false) + " used"
                        font.pixelSize: 12
                        color: root.muted
                    }
                    Caption { text: Pulse.size(volume.entry.total,false); font.pixelSize: 12; color: root.muted }
                }
            }
        }
        Rule {}
        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 61
            spacing: 16
            Repeater {
                model: 2
                delegate: ColumnLayout {
                    required property int index
                    Layout.fillWidth: true
                    Layout.preferredWidth: 145
                    spacing: 2
                    Caption { color: root.accent; text: parent.index ? "↑  Write" : "↓  Read"; font.pixelSize: 13 }
                    Caption { text: Pulse.rate(parent.index ? root.readings.write : root.readings.read); font.bold: true; font.pixelSize: 15 }
                }
            }
        }
    }
}
