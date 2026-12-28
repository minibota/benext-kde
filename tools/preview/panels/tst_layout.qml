pragma ComponentBehavior: Bound
import QtQuick
import QtTest
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import "share/plasma/plasmoids/org.minibota.beryllium.workspaces/contents/ui" as WS
import "share/plasma/plasmoids/org.minibota.beryllium.pulse/contents/ui" as Pulse

// The two visual components use fixtures instead of real window titles or sensors.
Item {
    id: screen
    width: 1536
    height: 552
    readonly property bool night: PlasmaCore.Theme.themeName === "BerylliumDark"
    readonly property string variant: night ? "Dark" : "Light"
    readonly property color ink: night ? "#e7ecf2" : "#202630"
    readonly property color chrome: night ? "#272c34" : "#eceef2"
    readonly property color line: night ? "#627185" : "#99a7b7"
    readonly property var sample: ({
        cpu: 38, cores: [33,46,65,41,18,27,24,50], temperature: 58,
        usedRam: 12*1073741824, totalRam: 32*1073741824, read: 24e6, write: 8e6,
        volumes: [{name:"Sistema",free:184e9,total:512e9},{name:"Datos",free:78e9,total:1000e9}]
    })
    Kirigami.Theme.inherit: false
    Kirigami.Theme.textColor: ink
    Kirigami.Theme.backgroundColor: chrome
    Kirigami.Theme.highlightColor: "#1463c5"
    Kirigami.Theme.highlightedTextColor: "white"
    Rectangle {
        id: topPanel
        width: screen.width
        height: 40
        color: screen.chrome
        WS.WorkspaceStrip {
            x: 10
            y: 2
            width: 640
            height: 36
            desktopNames: ["Principal", "Código", "Web", "Diseño", "Chat"]
            activeIndex: 1
            alerts: [false, false, false, false, true]
            compact: false
            addEnabled: true
        }
        Pulse.Compact {
            anchors.right: parent.right
            anchors.rightMargin: 12
            anchors.verticalCenter: parent.verticalCenter
            width: 320
            height: 34
            readings: screen.sample
            night: screen.night
        }
        Rectangle { width: parent.width; height: 1; y: 39; color: screen.line }
    }
    Rectangle {
        id: popover
        width: 400
        height: 512
        y: 40
        color: screen.chrome
        border.color: screen.line
        radius: 3
        Rectangle { x: 2; width: parent.width - 4; height: 3; color: "#ffcf39" }
        Text {
            x: 20; y: 3; height: 41; font.family: "Noto Sans"; font.pixelSize: 16
            verticalAlignment: Text.AlignVCenter
            font.bold: true; text: "Pulse"; color: screen.ink
        }
        Rectangle { x: 1; y: 44; width: parent.width - 2; height: 1; color: screen.line }
        Pulse.Details {
            x: 20; y: 46; width: 360; height: 464
            readings: screen.sample
            night: screen.night
        }
    }
    TestCase {
        name: "BerylliumLayout"
        when: windowShown
        function test_render() {
            wait(200)
            let saved = 0
            function capture(item, stem) {
                verify(item.grabToImage(result => {
                    if (result.saveToFile(stem + "-" + screen.variant + ".png")) ++saved
                }))
            }
            capture(topPanel, "workspaces")
            capture(popover, "pulse")
            tryVerify(() => saved === 2)
        }
    }
}
