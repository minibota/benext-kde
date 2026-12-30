# The two-panel layout

Light and Dark share a layout on the primary display. New panels span the full width, sit flush with the screen edge and use an opaque background. Heights are in logical pixels.

| Edge | New panel height | Contents from left to right |
| --- | ---: | --- |
| Top | 40 px | [Workspaces](WORKSPACES.md), expanding spacer, [Pulse](PULSE.md) |
| Bottom | 54 px | Icon-only Kickoff, labeled Task Manager, margin separator, system tray, 24-hour clock |

The new Task Manager shows one row of windows from the current desktop, groups tasks when space runs out and supports muting applications. The system tray retains Plasma's volume and notification controls. Audio indicators and unread counts depend on the signals each application sends.

The layout uses your existing KWin virtual desktops. It leaves desktop names, running applications and window placement alone. The tiled windows in the previews illustrate one way to use the available space.

## Refresh installed panels

If you already use the BeNext layout, update it in place from the repository root in your Plasma session.

```sh
python3 install.py --refresh-panels
```

This refreshes the Light and Dark Plasma styles, adjusts the padding around task buttons and updates Workspaces and Pulse with English labels. If Kickoff still uses the previous BeNext defaults, the installer replaces its icon and label with the compact [BeNext icon](benext.svg). Custom launchers, favorites and the existing panel layout stay in place.

To also use [Noto Sans and Noto Sans Mono](INSTALL.md#optional-fonts), install the fonts first, then run `python3 install.py --refresh-panels --fonts`. Use `python3 install.py --restore-fonts` to undo just the font change. Keep the refresh command separate from `--layout` and `--apply`.

Sign out and back in to reload Plasma, then reopen your applications. Check that the task buttons have space around their labels and that Workspaces and Pulse appear in English. A customized launcher keeps its existing appearance.

## Install

If you already have top and bottom panels, skip to [Keep both panels](#keep-both-panels). To try the standard layout on its own, run the following commands as your regular user from the repository root in a Plasma 6 session. The installer uses `gdbus`.

```sh
python3 install.py --dry-run --layout
python3 install.py --layout
```

The dry run describes the plan without querying the live desktop. The second command installs both widgets and the template, then asks Plasma to apply the layout. If Plasma cannot find the new widgets yet, sign out, sign back in and retry `python3 install.py --layout`.

For a full [Light installation](INSTALL.md) with panels, use `python3 install.py --apply --layout`. Omitting `--layout` during a full installation copies the files and preserves your current panels. Switching variants with `--switch` also preserves them.

## Existing panels

By default, `--layout` requires a free top edge. To keep an existing top and bottom panel, use [`--layout --merge-panels`](#keep-both-panels).

| Primary display before installation | What happens |
| --- | --- |
| Both horizontal edges free | Creates both panels. |
| Top free, one bottom Plasma panel containing a task manager and system tray | Keeps the entire bottom panel and adds only the top panel. Both labeled and icons-only task managers qualify. |
| Occupied top edge, multiple bottom panels, incompatible bottom panel or an existing BeNext panel | Stops before adding panels. |
| Plasma editing locked or required widgets unavailable | Stops before adding panels. |

Side panels and other displays stay in place. A reused bottom panel retains its launchers, filters, size and style. If it already has a pager, you can remove it in Edit Mode to keep desktop switching at the top only. Repeating `--layout` preserves the existing backup and avoids duplicates.

If you installed the single-panel layout in 0.7.0, use `python3 install.py --restore-layout` first. The current installer understands that backup, including the case where the previous bottom panel moved to the top with auto-hide enabled.

## Keep both panels

If the primary display already has one top panel and one bottom panel, run the following command to add BeNext widgets in place.

```sh
python3 install.py --layout --merge-panels
```

The installer checks the top panel for Workspaces and Pulse and adds only the missing widgets. It asks Plasma to place Workspaces at the start and appends Pulse at the end. Plasma may choose a different position for Workspaces. Use Edit Mode to adjust the order. The installer adds a flexible spacer between the widgets only if the top panel was empty.

Both panels keep their size, visibility settings and existing widgets. The bottom panel stays untouched, whatever it contains. To choose the exact positions yourself, [add the widgets manually](#manual-installation).

## Restore the layout

```sh
python3 install.py --restore-layout
```

After a merge, this removes only the widgets and spacer the installer added. Both panels and any widgets you already had stay in place. After a standard installation, it removes panels created by the installer and leaves a reused bottom panel intact. Both widgets remain available in **Add Widgets**. The broader `--restore` command also undoes panel changes if a backup exists.

The installer tracks its changes in `$XDG_STATE_HOME/beryllium/panels.json` (usually `~/.local/state/beryllium/panels.json`). For a standard installation it records an ownership marker, the ID of any reused panel and each new panel's edge, ID and widget IDs. This file can help undo the installation. It cannot reconstruct an entire desktop or recover individual widget settings.

If restoration stops and keeps the backup, inspect the affected panel in Edit Mode. Check for a locked panel or an interrupted installation. A panel the installer created may also have changed position or gained or lost widgets. Save any custom widgets or settings you want to keep before removing a panel created by the installer. Keep both of your original panels after a merge.

## Manual installation

After installing the theme, open **Edit Mode → Add Widgets**. Drag **BeNext Workspaces** and **BeNext Pulse** to the desired positions on your existing panel. Add a flexible spacer if you want to push the widgets apart.

To create panels manually, **Edit Mode → Add Panel → BeNext Panels** uses the default `--layout` compatibility rules. Undo any manual additions in Edit Mode. The installer tracks only the changes it makes.

**Leave Desktop Layout unchecked in Global Theme settings to keep your current desktop.** KDE may clear existing panels and desktop widgets before loading the theme's layout. An installer backup cannot reverse that reset. Use `--layout` to add the panels without resetting the desktop.

## Verify the installation

Run `kpackagetool6 -t Plasma/LayoutTemplate -l` and look for `org.minibota.beryllium.panel`. Both widgets should appear in `kpackagetool6 -t Plasma/Applet -l`. To test the layout and restore logic with a simulated Plasma session, install Node.js and run `python3 -B -m unittest discover -s tests -p test_panels.py`.

KDE references include the [Plasma scripting API](https://develop.kde.org/docs/plasma/scripting/api/), [template loader](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/shell/scripting/scriptengine_v1.cpp) and [global layout reset](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/shell/shellcorona.cpp#L680).
