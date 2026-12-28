import QtQuick
import QtTest
import "../../plasma/plasmoids/org.minibota.beryllium.workspaces/contents/ui" as Controls

Item {
    ListModel { id: tasks; dynamicRoles: true }
    Controls.AttentionModel {
        id: indicator
        modelSource: tasks
        ids: ["a", "b", "c"]
    }
    TestCase {
        name: "DesktopAttention"
        when: windowShown
        function test_alerts() {
            compare(indicator.flagsByDesktop, [false, false, false])
            // QML ListModel converts nested arrays to ListModel. Supply
            // indexed objects to mimic the QVariantList exposed by Plasma.
            tasks.append({IsDemandingAttention: true, IsOnAllVirtualDesktops: false,
                          VirtualDesktops: {0: "b", 1: "c", length: 2}})
            compare(indicator.flagsByDesktop, [false, true, true])
            tasks.setProperty(0, "IsOnAllVirtualDesktops", true)
            compare(indicator.flagsByDesktop, [false, false, false])
            tasks.setProperty(0, "IsOnAllVirtualDesktops", false)
            indicator.ids = ["c", "a"]
            compare(indicator.flagsByDesktop, [true, false])
            tasks.setProperty(0, "IsDemandingAttention", false)
            compare(indicator.flagsByDesktop, [false, false])
            tasks.remove(0)
            indicator.ids = [1, 2]
            tasks.append({IsDemandingAttention: true, IsOnAllVirtualDesktops: false,
                          VirtualDesktops: {0: 2, length: 1}})
            compare(indicator.flagsByDesktop, [false, true])
            tasks.clear()
            compare(indicator.flagsByDesktop, [false, false])
        }
    }
}
