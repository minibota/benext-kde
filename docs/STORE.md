# BeNext on KDE Store

[Browse all ten components](https://store.kde.org/u/minibota1) for KDE Plasma 6.3 or later on Linux. Each download keeps your current panel layout. Open a listing, choose **Files** and follow the [installation and update guide](../tools/store/README.md#install-or-update).

For sliding yellow title tabs, the Qt widget style and the complete panel layout, use the [full installer](../README.md#install-on-kde-plasma). It includes all ten components and can use a [matching native package](../tools/native/README.md) for the KWin and Qt plugins.

## Titles and descriptions

| KDE Store listing | Category | Download |
| --- | --- | --- |
| [BeNext Light - Plasma Style](https://store.kde.org/p/2386116/) | Plasma Themes | `BeNextLight.tar.gz` |
| [BeNext Dark - Plasma Style](https://store.kde.org/p/2386117/) | Plasma Themes | `BeNextDark.tar.gz` |
| [BeNext Icons Light](https://store.kde.org/p/2386119/) | Full Icon Themes | `BeNextIconsLight.tar.gz` |
| [BeNext Icons Dark](https://store.kde.org/p/2386120/) | Full Icon Themes | `BeNextIconsDark.tar.gz` |
| [BeNext Light - Colors](https://store.kde.org/p/2386115/) | Plasma Color Schemes | `BeNextLight.colors` |
| [BeNext Dark - Colors](https://store.kde.org/p/2386118/) | Plasma Color Schemes | `BeNextDark.colors` |
| [BeNext Cursors](https://store.kde.org/p/2386121/) | Cursors | `BeNextCursors.tar.gz` |
| [BeNext Pulse](https://store.kde.org/p/2386122/) | Plasma 6 Monitoring | `BeNextPulse.plasmoid` |
| [BeNext Workspaces](https://store.kde.org/p/2386123/) | Plasma 6 Applets | `BeNextWorkspaces.plasmoid` |
| [BeNext Arrange](https://store.kde.org/p/2386124/) | KWin Scripts | `BeNextArrange.kwinscript` |

The Plasma styles change panels and popups. The color schemes apply to applications that follow Plasma colors. [Pulse](PULSE.md#requirements) monitors system activity, [Workspaces](WORKSPACES.md) switches virtual desktops and [Arrange](ARRANGE.md) provides five window management shortcuts. Arrange's additional Focus shortcut requires the full desktop.

## Shared listing details

- **Author** — BeNext KDE contributors
- **First store release** — [BeNext 1.1.0](https://github.com/minibota/benext-kde/releases/tag/v1.1.0)
- **Source** — [minibota/benext-kde](https://github.com/minibota/benext-kde)
- **Support** — [Report a problem](https://github.com/minibota/benext-kde/issues)
- **Licensing** — [GPL-3.0-or-later for code and configuration, CC BY-SA 4.0 for artwork and documentation](../LICENSE.md). See the [credits](../ATTRIBUTIONS.md).

## Publication checklist

1. Edit the existing listing above. Keep its KDE Store product ID, package ID and file type stable.
2. Use the individual file from the tagged GitHub release. Check it against that release's `PACKAGES.sha256`. Test installation, upgrades and removal in a clean Plasma profile. Check keyboard navigation, 125% scaling and a different system color scheme.
3. Refresh the preview if the component changed. Use sample documents, neutral desktop names and no personal notifications. Identify any extra themes shown.
4. Update the product and file versions, requirements and release notes. The store offers one license field. Choose GPLv3 for styles, color schemes, widgets and Arrange, or Creative Commons Attribution ShareAlike for icons and cursors. Keep the full license scopes and credits in the description.
5. Confirm the attached file appears before saving. Check its public **Files** tab, download the file and verify its checksum. Test discovery and installation in the relevant Plasma download dialog before announcing the update.
