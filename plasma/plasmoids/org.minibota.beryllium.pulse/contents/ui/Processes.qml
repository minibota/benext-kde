import QtQuick
import QtQuick.Layouts
import org.kde.ksysguard.process as Process
import "Pulse.js" as Pulse

// Created only on request. Only collect the two fields needed here.
// Process CPU is a percentage of one logical CPU and can exceed 100%.
ColumnLayout {
    id: root
    property color ink: "black"
    property var leaders: []
    spacing: 1

    Process.ProcessDataModel {
        id: processes
        enabledAttributes: ["name", "usage"]
        flatList: true
        enabled: root.visible
    }
    Timer {
        interval: 2000
        running: root.visible
        triggeredOnStart: true
        repeat: true
        onTriggered: {
            const leaders = []
            if (processes.columnCount() !== 2) return
            for (let i = 0; i < processes.rowCount(); ++i) {
                const cpu = processes.data(processes.index(i, 1), Process.ProcessDataModel.ValueRole)
                if (!Pulse.valid(cpu) || cpu <= 0 || (leaders.length === 3 && cpu <= leaders[2].cpu)) continue
                const name = processes.data(processes.index(i, 0), Process.ProcessDataModel.ValueRole)
                leaders.push({name, cpu})
                leaders.sort((a, b) => b.cpu - a.cpu)
                if (leaders.length > 3) leaders.pop()
            }
            root.leaders = leaders
        }
    }
    Text {
        visible: !root.leaders.length
        text: "Waiting for process activity…"
        color: root.ink
    }
    Repeater {
        model: root.leaders
        delegate: RowLayout {
            required property var modelData
            Layout.fillWidth: true
            Text {
                Layout.fillWidth: true
                elide: Text.ElideRight
                textFormat: Text.PlainText
                text: parent.modelData.name
                color: root.ink
                font.pixelSize: 13
            }
            Text {
                text: Math.round(parent.modelData.cpu) + " %"
                color: root.ink
                font.family: "monospace"
                font.pixelSize: 13
            }
        }
    }
}
