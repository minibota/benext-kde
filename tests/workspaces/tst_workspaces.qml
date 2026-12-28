import QtQuick
import QtTest
import "../../plasma/plasmoids/org.minibota.beryllium.workspaces/contents/ui" as Controls

Item {
    width: 680
    height: 40
    Controls.WorkspaceStrip {
        id: strip
        width: parent.width
        height: parent.height
        desktopNames: ["Escritorio", "Web", "Mensajes", "Diseño"]
        activeIndex: 1
        alerts: [false, false, true, false]
        addEnabled: true
    }
    SignalSpy { id: activation; target: strip; signalName: "activate" }
    SignalSpy { id: addition; target: strip; signalName: "addDesktop" }
    TestCase {
        name: "Workspaces"
        when: windowShown
        function test_strip() {
            verify(!strip.numbersOnly)
            const second = findChild(strip, "desktop-1")
            const third = findChild(strip, "desktop-2")
            verify(second.current)
            verify(!second.attention)
            verify(third.attention)
            compare(third.contentItem.text, "3  Mensajes")
            mouseClick(third)
            compare(activation.count, 1)
            compare(activation.signalArguments[0][0], 2)
            compare(strip.activeIndex, 1)
            strip.activeIndex = 2
            verify(third.current)
            verify(!second.current)
            strip.compact = true
            verify(strip.numbersOnly)
            compare(third.contentItem.text, "3")
            const plus = findChild(strip, "addDesktop")
            compare(addition.count, 0)
            mouseClick(plus)
            compare(addition.count, 1)
            strip.compact = false
            strip.width = 110
            strip.activeIndex = 3
            verify(strip.numbersOnly)
            const fourth = findChild(strip, "desktop-3")
            tryVerify(() => fourth.mapToItem(strip, fourth.width, 0).x <= plus.x)
            strip.addEnabled = false
            verify(!plus.visible)
        }
    }
}
