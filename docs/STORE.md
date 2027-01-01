# KDE Store listing drafts for BeNext 1.1.0

These English drafts are for review. The [GitHub release](https://github.com/minibota/benext-kde/releases/tag/v1.1.0) is the source for all ten uploads. Each file has an independent ID. Keep the same listing and ID when updating a component.

## Shared listing details

- **Author** — BeNext KDE contributors
- **Version** — 1.1.0
- **Requirements** — KDE Plasma 6.3 or later on Linux, plus any dependencies listed below
- **Source** — [minibota/benext-kde](https://github.com/minibota/benext-kde/tree/v1.1.0)
- **Support** — [Report a problem](https://github.com/minibota/benext-kde/issues)
- **Licensing** — [GPL-3.0-or-later for code and configuration, CC BY-SA 4.0 for artwork and documentation](../LICENSE.md). Include the [credits](../ATTRIBUTIONS.md).
- **Suggested closing line** — This standalone download keeps your desktop layout. For the sliding yellow window tabs and complete desktop, see the [full BeNext installer](https://github.com/minibota/benext-kde#install-on-kde-plasma).

## Titles and descriptions

| Title | Upload | Listing copy |
| --- | --- | --- |
| BeNext Light · Plasma Style | `BeNextLight.tar.gz` | Give panels, popups and controls a light gray finish inspired by BeOS. A gold line marks the active task, and a red indicator draws attention to waiting windows. Includes a matching Plasma palette. |
| BeNext Dark · Plasma Style | `BeNextDark.tar.gz` | Bring graphite panels and crisp controls to Plasma. Flat task buttons use a gold underline for focus and a green line for progress reported by apps. Includes a matching dark Plasma palette. |
| BeNext Icons Light | `BeNextIconsLight.tar.gz` | Add colorful application and folder icons, file types and rounded status symbols to a light desktop. Keep Breeze and hicolor installed for fallbacks. |
| BeNext Icons Dark | `BeNextIconsDark.tar.gz` | Find apps, devices and files at a glance with artwork tuned for dark desktops. The collection covers 3,009 names across 945 designs. Breeze and hicolor supply additional icons. |
| BeNext Light · Colors | `BeNextLight.colors` | Use cool gray surfaces, dark text and blue selection highlights in applications that follow the Plasma color scheme. |
| BeNext Dark · Colors | `BeNextDark.colors` | Apply a graphite palette with light text and blue highlights to applications that follow the Plasma color scheme. |
| BeNext Cursors | `BeNextCursors.tar.gz` | A graphite pointer set with gold and blue details. Includes Xcursor images, scalable artwork and common aliases. |
| BeNext Pulse | `BeNextPulse.plasmoid` | Put CPU and memory on the panel or add a desktop monitor with free disk space, temperatures, storage activity and network traffic. Requires KSystemStats and the KSysGuard sensor module. Available readings depend on the hardware. |
| BeNext Workspaces | `BeNextWorkspaces.plasmoid` | Switch virtual desktops from a numbered horizontal strip. The current desktop lights up in yellow and an amber bar flags a desktop that needs attention. Show names when space permits. |
| BeNext Arrange | `BeNextArrange.kwinscript` | Tile, stack, cycle or restore windows on the current desktop. Reserve a column for a desktop monitor. Enable the script in KWin Scripts, then use Meta + Ctrl + Alt with T, D, S, N or R. Enable only one copy of Arrange. |

## Publication checklist

1. Follow the [category and upload guide](../tools/store/README.md#publishing-on-kde-store). Start with the two Plasma styles.
2. Check the file against `PACKAGES.sha256`. Test with a clean Plasma profile, including a different system color scheme. Check keyboard navigation, 125% scaling and removal.
3. Capture the installed component by itself. Use sample documents, neutral desktop names and no personal notifications. Identify any other themes shown in the screenshot.
4. Save the listing in the matching category. Check discovery from the matching System Settings or Plasma download dialog. Test both a new installation and an update before promoting the listing.

Keep the full desktop on GitHub until a Global Theme can resolve its dependencies in a clean Plasma session. The native KWin and Qt plugins need the full installer or a matching native package.
