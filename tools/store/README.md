# Standalone components for Plasma 6

Keep your current desktop and add just the pieces you want. Each download works independently on **KDE Plasma 6.3 or later**. No compiler or administrator access is needed to install a component once its KDE dependencies are available.

For sliding yellow title tabs, the Qt widget style and the complete panel layout, use [BeNext.pyz](../../README.md#install-on-kde-plasma). The full installer already includes these components. Standalone packages have separate names and IDs, so installing or updating one leaves the copy managed by the full installer alone.

## Downloads

Choose a component below. On [KDE Store](https://store.kde.org/u/minibota1), open **Files** to download it. The GitHub links download the same components from the [latest release](https://github.com/minibota/benext-kde/releases/latest).

| Component | KDE Store | GitHub download | What changes |
| --- | --- | --- | --- |
| Plasma style | [Light](https://store.kde.org/p/2386116/) · [Dark](https://store.kde.org/p/2386117/) | [Light](https://github.com/minibota/benext-kde/releases/latest/download/BeNextLight.tar.gz) · [Dark](https://github.com/minibota/benext-kde/releases/latest/download/BeNextDark.tar.gz) | Panels, task buttons, popups and controls, including colors for Plasma. Your panel layout stays intact. |
| Icons | [Light](https://store.kde.org/p/2386119/) · [Dark](https://store.kde.org/p/2386120/) | [Light](https://github.com/minibota/benext-kde/releases/latest/download/BeNextIconsLight.tar.gz) · [Dark](https://github.com/minibota/benext-kde/releases/latest/download/BeNextIconsDark.tar.gz) | Applications, folders, actions, devices and status icons. Keep Breeze and hicolor installed for fallbacks. |
| Application colors | [Light](https://store.kde.org/p/2386115/) · [Dark](https://store.kde.org/p/2386118/) | [Light](https://github.com/minibota/benext-kde/releases/latest/download/BeNextLight.colors) · [Dark](https://github.com/minibota/benext-kde/releases/latest/download/BeNextDark.colors) | The palette for applications that follow the system color scheme. |
| Cursors | [Cursors](https://store.kde.org/p/2386121/) | [BeNextCursors.tar.gz](https://github.com/minibota/benext-kde/releases/latest/download/BeNextCursors.tar.gz) | Graphite pointers with gold and blue accents, in Xcursor and scalable formats. |
| Pulse | [Pulse](https://store.kde.org/p/2386122/) | [BeNextPulse.plasmoid](https://github.com/minibota/benext-kde/releases/latest/download/BeNextPulse.plasmoid) | CPU, memory, disk space and activity, temperatures and network traffic. |
| Workspaces | [Workspaces](https://store.kde.org/p/2386123/) | [BeNextWorkspaces.plasmoid](https://github.com/minibota/benext-kde/releases/latest/download/BeNextWorkspaces.plasmoid) | A numbered virtual desktop switcher with window attention indicators. |
| Arrange | [Arrange](https://store.kde.org/p/2386124/) | [BeNextArrange.kwinscript](https://github.com/minibota/benext-kde/releases/latest/download/BeNextArrange.kwinscript) | Five keyboard shortcuts to tile, reserve a column, stack, cycle and restore windows. |

## Install or update

Save [PACKAGES.sha256](https://github.com/minibota/benext-kde/releases/latest/download/PACKAGES.sha256) alongside the latest downloads. If the **Files** tab shows an older version, get the checksum list from the [matching GitHub release](https://github.com/minibota/benext-kde/releases). Run `sha256sum --check --ignore-missing PACKAGES.sha256` in that directory. Check that each filename you want to install appears with `OK`.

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

The tests check package IDs, file contents, palettes, cursor aliases and attribution files. With `kpackagetool6` and the matching package structures installed, they also install, list and remove the two styles, both widgets and the KWin script in an isolated profile. On Debian 13 these checks use `kpackagetool6`, `libplasma6` and `kwin-common`. Test the visible result in a clean Plasma session before updating a listing.

## Publishing on KDE Store

All ten components have [existing KDE Store listings](../../docs/STORE.md). GitHub releases and KDE Store updates are separate. After publishing a release, edit the corresponding entries and follow the [publication checklist](../../docs/STORE.md#publication-checklist). Keep the existing product IDs so saved links continue to work.

The complete desktop uses native KWin and Qt plugins. Keep the [full installer](../../README.md#install-on-kde-plasma) on GitHub until a Global Theme can resolve all its dependencies in a clean Plasma session.
