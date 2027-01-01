# Standalone components for Plasma 6

Keep your current desktop and add just the pieces you want. Each download works independently on **KDE Plasma 6.3 or later**. No compiler or administrator access is needed to install a component once its KDE dependencies are available.

For sliding yellow title tabs, the Qt widget style and the complete panel layout, use [BeNext.pyz](../../README.md#install-on-kde-plasma). The full installer already includes these components. Standalone packages have separate names and IDs, so installing or updating one leaves the copy managed by the full installer alone.

## Downloads

Use the [latest GitHub release](https://github.com/minibota/benext-kde/releases/latest). Choose one or both variants as needed.

| Component | File | What changes |
| --- | --- | --- |
| Plasma style | [Light](https://github.com/minibota/benext-kde/releases/latest/download/BeNextLight.tar.gz) · [Dark](https://github.com/minibota/benext-kde/releases/latest/download/BeNextDark.tar.gz) | Panels, task buttons, popups and controls, including colors for Plasma. Your panel layout stays intact. |
| Icons | [Light](https://github.com/minibota/benext-kde/releases/latest/download/BeNextIconsLight.tar.gz) · [Dark](https://github.com/minibota/benext-kde/releases/latest/download/BeNextIconsDark.tar.gz) | Applications, folders, actions, devices and status icons. Keep Breeze and hicolor installed for fallbacks. |
| Application colors | [Light](https://github.com/minibota/benext-kde/releases/latest/download/BeNextLight.colors) · [Dark](https://github.com/minibota/benext-kde/releases/latest/download/BeNextDark.colors) | The palette for applications that follow the system color scheme. |
| Cursors | [BeNextCursors.tar.gz](https://github.com/minibota/benext-kde/releases/latest/download/BeNextCursors.tar.gz) | Graphite pointers with gold and blue accents, in Xcursor and scalable formats. |
| Pulse | [BeNextPulse.plasmoid](https://github.com/minibota/benext-kde/releases/latest/download/BeNextPulse.plasmoid) | CPU, memory, disk space and activity, temperatures and network traffic. |
| Workspaces | [BeNextWorkspaces.plasmoid](https://github.com/minibota/benext-kde/releases/latest/download/BeNextWorkspaces.plasmoid) | A numbered virtual desktop switcher with window attention indicators. |
| Arrange | [BeNextArrange.kwinscript](https://github.com/minibota/benext-kde/releases/latest/download/BeNextArrange.kwinscript) | Five keyboard shortcuts to tile, reserve a column, stack, cycle and restore windows. |

## Install or update

To verify downloaded files, save [PACKAGES.sha256](https://github.com/minibota/benext-kde/releases/latest/download/PACKAGES.sha256) from the same release alongside them. Run `sha256sum --check --ignore-missing PACKAGES.sha256` in that directory. Check that each filename you want to install appears with `OK`.

**Styles, icons, colors and cursors.** Open **System Settings → Colors & Themes**. Choose **Plasma Style**, **Icons**, **Colors** or **Cursors**. Select **Install from File…**, choose the matching download without extracting it, select the entry marked **(Standalone)** and click **Apply**. For updates, replace the previous standalone entry if prompted. If Plasma imports a second palette, select the new one and remove the old one.

**Widgets and Arrange.** Open Konsole in the download folder as your regular user. Run only the commands for the components you want.

```sh
kpackagetool6 -t Plasma/Applet -i BeNextPulse.plasmoid
kpackagetool6 -t Plasma/Applet -i BeNextWorkspaces.plasmoid
kpackagetool6 -t KWin/Script -i BeNextArrange.kwinscript
```

For a newer version, replace `-i` with `-u`. Sign out and back in if Plasma still shows the old version.

- In **Edit Mode → Add Widgets**, search for **BeNext**. Place **Pulse (Standalone)** on the desktop for details or in a panel for CPU and memory. It uses [KSystemStats and KSysGuard](../../docs/PULSE.md#requirements). Place [Workspaces](../../docs/WORKSPACES.md) in a horizontal panel. Both widgets use Plasma's workspace D-Bus module.
- Enable **BeNext Arrange (Standalone)** in **System Settings → Window Management → KWin Scripts** and click **Apply**. Enable only one copy of Arrange to avoid shortcut conflicts. Hold **Meta + Ctrl + Alt** with **T**, **D**, **S**, **N** or **R**. The D shortcut reserves space even without Pulse. The [Focus shortcut](../../docs/ARRANGE.md) requires the full desktop's native plugin and is omitted here.

## Remove a component

Switch to another style, icon set, palette or cursor theme before removing its standalone entry in System Settings. Remove widget instances in **Edit Mode**. Restore any arranged windows and disable the script before uninstalling it.

```sh
kpackagetool6 -t Plasma/Applet -r org.minibota.benext.pulse
kpackagetool6 -t Plasma/Applet -r org.minibota.benext.workspaces
kpackagetool6 -t KWin/Script -r benext-arrange-standalone
```

## Build and test

From a Git checkout, use Python 3.10+ and Git. The builder reads tracked working files, so use a clean checkout of the intended release for distribution. It writes ten files, replacing only outputs with the same names. ZIP and tar entries use fixed ordering, permissions and timestamps.

```sh
python3 -B tools/store/build.py ../benext-components
python3 -B -m unittest discover -s tests -p test_store.py -v
```

The tests check package IDs, file contents, palettes, cursor aliases and attribution files. With `kpackagetool6` and the matching package structures installed, they also install, list and remove the two styles, both widgets and the KWin script in an isolated profile. On Debian 13 these checks use `kpackagetool6`, `libplasma6` and `kwin-common`. Test the visible result in a clean Plasma session before submitting a listing.

## Publishing on KDE Store

These are candidate uploads. Generating the files does not create listings.

1. Sign in to [KDE Store](https://store.kde.org/) and choose **Add Product** from your profile. Create one listing per download, including separate Light and Dark entries.
2. Select the corresponding category. Use [Plasma Themes](https://store.kde.org/browse?cat=104) for styles, [Full Icon Themes](https://store.kde.org/browse?cat=132) for icons, [Plasma Color Schemes](https://store.kde.org/browse?cat=112) for palettes and [KWin Scripts](https://store.kde.org/browse?cat=720) for Arrange. Select Cursors for the pointer theme and Plasma 6 widgets for the applets.
3. Attach the individual file from the tagged release. Include the version, a screenshot of just that component, its requirements, the [source](https://github.com/minibota/benext-kde), [licenses](../../LICENSE.md) and [credits](../../ATTRIBUTIONS.md). Link to the full installer separately. Verify discovery, installation and removal through Plasma's download dialog.
4. Update the same listing for later releases. Keep its file type and plugin ID stable.

A [Global Theme](https://develop.kde.org/docs/plasma/) can reference other installed components. The full BeNext theme requires native plugins, widgets, icons, a wallpaper and the panel template. Publishing its source directory alone would leave those dependencies unresolved. Use the individual packages until the full set can be installed together through the store.
