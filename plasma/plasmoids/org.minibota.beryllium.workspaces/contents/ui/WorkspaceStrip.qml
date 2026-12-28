import QtQuick
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami

Item {
    id: strip

    property var desktopNames: []
    property int activeIndex: -1
    property var alerts: []
    property bool compact: false
    property bool addEnabled: false
    signal activate(int position)
    signal addDesktop()

    readonly property color ink: Kirigami.Theme.textColor
    readonly property color paper: Kirigami.Theme.backgroundColor
    readonly property int gap: 5
    readonly property int unit: Math.max(34, Math.ceil(metrics.height) + 13)
    readonly property int buttonHeight: Math.min(unit, Math.max(1, height - 2))
    readonly property int compactWidth: desktopNames.length * (unit + gap)
        + (addEnabled ? unit : 0)
    readonly property bool numbersOnly: compact || width < compactWidth + desktopNames.length * 38
    readonly property int limit: Math.max(unit, Math.floor((viewport.width + gap)
        / Math.max(1, desktopNames.length)) - gap)
    readonly property var labelWidths: desktopNames.map((name, i) => {
        if (!name || name === String(i + 1)) return unit
        return Math.max(unit, Math.min(179, Math.ceil(metrics.advanceWidth((i + 1) + "  " + name)) + 30))
    })
    implicitWidth: Math.max(unit, (compact ? compactWidth :
        labelWidths.reduce((n, w) => n + w + gap, addEnabled ? unit : 0)))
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
        width: Math.max(1, parent.width - (plus.visible ? plus.width + strip.gap : 0))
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
                    Accessible.name: caption + (attention ? " · Atención pendiente" : "")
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
                        radius: 4
                        border.width: tab.visualFocus ? 2 : 1
                        border.color: tab.visualFocus ? Kirigami.Theme.highlightColor
                            : tab.current ? "#a77700" : Qt.alpha(strip.ink, tab.hovered ? 0.75 : 0.39)
                        color: tab.current ? "#ffd447"
                            : tab.down ? Qt.alpha(strip.ink, 0.2) : tab.hovered ? Qt.alpha(strip.ink, 0.11) : strip.paper
                        Rectangle {
                            visible: tab.current
                            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 2 }
                            height: 2
                            color: "#e5aa13"
                        }
                    }
                    Rectangle {
                        visible: tab.attention
                        width: 10
                        height: width
                        radius: width / 2
                        color: "#d43238"
                        border.color: strip.paper
                        anchors { right: parent.right; top: parent.top; margins: 1 }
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

    QQC.AbstractButton {
        id: plus
        objectName: "addDesktop"
        width: strip.unit
        height: strip.buttonHeight
        anchors.verticalCenter: parent.verticalCenter
        x: Math.min(viewport.width, row.width) + strip.gap
        visible: strip.addEnabled && strip.width >= 2 * width + strip.gap
        hoverEnabled: true
        focusPolicy: Qt.StrongFocus
        Accessible.name: "Añadir escritorio virtual"
        QQC.ToolTip.visible: hovered
        QQC.ToolTip.delay: 450
        QQC.ToolTip.text: Accessible.name
        onClicked: strip.addDesktop()
        Keys.onReturnPressed: strip.addDesktop()
        Keys.onEnterPressed: strip.addDesktop()
        background: Rectangle {
            radius: 4
            border.width: plus.visualFocus ? 2 : 1
            border.color: plus.visualFocus ? Kirigami.Theme.highlightColor : Qt.alpha(strip.ink, 0.39)
            color: plus.down ? "#ffd447" : plus.hovered ? Qt.alpha(strip.ink, 0.11) : strip.paper
            Repeater {
                model: 2
                Rectangle {
                    required property int index
                    width: Math.round(strip.buttonHeight * 0.43)
                    height: 2
                    radius: 1
                    color: plus.down ? "#171b20" : strip.ink
                    anchors.centerIn: parent
                    rotation: index * 90
                }
            }
        }
    }
}
