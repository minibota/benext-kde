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
    height: 582
    readonly property bool night: PlasmaCore.Theme.themeName === "BerylliumDark"
    readonly property string variant: night ? "Dark" : "Light"
    readonly property color ink: night ? "#e7ecf2" : "#202630"
    readonly property color chrome: night ? "#272c34" : "#eceef2"
    readonly property color line: night ? "#627185" : "#99a7b7"
    readonly property var sample: ({
        cpu: 38, download:3.9e6, upload:450e3, cores: [33,46,65,41,18,27,24,50], temperature: 58,
        usedRam: 12*1073741824, totalRam: 32*1073741824, read: 24e6, write: 8e6,
        volumes: [{name:"System",free:184e9,total:512e9},{name:"Data",free:78e9,total:1000e9}]
    })
    Kirigami.Theme.inherit: false
    Kirigami.Theme.textColor: ink
    Kirigami.Theme.backgroundColor: chrome
    Kirigami.Theme.highlightColor: "#1463c5"
    Kirigami.Theme.highlightedTextColor: "white"
    Rectangle {
        id: bottomWidgets
        color: screen.chrome
        width: screen.width
        height: 54
        WS.WorkspaceStrip {
            x: 58
            anchors.verticalCenter: parent.verticalCenter
            height: 46
            desktopNames: ["Main", "Code", "Web", "Design"]
            activeIndex: 1
            alerts: [false, false, false, true]
        }
        Pulse.Compact {
            x: 978
            anchors.verticalCenter: parent.verticalCenter
            readings: screen.sample
            night: screen.night
        }
    }
    Rectangle {
        id: popover
        width: 382
        height: 522
        y: 58
        color: screen.chrome
        border.color: screen.line
        radius: 4
        Pulse.Details {
            x: 1; y: 1; width: 380; height: 520
            readings: screen.sample
            night: screen.night
            history: Array.from({length:60}, (_, i) => ({
                cpu: 35 + 20 * Math.sin(i / 4) + 10 * Math.cos(i * 3),
                ram: 36 + i / 32, read: 24e6 * (1 + Math.cos(i / 6)),
                write: 8e6 * (1 + Math.sin(i / 5)), download: 3.9e6 * (1 + Math.sin(i / 5)),
                upload: 450e3 * (1 + Math.cos(i / 5))}))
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
            capture(bottomWidgets, "workspaces")
            capture(popover, "pulse")
            tryVerify(() => saved === 2)
        }
    }
}
