# The two-panel layout

Light and Dark share a layout on the primary display. New panels span the full width, sit flush with the screen edge and use an opaque background. Heights are in logical pixels.

| Edge | New panel height | Contents from left to right |
| --- | ---: | --- |
| Top | 40 px | [Workspaces](WORKSPACES.md), expanding spacer, [Pulse](PULSE.md) |
| Bottom | 54 px | Icon-only Kickoff, labeled Task Manager, margin separator, system tray, 24-hour clock |

The Task Manager shows one row of windows from the current desktop, groups tasks when space runs out and supports muting applications. The system tray retains Plasma's volume and notification controls. Audio indicators and unread counts depend on the signals each application sends.

Workspaces follows KWin's virtual desktops. The installer preserves desktop names and window placement.

## Install

The [standalone launcher](../tools/release/README.md#use-the-launcher) requests the standard layout on first installation. An in-place update preserves the existing layout. To install the panels separately from the [source checkout](INSTALL.md), run these commands as a regular user in a Plasma 6 session with `gdbus` available.

```sh
python3 install.py --dry-run --layout
python3 install.py --layout
```

The dry run describes the plan without querying the live desktop. The second command installs the widgets and template, then asks Plasma to apply the layout. If Plasma cannot find the new widgets, sign out, sign back in and retry `python3 install.py --layout`.

For a full Light installation with panels, use `python3 install.py --apply --layout`. Running `python3 install.py --apply` or switching variants with `--switch` preserves the current panel arrangement.

## Existing panels

The installer checks the primary display before changing the layout. Side panels and other displays stay in place.

| Source installer option | Requirements and behavior |
| --- | --- |
| `--layout` | Creates both panels when both edges are free. If the top is free and the bottom has one Plasma panel with a task manager and system tray, it keeps that panel and adds the top panel. Both labeled and icons-only task managers qualify. |
| `--layout --merge-panels` | Requires one Plasma panel at each horizontal edge. Adds only missing BeNext widgets to the top panel and an expanding spacer if the panel was empty. Existing widgets and panel settings stay in place. |
| `--refresh-panels` | Updates installed BeNext Plasma styles, widgets and the original launcher defaults without rearranging panels. Preserves customized launchers. Sign out and back in to reload Plasma. |

If Plasma editing is locked, required widgets are missing or a layout fails the compatibility checks, the installer stops before adding panels. Use **Edit Mode** to adjust widget order or [place widgets manually](#manual-installation).

An automatic update refreshes the widget files and Plasma artwork. It only migrates the original launcher on a bottom panel created by BeNext. It preserves custom launcher icons, favorites, panel positions, manual clock settings and explicit Plasma font overrides. The commands below let you request the BeNext typography explicitly.

## Task labels and clock

![Task labels, window states and clock in Light and Dark](panels-preview.png)

Install [Noto Sans](INSTALL.md#optional-fonts) first. Run the following commands from the download folder in your Plasma session. This update keeps the panel layout, task manager, launchers, date and time format intact.

```sh
python3 BeNext.pyz --refresh-ui --dry-run
python3 BeNext.pyz --refresh-ui
```

In a source checkout, replace `BeNext.pyz` with `install.py`. Sign out and back in if Plasma still shows the previous font.

The standard Task Manager inherits the Plasma Shell font. The update sets it to Noto Sans Semibold 11 pt in `plasmashellrc`. This weight applies to all task labels and other widgets that inherit the shell font. Application fonts stay unchanged.

New bottom panels and the first UI update use **Noto Sans Condensed Medium** for the Digital Clock. Plasma fits the time to the available space, up to 48 pt. A shorter panel or a second line for the date can reduce the displayed size. Systems without a separate condensed family may display Noto Sans Medium.

To adjust only the clock, right-click it and open **Configure Digital Clock → Appearance → Text display → Manual → Choose Style…**. Subsequent UI updates preserve manual adjustments, except for the previous BeNext 13 pt Semibold preset, which they upgrade automatically.

The first update saves the shell and clock settings in `$XDG_STATE_HOME/beryllium/panel-fonts.json`. Run `python3 BeNext.pyz --restore-panel-fonts` to undo these font changes. The update also refreshes window controls in installed BeNext icon themes. Quit and reopen GTK applications to pick up the icons. The font restore leaves the updated icons in place.

## Restore the layout

```sh
python3 install.py --restore-layout
```

The installer removes only the panels or individual widgets it added. A reused panel keeps its existing widgets. Both BeNext widgets remain available in **Add Widgets**. The broader `--restore` command also undoes panel changes if a backup exists.

The installer records ownership and IDs in `$XDG_STATE_HOME/beryllium/panels.json` (usually `~/.local/state/beryllium/panels.json`). Repeating the layout command preserves the existing record and avoids duplicates. This file cannot reconstruct an entire desktop or recover individual widget settings.

If restoration stops and keeps the backup, inspect the affected panel in Edit Mode. The installer checks for locks, moved panels and changes in widget ownership or membership. Save any custom widgets or settings you want to keep before removing a panel.

## Manual installation

After installing the theme, open **Edit Mode → Add Widgets**. Drag **BeNext Workspaces** and **BeNext Pulse** to the desired positions. Add a flexible spacer to push the widgets apart.

**Edit Mode → Add Panel → BeNext Panels** uses the standard layout compatibility rules. Undo manual additions in Edit Mode.

**Leave Desktop Layout unchecked in Global Theme settings to keep your current desktop.** KDE may clear existing panels and desktop widgets before loading the theme's layout. An installer backup cannot reverse that reset.

## Verify the installation

Run `kpackagetool6 -t Plasma/LayoutTemplate -l` and look for `org.minibota.beryllium.panel`. Both widgets should appear in `kpackagetool6 -t Plasma/Applet -l`. To test the layout and restore logic with a simulated Plasma session, install Node.js and run `python3 -B -m unittest discover -s tests -p test_panels.py`.

KDE references include the [Plasma scripting API](https://develop.kde.org/docs/plasma/scripting/api/), [template loader](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/shell/scripting/scriptengine_v1.cpp) and [global layout reset](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/shell/shellcorona.cpp#L680).
