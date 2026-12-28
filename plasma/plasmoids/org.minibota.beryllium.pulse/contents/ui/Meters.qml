import QtQuick

Row {
    id: root
    required property var levels
    required property color ink
    property int segments: 14
    spacing: segments > 8 ? 4 : 2
    Repeater {
        model: root.levels.length
        delegate: Column {
            id: meter
            required property int index
            readonly property int count: Math.round(root.levels[index] * root.segments / 100)
            width: Math.max(1, (root.width + root.spacing) / root.levels.length - root.spacing)
            height: root.height
            spacing: root.segments > 8 ? 2 : 1
            Repeater {
                model: root.segments
                delegate: Rectangle {
                    required property int index
                    readonly property real ratio: (root.segments - index) / root.segments
                    readonly property bool on: root.segments - index <= meter.count
                    width: meter.width
                    height: Math.max(1, (meter.height + meter.spacing) / root.segments - meter.spacing)
                    radius: Math.min(1.5, width/3)
                    opacity: on ? 1 : .10
                    color: !on ? root.ink : ratio > .78 ? "#ffbd19" : ratio > .50 ? "#04c5b8" :
                        ratio > .28 ? "#00ade9" : "#1286ea"
                }
            }
        }
    }
}
