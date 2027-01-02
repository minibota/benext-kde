<div align="center">
  <img src="docs/benext.svg" width="72" height="72" alt="">
  <h1>BeNext KDE</h1>
  <p><strong>A BeOS-inspired desktop for KDE Plasma 6.</strong><br>
  Sliding yellow title tabs, one bottom panel and a live system monitor.</p>

  <p><a href="https://github.com/minibota/benext-kde/releases/latest/download/BeNext.pyz"><img src="docs/download.svg" width="290" height="46" alt="Download the latest stable BeNext.pyz installer"></a></p>

  <a href="https://github.com/minibota/benext-kde/releases/latest"><img alt="BeNext 1.1.0" src="https://img.shields.io/badge/BeNext-1.1.0-ffcd36?labelColor=263444"></a>
  <a href="https://store.kde.org/u/minibota1"><img alt="BeNext components on KDE Store" src="https://img.shields.io/badge/KDE_Store-10_components-1769bc?logo=kde&amp;logoColor=white"></a>
  <a href="#install-on-kde-plasma"><img alt="KDE Plasma 6.3 or later" src="https://img.shields.io/badge/KDE_Plasma-6.3%2B-1769bc?logo=kde&amp;logoColor=white"></a>
  <a href="https://github.com/minibota/benext-kde/actions/workflows/installer.yml"><img alt="Installer and native checks" src="https://github.com/minibota/benext-kde/actions/workflows/installer.yml/badge.svg?branch=main"></a>
  <a href="CMakeLists.txt"><img alt="Qt 6.7 or later" src="https://img.shields.io/badge/Qt-6.7%2B-287647?logo=qt&amp;logoColor=white"></a>
  <a href="#the-icon-collection"><img alt="945 icon designs" src="https://img.shields.io/badge/icon_designs-945-ffcd36?labelColor=263444"></a>
  <a href="https://github.com/minibota/benext-kde/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/minibota/benext-kde?color=1769bc"></a>
  <br>
  <a href="LICENSE.md#software-and-configuration"><img alt="Code and configuration licensed under GPL v3 or later" src="https://img.shields.io/badge/code-GPLv3%2B-1769bc?labelColor=263444"></a>
  <a href="LICENSE.md#artwork-and-documentation"><img alt="Artwork and documentation licensed under CC BY-SA 4.0" src="https://img.shields.io/badge/art%20%26%20docs-CC%20BY--SA%204.0-ffcd36?labelColor=263444"></a>

  <p><a href="https://minibota.github.io/benext-kde/">Explore Light &amp; Dark</a> · <a href="#install-on-kde-plasma">Install</a> · <a href="#update-an-existing-installation">Update</a> · <a href="#individual-downloads">KDE Store</a> · <a href="https://github.com/minibota/benext-kde/releases/latest">Release notes</a> · <a href="#panels">Panels</a> · <a href="#the-icon-collection">Icons</a> · <a href="APPLICATIONS.md">Apps</a> · <a href="#switch-or-restore">Restore</a></p>
</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="plasma/look-and-feel/org.minibota.beryllium.dark/contents/previews/preview.png">
  <img alt="BeNext desktop with Dolphin, Konsole, numbered desktops and Pulse" src="plasma/look-and-feel/org.minibota.beryllium.light/contents/previews/preview.png" width="100%">
</picture>

[View Light](plasma/look-and-feel/org.minibota.beryllium.light/contents/previews/preview.png) · [View Dark](plasma/look-and-feel/org.minibota.beryllium.dark/contents/previews/preview.png) · [Window details](docs/preview.png)

The active window has a short yellow title tab. In the panel, a gold underline marks its task button and a yellow button highlights the current desktop. An amber bar flags a desktop that needs attention.

**Light and Dark install together.** Both include a C++ KWin decoration, a Qt 6 widget style, Plasma and Dolphin artwork, cursors, wallpapers, and matching themes for Konsole, Firefox and Chromium browsers. Light is the default. To keep your current layout, choose [individual components on KDE Store](#individual-downloads).

| Light | Dark |
| --- | --- |
| [![Dolphin, a context menu and audio controls in Light](docs/desktop-apps-Light.png)](docs/desktop-apps-Light.png) | [![Dolphin, a context menu and audio controls in Dark](docs/desktop-apps-Dark.png)](docs/desktop-apps-Dark.png) |

The [previews](tools/preview/README.md) are rendered with Qt and Plasma components using sample data. KWin controls window placement. Use normal window placement, your own tiling setup or [BeNext Arrange](docs/ARRANGE.md).

## Install on KDE Plasma

For the full desktop, use Linux with **KDE Plasma 6.3+**, Qt 6.7+, Python 3.10+ and a writable `/usr`. BeNext can install missing build packages with DNF on Fedora and APT on Debian and Ubuntu, including Kubuntu. On other distributions, install the [dependencies](docs/INSTALL.md#requirements) first.

1. Download [BeNext.pyz](https://github.com/minibota/benext-kde/releases/latest/download/BeNext.pyz). Close LibreOffice and open Konsole in the download folder.
2. Run this command as your regular user. It works for **both installation and updates**.

```sh
python3 BeNext.pyz
```

Sign out and back in once to load the new plugins and widgets. On first installation, BeNext installs both variants, activates **Light**, sets up Noto fonts and the panel, and matches [LibreOffice 25.2+](office/README.md) when available. It asks for `sudo` for system packages and native plugins. To switch later, run `python3 BeNext.pyz --switch Dark` or `--switch Light`.

[Verify your download](tools/release/README.md#verify-the-download) · [Preview changes with --dry-run](tools/release/README.md#use-the-launcher) · [Install from source or without system plugins](docs/INSTALL.md#user-only-installation)

## Update an existing installation

If you installed with the launcher, download the latest [BeNext.pyz](https://github.com/minibota/benext-kde/releases/latest/download/BeNext.pyz), close LibreOffice and run `python3 BeNext.pyz` again. That's all you need to move from 1.0.1 to 1.1.0. If you separately installed [benext-native](tools/native/README.md), update that package first.

Upgrading from 0.x moves BeNext widgets to the bottom panel and adds Pulse to the desktop. Unrelated panels and personal widgets stay in place. A reused panel keeps its task manager and pinned apps. See [existing panel behavior](docs/PANELS.md#existing-panels).

Updates preserve the selected appearance, wallpaper, manual fonts and locally edited assets. If an integration is busy, close the affected application and repeat the same command. Use `--update` only if you want to rule out a first installation.

[Upgrade details](docs/INSTALL.md#upgrading) · [Login screen](docs/INSTALL.md#login-screen) · [Launcher options](tools/release/README.md#use-the-launcher)

## Individual downloads

Choose a component on [KDE Store](https://store.kde.org/u/minibota1) and open **Files**, or download it directly from GitHub. Both options keep your panel layout. The full installer already includes all ten components.

| Component | KDE Store | Direct download |
| --- | --- | --- |
| Plasma style | [Light](https://store.kde.org/p/2386116/) · [Dark](https://store.kde.org/p/2386117/) | [Light](https://github.com/minibota/benext-kde/releases/latest/download/BeNextLight.tar.gz) · [Dark](https://github.com/minibota/benext-kde/releases/latest/download/BeNextDark.tar.gz) |
| Icon theme | [Light](https://store.kde.org/p/2386119/) · [Dark](https://store.kde.org/p/2386120/) | [Light](https://github.com/minibota/benext-kde/releases/latest/download/BeNextIconsLight.tar.gz) · [Dark](https://github.com/minibota/benext-kde/releases/latest/download/BeNextIconsDark.tar.gz) |
| Color scheme | [Light](https://store.kde.org/p/2386115/) · [Dark](https://store.kde.org/p/2386118/) | [Light](https://github.com/minibota/benext-kde/releases/latest/download/BeNextLight.colors) · [Dark](https://github.com/minibota/benext-kde/releases/latest/download/BeNextDark.colors) |
| Mouse pointers | [Cursors](https://store.kde.org/p/2386121/) | [Cursors](https://github.com/minibota/benext-kde/releases/latest/download/BeNextCursors.tar.gz) |
| System monitor | [Pulse](https://store.kde.org/p/2386122/) | [Pulse](https://github.com/minibota/benext-kde/releases/latest/download/BeNextPulse.plasmoid) |
| Virtual desktops | [Workspaces](https://store.kde.org/p/2386123/) | [Workspaces](https://github.com/minibota/benext-kde/releases/latest/download/BeNextWorkspaces.plasmoid) |
| Window tiling and stacking | [Arrange](https://store.kde.org/p/2386124/) | [Arrange](https://github.com/minibota/benext-kde/releases/latest/download/BeNextArrange.kwinscript) |

Follow the [component guide](tools/store/README.md) to verify, install or remove each download. The sliding yellow tabs, Qt application style and Arrange's Focus shortcut require the native plugins.

For a fresh installation on Debian 13 or Fedora 44 (x86-64), you can [install the optional DEB or RPM](tools/native/README.md) before running the launcher to skip local compilation. Use the same release for both files.

## Panels

![Single bottom panel with desktops, task labels, audio, Pulse and the clock in Light and Dark](docs/panels-preview.png)

- **[Workspaces](docs/WORKSPACES.md)** sits beside the B launcher. Click a number to switch desktops or hover to see its name.
- **[Task buttons](docs/PANELS.md#task-buttons)** underline the active window in gold. A red light marks pending attention and a green line shows progress.
- **[Pulse](docs/PULSE.md)** shows CPU and RAM in the panel. The desktop widget adds disk space, temperatures, network traffic and a minute of history.
- **[Window tabs](APPLICATIONS.md#window-decoration)** slide with Shift + drag. Shift + double-click resets the position. Click a tab's speaker to mute or unmute matching playback streams.
- **[Konsole](APPLICATIONS.md#konsole)** shows an animated line during a long foreground job. For a green or red result, try `python3 BeNext.pyz --run make test` from your project, using the path to your downloaded installer.
- **[BeNext Arrange](docs/ARRANGE.md)** adds optional shortcuts for tiling, stacking, leaving space for Pulse and switching Focus mode on or off.

## The icon collection

![Light and Dark application, action, device and file icons](docs/apps-preview.png)

Each variant covers [**3,009 icon names** across 945 designs](docs/ICONS.md#coverage). Aliases cover common package names and Flatpak IDs. Breeze and hicolor fill gaps. The [icon audit](docs/ICONS.md#missing-icons) lists applications that still use fallbacks.

[Search the icon catalog](https://minibota.github.io/benext-kde/icons.html) · [System tray](docs/tray-preview.png) · [Cursors](docs/cursors-preview.png) · [Office](docs/office-preview.png) · [SDDM Light](docs/sddm-Light.png) · [SDDM Dark](docs/sddm-Dark.png)

## Switch or restore

Run these commands from the folder containing the installer.

| Action | Command |
| --- | --- |
| Switch to Dark | `python3 BeNext.pyz --switch Dark` |
| Return to Light | `python3 BeNext.pyz --switch Light` |
| Restore the previous desktop fonts | `python3 BeNext.pyz --restore-fonts` |
| Restore the previous Plasma and clock fonts | `python3 BeNext.pyz --restore-panel-fonts` |
| Restore the previous LibreOffice appearance | `python3 BeNext.pyz --restore-office` |
| Undo the panel setup | `python3 BeNext.pyz --restore-panels` |
| Restore saved desktop settings | `python3 BeNext.pyz --restore` |

Close LibreOffice before switching variants or restoring its settings. Restoring [saved settings](docs/INSTALL.md#restore-previous-settings) keeps the installed themes and LibreOffice extension available.

## Make it yours

[Dolphin and Konsole](APPLICATIONS.md#dolphin) · [Chrome](APPLICATIONS.md#chrome) · [Firefox](APPLICATIONS.md#firefox) · [LibreOffice and OpenOffice](office/README.md) · [Login screens](docs/INSTALL.md#login-screen)

## Contributing

Read the [contribution guide](CONTRIBUTING.md) to report bugs, request icons or submit a pull request. For visual changes, include Light and Dark examples at the same scale with private details removed.

[Testing and asset generation](docs/TESTS.md) · [Standalone launcher](tools/release/README.md) · [Open issues](https://github.com/minibota/benext-kde/issues)

## License

- **Software and configuration** use the [GNU General Public License v3 or later](LICENSES/GPL-3.0-or-later.txt).
- **Original artwork and documentation** use [Creative Commons Attribution-ShareAlike 4.0 International](LICENSES/CC-BY-SA-4.0.txt).

See the [license guide](LICENSE.md) for mixed packages, [REUSE.toml](REUSE.toml) for file-level terms and [attributions](ATTRIBUTIONS.md) for credits, trademarks and a sample attribution.
