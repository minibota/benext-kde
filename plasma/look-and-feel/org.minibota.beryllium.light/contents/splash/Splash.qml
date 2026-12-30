import QtQuick

Rectangle {
    id: screen
    property int stage: 0
    readonly property bool night: false
    color: night ? "#081834" : "#2869aa"
    Image {
        anchors.fill: parent
        source: "folds.jpg"
        fillMode: Image.PreserveAspectCrop
    }

    Item {
        anchors.centerIn: parent
        width: Math.min(290, screen.width * 0.8)
        height: 93
        opacity: screen.stage >= 6 ? 0 : 1
        Behavior on opacity { NumberAnimation { duration: 165 } }

        Rectangle {
            width: title.implicitWidth + 32
            height: 35
            radius: 5
            color: "#ffcd36"
            border.color: "#1d2732"
            Text {
                id: title
                anchors.centerIn: parent
                objectName: "brandLabel"
                text: "BeNext"
                color: "#171d25"
                font.weight: Font.DemiBold
                font.pixelSize: 17
            }
        }
        Rectangle {
            y: 31
            width: parent.width
            height: 58
            radius: 4
            border.color: screen.night ? "#687a90" : "#233344"
            color: screen.night ? "#252c38" : "#edf1f6"
            Row {
                anchors.centerIn: parent
                spacing: 5
                Repeater {
                    model: 6
                    Rectangle {
                        required property int index
                        width: (screen.width < 380 ? screen.width * 0.8 - 65 : 225) / 6
                        height: 8
                        radius: 1
                        color: index <= screen.stage ? (screen.night ? "#62aeff" : "#1869c9")
                                                     : (screen.night ? "#444e60" : "#c3ceda")
                        Behavior on color { ColorAnimation { duration: 100 } }
                    }
                }
            }
        }
    }
}
