# BeNext Workspaces

Workspaces shows your KWin virtual desktops in order at the left of the [top panel](PANELS.md). A yellow tab marks the current desktop. Click a tab, focus it and press Enter, or use your regular KWin shortcuts. KWin continues to manage window placement.

## Desktop names and navigation

- Open **System Settings → Window Management → Virtual Desktops** to rename and reorder desktops. The widget follows KWin's list. Installation leaves it unchanged.
- Right-click the widget to choose **Show numbers only** or **Show numbers and names**. This is the only preference the widget saves in Plasma.
- When space runs low, labels shorten and then switch to numbers. Hover over a shortened tab to see its full name. If the numbers no longer fit, scroll or drag the row. The current tab scrolls into view when you change desktops.
- Select **+** to ask KWin to append a desktop with the default system name. This control appears when there is room, the session permits desktop management and there are fewer than 20 desktops.

## Attention indicators

A red dot marks a desktop containing a window that requests attention in the current activity. A window on multiple desktops can mark several tabs. Workspaces skips windows visible on all desktops. An unread message triggers a dot only if the application requests attention.

Desktop names stay local but can appear in the panel and tooltips. Before sharing a screenshot, switch to numbers only and move the pointer off the tabs. The widget does not log window titles or export names.

## How it works

The widget uses Qt Quick, Qt Quick Controls, Kirigami and Plasma 6's `org.kde.taskmanager`, `org.kde.config` and `org.kde.plasma.workspace.dbus` QML modules. It follows the system palette and needs no external service.

[VirtualDesktopInfo](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/libtaskmanager/virtualdesktopinfo.h) and Plasma's task model supply the displayed state. KWin's [setCurrentDesktop](https://invent.kde.org/plasma/kwin/-/blob/Plasma/6.3/src/org.kde.KWin.xml) accepts a one-based desktop number. Its [createDesktop](https://invent.kde.org/plasma/kwin/-/blob/Plasma/6.3/src/org.kde.KWin.VirtualDesktopManager.xml) accepts a zero-based insertion position. The selected tab follows the state Plasma reports.

## Tests

Run this command from the repository root with Qt 6 and Kirigami installed.

```sh
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software qmltestrunner -input tests/workspaces
```

The tests use sample data without calling KWin. In a live session, switch desktops using both a tab and a system shortcut, check attention indicators across activities and narrow the panel. Test **+** in a profile where you can create a real desktop.
