import QtQuick
import QtQml.Models

Item {
    required property var modelSource
    required property var ids
    visible: false

    // Only keep the desktop assignments needed to draw the attention indicators.
    // Never collect titles, application names or window contents.
    Instantiator {
        id: windows
        model: modelSource
        delegate: QtObject {
            required property var model
            readonly property bool urgent: Boolean(model.IsDemandingAttention)
                && !model.IsOnAllVirtualDesktops
            readonly property var assignments: urgent ? (model.VirtualDesktops || []) : []
        }
    }

    readonly property var flagsByDesktop: {
        const flags = ids.map(() => false)
        for (let i = 0; i < windows.count; ++i) {
            const task = windows.objectAt(i)
            if (!task || !task.urgent) continue
            for (let d = 0; d < task.assignments.length; ++d) {
                const id = task.assignments[d]
                const index = ids.indexOf(id)
                if (index >= 0) flags[index] = true
            }
        }
        return flags
    }
}
