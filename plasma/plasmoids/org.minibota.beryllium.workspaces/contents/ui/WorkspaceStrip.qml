import QtQuick
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

Item {
    id: strip

    property var desktopNames: []
    property int activeIndex: -1
    property var alerts: []
    property bool compact: true
    signal activate(int position)

    readonly property color ink: Kirigami.Theme.textColor
    readonly property color paper: Kirigami.Theme.backgroundColor
    readonly property int gap: 3
    readonly property int unit: Math.max(32, Math.ceil(metrics.height) + 13)
    // Align with task frames at the standard height. Preserve compact panels.
    readonly property int buttonHeight: Math.min(Math.max(1, height - 2), Math.max(unit, Math.min(38, height - 8)))
    readonly property int compactWidth: desktopNames.length * (unit + gap) - gap
    readonly property bool numbersOnly: compact || width < compactWidth + desktopNames.length * 38
    readonly property int limit: Math.max(unit, Math.floor((viewport.width + gap)
        / Math.max(1, desktopNames.length)) - gap)
    readonly property var labelWidths: desktopNames.map((name, i) => {
        if (!name || name === String(i + 1)) return unit
        return Math.max(unit, Math.min(179, Math.ceil(metrics.advanceWidth((i + 1) + "  " + name)) + 30))
    })
    implicitWidth: Math.max(unit, (compact ? compactWidth :
        labelWidths.reduce((n, w) => n + w + gap, -gap)))
    implicitHeight: unit + 2
    FontMetrics { id: metrics; font: Kirigami.Theme.defaultFont }

    function reveal(index) {
        const tab = tabs.itemAt(index)
        if (!tab || !viewport.visible || viewport.width <= 0) return
        const start = tab.x
        const end = tab.x + tab.width - viewport.width
        viewport.contentX = Math.max(0, Math.min(viewport.contentWidth - viewport.width,
            Math.max(end, Math.min(start, viewport.contentX))))
    }
    function revealSelected() { reveal(activeIndex) }

    onActiveIndexChanged: Qt.callLater(revealSelected)
    onWidthChanged: Qt.callLater(revealSelected)
    onDesktopNamesChanged: Qt.callLater(revealSelected)

    Flickable {
        id: viewport
        width: parent.width
        height: parent.height
        clip: true
        contentWidth: row.width
        contentHeight: height
        boundsBehavior: Flickable.StopAtBounds
        flickableDirection: Flickable.HorizontalFlick
        interactive: contentWidth > width
        onContentWidthChanged: Qt.callLater(strip.revealSelected)
        Row {
            id: row
            anchors.verticalCenter: parent.verticalCenter
            spacing: strip.gap
            Repeater {
                id: tabs
                model: strip.desktopNames
                delegate: QQC.AbstractButton {
                    id: tab
                    required property int index
                    required property var modelData
                    readonly property bool current: strip.activeIndex === index
                    readonly property bool attention: Boolean(strip.alerts[index])
                    readonly property string name: String(modelData || "")
                    readonly property string number: String(index + 1)
                    readonly property string caption: !name || number === name ? number : number + "  " + name

                    objectName: "desktop-" + index
                    width: strip.numbersOnly ? strip.unit : Math.min(strip.labelWidths[index] || strip.unit, strip.limit)
                    height: strip.buttonHeight
                    hoverEnabled: true
                    focusPolicy: Qt.StrongFocus
                    leftPadding: 5
                    rightPadding: 5
                    topPadding: 0
                    bottomPadding: 0
                    Accessible.name: caption + (attention ? " · Needs attention" : "")
                    Accessible.checkable: true
                    Accessible.checked: current
                    QQC.ToolTip.visible: hovered && (label.truncated || strip.numbersOnly || attention)
                    QQC.ToolTip.delay: 450
                    QQC.ToolTip.text: Accessible.name.replace(/&/g, "&amp;").replace(/</g, "&lt;")
                    onClicked: strip.activate(index)
                    onActiveFocusChanged: if (activeFocus) strip.reveal(index)
                    Keys.onReturnPressed: strip.activate(index)
                    Keys.onEnterPressed: strip.activate(index)

                    contentItem: Text {
                        id: label
                        transform: Translate { y: tab.down ? 1 : 0 }
                        font.family: metrics.font.family
                        font.pixelSize: metrics.font.pixelSize
                        font.weight: tab.current ? Font.Bold : Font.Medium
                        text: strip.numbersOnly ? tab.number : tab.caption
                        textFormat: Text.PlainText
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                        elide: Text.ElideRight
                        color: tab.current ? "#171b20" : strip.ink
                    }
                    background: Rectangle {
                        radius: 5
                        border.width: tab.visualFocus ? 2 : 1
                        border.color: tab.visualFocus ? Kirigami.Theme.highlightColor
                            : tab.current ? "#be8b11" : Qt.alpha(strip.ink, tab.hovered ? 0.42 : 0.22)
                        color: tab.current ? (tab.down ? "#e5aa13" : "#ffd447")
                            : tab.down ? Qt.alpha(strip.ink, 0.2) : tab.hovered ? Qt.alpha(strip.ink, 0.11) : strip.paper
                        Behavior on color {
                            enabled: !tab.down && Kirigami.Units.shortDuration > 0
                            ColorAnimation { duration: 95 }
                        }
                        Rectangle {
                            visible: tab.current
                            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 2 }
                            height: 2
                            color: "#e5aa13"
                        }
                    }
                    Rectangle {
                        objectName: "attention-" + tab.index
                        visible: tab.attention
                        width: 14
                        height: 5
                        radius: 1
                        color: "#ff9b19"
                        border.color: "#704306"
                        anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 1 }
                    }
                }
            }
        }
        WheelHandler {
            acceptedDevices: PointerDevice.Mouse
            enabled: viewport.interactive
            onWheel: event => {
                const delta = event.angleDelta.y || event.angleDelta.x
                if (delta) viewport.contentX = Math.max(0, Math.min(viewport.contentWidth - viewport.width,
                    viewport.contentX - Math.sign(delta) * (strip.unit + strip.gap)))
            }
        }
    }
}
