# BeNext Workspaces

Workspaces sits beside the **B** launcher on the [bottom panel](PANELS.md). The yellow button marks the current virtual desktop.

## Navigation

- Click a number or focus it and press Enter. KWin's keyboard shortcuts still work.
- Hover over a number for the desktop name. Right-click and select **Show numbers and names** to display names when space permits.
- Scroll or drag a crowded row to reveal other desktops. The active desktop scrolls into view automatically.
- Right-click and choose **Add virtual desktop**. This action is available when KWin reports fewer than 20 desktops and the session permits desktop management.
- Use **System Settings → Window Management → Virtual Desktops** to rename or reorder desktops.

## Attention indicators

An amber bar marks a desktop containing a window that requests attention in the current activity. A window on multiple desktops can light several bars. Workspaces skips windows shown on every desktop.

The indicator follows Plasma's attention flag. An unread message only lights the bar if its application requests attention. The widget does not read message contents or log window titles.

## Installation and testing

Run `python3 BeNext.pyz` to install or update, then sign out and back in. See the [widget guide](WIDGETS.md) for placement. Workspaces uses Plasma's task manager, KConfig and workspace D-Bus QML modules.

With Qt 6 and Kirigami installed, run the offscreen tests from the repository root.

```sh
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software qmltestrunner -input tests/workspaces
```

The tests use sample data. To verify integration, switch desktops using both a button and a KWin shortcut, check attention across activities and narrow the panel. Adding a desktop in a live session changes KWin's desktop list.
