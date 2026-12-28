import QtQuick
import org.kde.taskmanager 0.1 as TaskManager
import org.kde.config as KConfig
import org.kde.plasma.workspace.dbus as DBus

Item {
    id: backend
    visible: false

    // KWin numbers its desktops from 1. TaskManager identifies them by UUID
    // on Wayland, but by a positive integer on X11.
    readonly property var ids: desktops.desktopIds
    readonly property var names: {
        if (!ids.length) return []
        const supplied = desktops.desktopNames
        return ids.map((_, i) => supplied[i] || "")
    }
    readonly property int current: ids.indexOf(desktops.currentDesktop)
    readonly property bool canAdd: ids.length > 0 && ids.length < 20
        && KConfig.KAuthorized.authorize("kcm_kwin_virtualdesktops")
    property DBus.DBusPendingReply pending
    signal failed()

    TaskManager.VirtualDesktopInfo { id: desktops }
    TaskManager.ActivityInfo { id: activities }
    TaskManager.TasksModel {
        id: tasks
        groupMode: TaskManager.TasksModel.GroupDisabled
        activity: activities.currentActivity
        filterByActivity: true
        filterByVirtualDesktop: false
    }

    AttentionModel {
        id: attention
        ids: backend.ids
        modelSource: tasks
    }
    readonly property alias alerts: attention.flagsByDesktop

    // A disconnected session bus can leave a call without a finished signal.
    Timer {
        interval: 4500
        running: Boolean(backend.pending)
        onTriggered: {
            backend.pending = null
            backend.failed()
        }
    }
    Connections {
        target: backend.pending
        function onFinished() {
            if (backend.pending.isError) backend.failed()
            backend.pending = null
        }
    }
    function activate(position) {
        if (position === current || position < 0 || position >= ids.length) return
        pending = DBus.SessionBus.asyncCall({
            service: "org.kde.KWin", path: "/KWin", iface: "org.kde.KWin",
            member: "setCurrentDesktop", signature: "(i)", arguments: [position + 1]
        })
    }
    function append() {
        if (!canAdd || pending) return
        pending = DBus.SessionBus.asyncCall({
            service: "org.kde.KWin", path: "/VirtualDesktopManager",
            iface: "org.kde.KWin.VirtualDesktopManager",
            member: "createDesktop", signature: "(us)", arguments: [ids.length, ""]
        })
    }
}
