# BeNext widgets

Both widgets work independently. After installing the theme, enter Plasma's Edit Mode and search for their names under **Add Widgets**. Remove either widget through Edit Mode. To install the pair together, use the [two-panel layout](PANELS.md).

| Widget | Use it to |
| --- | --- |
| [BeNext Workspaces](WORKSPACES.md) | Switch or add virtual desktops and spot windows that need attention. |
| [BeNext Pulse](PULSE.md) | Check resource use and find the volume closest to running out of space. |

The preview images use sample data. Before sharing your own screenshot, check which desktop names, volume labels, windows and notifications are visible.

## Ideas under consideration

These are design notes for future experiments. The current release includes only Workspaces and Pulse.

### Folder menus

A folder icon beside the application launcher could open a column for each level of a path. A yellow tab would mark the current location. A first version could support local folders, keyboard navigation, opening a location in Dolphin and Escape to dismiss. Dragging files between columns would need explicit move, copy and link choices, with tests for link cycles, read-only destinations and multiple displays.

### Detachable monitors

Inspired by BeOS Replicants, a small monitor could share sensor choices, colors and update frequency between the desktop and panel. Dragging would be available in Edit Mode. Tests would need to cover changing monitors, signing out and removing a view without losing the other view's settings.
