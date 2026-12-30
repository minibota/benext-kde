<div align="center">
  <img src="docs/benext.svg" width="72" height="72" alt="">
  <h1>BeNext KDE</h1>
  <p><strong>A BeOS-inspired desktop for KDE Plasma 6.</strong><br>
  Yellow window tabs, blue folders and two panels that keep your work in view.</p>

  <p><a href="https://github.com/minibota/benext-kde/releases/latest/download/BeNext.pyz"><img src="docs/download.svg" width="290" height="46" alt="Download the latest stable BeNext.pyz installer"></a></p>

  <a href="https://github.com/minibota/benext-kde/releases/latest"><img alt="BeNext 0.8.3" src="https://img.shields.io/badge/BeNext-0.8.3-ffcd36?labelColor=263444"></a>
  <a href="#install-on-kde-plasma"><img alt="KDE Plasma 6.3 or later" src="https://img.shields.io/badge/KDE_Plasma-6.3%2B-1769bc?logo=kde&amp;logoColor=white"></a>
  <a href="CMakeLists.txt"><img alt="Qt 6.7 or later" src="https://img.shields.io/badge/Qt-6.7%2B-287647?logo=qt&amp;logoColor=white"></a>
  <a href="#the-icon-collection"><img alt="945 icon designs" src="https://img.shields.io/badge/icon_designs-945-ffcd36?labelColor=263444"></a>
  <a href="https://github.com/minibota/benext-kde/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/minibota/benext-kde?color=1769bc"></a>
  <br>
  <a href="LICENSE.md#software-and-configuration"><img alt="Code and configuration licensed under GPL v3 or later" src="https://img.shields.io/badge/code-GPLv3%2B-1769bc?labelColor=263444"></a>
  <a href="LICENSE.md#artwork-and-documentation"><img alt="Artwork and documentation licensed under CC BY-SA 4.0" src="https://img.shields.io/badge/art%20%26%20docs-CC%20BY--SA%204.0-ffcd36?labelColor=263444"></a>

  <p><a href="#install-on-kde-plasma">Install</a> · <a href="#update-an-existing-installation">Update</a> · <a href="https://github.com/minibota/benext-kde/releases/latest">Release notes</a> · <a href="#panels">Panels</a> · <a href="#the-icon-collection">Icons</a> · <a href="APPLICATIONS.md">Apps</a> · <a href="#switch-or-restore">Restore</a></p>
</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="plasma/look-and-feel/org.minibota.beryllium.dark/contents/previews/preview.png">
  <img alt="BeNext desktop with Dolphin, Konsole, workspace tabs and an expanded Pulse monitor" src="plasma/look-and-feel/org.minibota.beryllium.light/contents/previews/preview.png" width="100%">
</picture>

[View Light](plasma/look-and-feel/org.minibota.beryllium.light/contents/previews/preview.png) · [View Dark](plasma/look-and-feel/org.minibota.beryllium.dark/contents/previews/preview.png) · [Window details](docs/preview.png)

The active window gets a short yellow title tab. The same yellow marks your current workspace and active task. A red dot tells you when a window on another desktop needs attention.

**Light and Dark install together.** Both include a C++ KWin decoration, a Qt 6 widget style, Plasma and Dolphin artwork, cursors, wallpapers, and matching themes for Konsole, Firefox and Chromium browsers. Light is the default.

| Light | Dark |
| --- | --- |
| [![Dolphin, a context menu and audio controls in Light](docs/desktop-apps-Light.png)](docs/desktop-apps-Light.png) | [![Dolphin, a context menu and audio controls in Dark](docs/desktop-apps-Dark.png)](docs/desktop-apps-Dark.png) |

The [previews](tools/preview/README.md) are rendered with Qt and Plasma components using sample data. KWin controls window placement. You can arrange windows freely or use your own tiling setup.

## Install on KDE Plasma

BeNext targets Linux desktops running **Plasma 6.3 or later** with Qt 6.7+ and KDecoration3. The current launcher can install missing dependencies with DNF on Fedora and APT on Debian and Ubuntu, including Kubuntu. On other distributions, install the [build dependencies](docs/INSTALL.md#requirements) first. A full installation needs a writable `/usr`. For a user-only setup, see [installing from source](docs/INSTALL.md#user-only-installation).

> **Which installer do I have?** The download button points to the latest [stable release](https://github.com/minibota/benext-kde/releases/latest). The published v0.8.3 launcher uses DNF and predates automatic updates. For APT support and one-command updates, [build the launcher from main](tools/release/README.md#build-from-a-commit). Check that `python3 BeNext.pyz --help` lists `--update`.

Close LibreOffice, open Konsole in the download folder and run as your regular user. The first command previews the changes. The second installs or updates BeNext.

```sh
python3 BeNext.pyz --dry-run
python3 BeNext.pyz
```

On first installation, BeNext builds both native plugins, installs Light and Dark, activates **Light** with Noto fonts and sets up the panels. The launcher can also match [LibreOffice 25.2 or later](office/README.md). It requests `sudo` for missing packages and system files. Sign out and back in to reload Plasma.

## Update an existing installation

Run **`python3 BeNext.pyz`** with a newer launcher. It detects the installed desktop and refreshes the theme, icons, cursors, application resources, panel widgets and supported integrations in one pass. It keeps the active variant, panel layout, custom fonts, wallpaper and locally edited files. To rule out a first installation, run `python3 BeNext.pyz --update`.

The updater checks LibreOffice and installs missing [login assets](docs/INSTALL.md#login-screen) for the detected display manager. Choosing a login theme remains a separate step in System Settings. Review any skipped files or integrations in the output, reopen GTK applications and sign back in to reload Plasma.

[Update behavior and individual commands](tools/release/README.md#update-from-a-previous-release) · [Native plugin upgrades](docs/INSTALL.md#upgrading) · [Verify a release download](tools/release/README.md#verify-the-download)

## Panels

![Light and Dark task buttons, notification badge, audio indicator and clock](docs/panels-preview.png)

| Panel | What it shows |
| --- | --- |
| Top | [Workspaces](docs/WORKSPACES.md) shows named or numbered virtual desktops. [Pulse](docs/PULSE.md) tracks CPU, memory and disk space. Open it for temperature and storage activity. |
| Bottom | Kickoff, open windows, the system tray and a clock. Unread counts and audio controls depend on the application and task manager. |

The [layout guide](docs/PANELS.md) covers existing panels, manual widget placement and the optional [task label and clock fonts](docs/PANELS.md#task-labels-and-clock).

## The icon collection

![Light and Dark application, action, device and file icons](docs/apps-preview.png)

Each variant covers [**3,009 icon names** across 945 designs](docs/ICONS.md#coverage). Aliases cover common package names and Flatpak IDs. Breeze and hicolor fill gaps. The [icon audit](docs/ICONS.md#missing-icons) lists applications that still use fallbacks.

[System tray](docs/tray-preview.png) · [Cursors](docs/cursors-preview.png) · [Office](docs/office-preview.png) · [SDDM Light](docs/sddm-Light.png) · [SDDM Dark](docs/sddm-Dark.png)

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
