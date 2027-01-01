# The BeNext panel

Light and Dark share a single bottom panel. The [Workspaces](WORKSPACES.md) buttons sit beside the BeNext launcher. [Pulse](PULSE.md) shows CPU and memory in the panel, with a larger monitor on the desktop for storage, activity and history.

## Install

Download [BeNext.pyz](https://github.com/minibota/benext-kde/releases/latest/download/BeNext.pyz) and run it as your regular user in Plasma 6. The same command installs BeNext or updates an earlier version.

```sh
python3 BeNext.pyz
```

The installer migrates the old BeNext layout automatically. You do not need a separate panel command. Sign out and back in to reload Plasma. If the shell could not find a newly installed widget, run the command again after signing in.

From a [source checkout](INSTALL.md), use `python3 install.py --apply` for the first installation or `python3 install.py --update` for an upgrade. To set up only the panel and desktop monitor, use `python3 install.py --layout`. All three operations need `gdbus` and an unlocked desktop.

## Existing panels

The installer works on the primary display. A new bottom panel is 54 logical pixels high, opaque, flush with the edge and full width. It contains icon-only Kickoff, numbered Workspaces, the labeled Task Manager, a margin separator, compact Pulse, the system tray and a 24-hour clock. The Task Manager shows one row of windows from the current desktop, groups them when space runs out and supports muting applications.

| What Plasma already has | What the installer does |
| --- | --- |
| A bottom panel with a task manager and system tray | Reuses the panel, adds missing widgets and changes stock Kickoff to the BeNext icon. Keeps existing pins, custom launchers, clock preferences, panel size and other widgets. An icons-only task manager stays icons-only. |
| A BeNext top panel from 0.x | Removes the old managed panel after the new layout succeeds. If the panel contains personal widgets, only the identified BeNext widgets are removed. |
| A top panel previously extended by BeNext | Removes only marked additions. A previously empty panel filled entirely by BeNext is retired. |
| An unrelated top or side panel, or another display | Leaves it in place. |
| A desktop Pulse widget on the current activity | Keeps the existing instance and its position. Otherwise Plasma places one near the top right. |
| A locked, incompatible or ambiguous bottom panel | Stops the layout change. Unlock widgets or review the panel in **Edit Mode**, then retry. |

Plasma controls the final placement on an existing panel. Use **Edit Mode** to move an item if necessary. To turn on task labels, right-click the icons-only task manager in Edit Mode and choose **Show Alternatives → Task Manager**. Desktop names and the placement of open windows stay unchanged.

After migration, updates retain your layout edits. You can remove the small Pulse widget in Edit Mode and keep the desktop monitor. Switching between Light and Dark leaves the panel arrangement intact.

## Task buttons

![Light and Dark task states](frames.png)

In both Light and Dark, task buttons have a flat, neutral background and a thin outline. A gold underline marks the active window. A small red light in the upper corner flags a window requesting attention. A green bar tracks progress when an application reports it. Plasma draws the labels and icons and handles unread counts and speaker controls.

On the standard 54 px panel, each 46 px task slot has a 38 px visible frame with a 1 px outline and 6 px corners. The transparent padding remains clickable. The frame leaves 28 px for the icon. Plasma may adjust icon size and spacing for different panel heights, screen scales and Task Manager settings.

## Task labels and clock

The labeled Task Manager inherits the Plasma Shell font. BeNext requests Noto Sans Medium at 11 pt. Other widgets that inherit this font can also change. The updater replaces the previous BeNext Semibold preset only when it has a backup and the preset is still in use. It preserves custom fonts.

New clocks use Noto Sans Condensed Medium, with a 48 pt upper limit. Plasma fits the actual size to the panel height and the number of lines. If your system lacks the separate condensed family, it may display Noto Sans Medium.

To adjust only the clock, right-click it and open **Configure Digital Clock → Appearance → Text display → Manual → Choose Style…**. To explicitly apply the BeNext typography to an existing panel, install [Noto Sans](INSTALL.md#optional-fonts) and run `python3 BeNext.pyz --refresh-ui`. This sets the Plasma Shell font without changing application fonts. It keeps the date and time format, updates eligible clock presets and refreshes the installed window control icons. Restart GTK applications to pick up the new icons.

Use `python3 BeNext.pyz --restore-panel-fonts` to restore the saved shell and clock settings. The icon updates stay in place.

## Restore the layout

```sh
python3 BeNext.pyz --restore-panels
```

From source use `python3 install.py --restore-layout`. The broader `--restore` command also undoes managed panel changes.

The installer records ownership and IDs in `$XDG_STATE_HOME/beryllium/panels.json`, usually `~/.local/state/beryllium/panels.json`. Restore removes the BeNext-created panel or the widgets added to a reused panel, plus the desktop Pulse instance it placed. It keeps personal widgets. It does not reconstruct the retired 0.x layout. Both widgets remain available in **Add Widgets**.

If a D-Bus reply was lost, retry the same command. The installer checks whether the change completed or never started. If the saved IDs, ownership markers or positions are inconsistent, it keeps the record and stops. Review the affected widgets in **Edit Mode**. A panel containing new personal widgets cannot be removed automatically.

## Manual installation

Use **Edit Mode → Add Widgets** to place **BeNext Workspaces** or **BeNext Pulse** individually. **Edit Mode → Add Panel → BeNext Panel** uses the shared template. Undo manual additions in Edit Mode.

Leave **Desktop Layout** unchecked when switching Global Themes. Plasma may clear existing panels and desktop widgets before loading a global layout. The ownership record cannot reverse that reset.

## Verify the installation

Run `kpackagetool6 -t Plasma/LayoutTemplate -l` and look for `org.minibota.beryllium.panel`. Both widgets should appear in `kpackagetool6 -t Plasma/Applet -l`. To test the migration and restore logic with a simulated Plasma session, install Node.js and run `python3 -B -m unittest discover -s tests -p test_panels.py`.

KDE references include the [Plasma scripting API](https://develop.kde.org/docs/plasma/scripting/api/), [template loader](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/shell/scripting/scriptengine_v1.cpp) and [global layout reset](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/shell/shellcorona.cpp#L680).
