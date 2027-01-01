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
        desktopNames: ["Desktop", "Web", "Messages", "Design"]
        activeIndex: 1
        alerts: [false, false, true, false]
    }
    SignalSpy { id: activation; target: strip; signalName: "activate" }
    TestCase {
        name: "Workspaces"
        when: windowShown
        function test_height() {
            const initialHeight = strip.height
            strip.height = 46
            compare(strip.buttonHeight, 38)
            strip.height = 30
            compare(strip.buttonHeight, 28)
            strip.height = initialHeight
        }
        function test_strip() {
            verify(strip.numbersOnly)
            const second = findChild(strip, "desktop-1")
            const third = findChild(strip, "desktop-2")
            verify(second.current)
            verify(!second.attention)
            verify(third.attention)
            compare(third.contentItem.text, "3")
            verify(third.Accessible.name.indexOf("Messages") >= 0)
            const led = findChild(strip, "attention-2")
            verify(led.visible && led.width > led.height)
            const alerts = strip.alerts
            strip.alerts = []
            verify(!led.visible)
            strip.alerts = alerts
            verify(led.visible)
            compare(findChild(strip, "attention-1").visible, false)
            const y = third.contentItem.mapToItem(strip, 0, 0).y
            mousePress(third)
            verify(third.down)
            compare(third.contentItem.mapToItem(strip, 0, 0).y, y + 1)
            mouseRelease(third)
            compare(third.contentItem.mapToItem(strip, 0, 0).y, y)
            compare(activation.count, 1)
            compare(activation.signalArguments[0][0], 2)
            compare(strip.activeIndex, 1)
            strip.activeIndex = 2
            verify(third.current)
            verify(!second.current)
            strip.compact = false
            verify(!strip.numbersOnly)
            compare(third.contentItem.text, "3  Messages")
            strip.width = 90
            strip.activeIndex = 3
            verify(strip.numbersOnly)
            const fourth = findChild(strip, "desktop-3")
            tryVerify(() => fourth.mapToItem(strip, fourth.width, 0).x <= strip.width)
        }
    }
}
