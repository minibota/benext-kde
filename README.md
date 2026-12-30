<div align="center">
  <img src="docs/benext.svg" width="72" height="72" alt="">
  <h1>BeNext KDE</h1>
  <p><strong>A BeOS-inspired desktop for KDE Plasma 6.</strong><br>
  Yellow window tabs, blue folders and two panels that keep your work in view.</p>

  <a href="#upgrading-from-081"><img alt="BeNext 0.8.2" src="https://img.shields.io/badge/BeNext-0.8.2-ffcd36?labelColor=263444"></a>
  <a href="#install-on-fedora-kde"><img alt="KDE Plasma 6.3 or later" src="https://img.shields.io/badge/KDE_Plasma-6.3%2B-1769bc?logo=kde&amp;logoColor=white"></a>
  <a href="CMakeLists.txt"><img alt="Qt 6.7 or later" src="https://img.shields.io/badge/Qt-6.7%2B-287647?logo=qt&amp;logoColor=white"></a>
  <a href="#the-icon-collection"><img alt="945 icon designs" src="https://img.shields.io/badge/icon_designs-945-ffcd36?labelColor=263444"></a>
  <a href="https://github.com/minibota/benext-kde/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/minibota/benext-kde?color=1769bc"></a>
  <br>
  <a href="LICENSE.md#software-and-configuration"><img alt="Code and configuration licensed under GPL v3 or later" src="https://img.shields.io/badge/code-GPLv3%2B-1769bc?labelColor=263444"></a>
  <a href="LICENSE.md#artwork-and-documentation"><img alt="Artwork and documentation licensed under CC BY-SA 4.0" src="https://img.shields.io/badge/art%20%26%20docs-CC%20BY--SA%204.0-ffcd36?labelColor=263444"></a>

  <p><a href="#install-on-fedora-kde">Install</a> · <a href="#upgrading-from-081">Upgrade</a> · <a href="#set-up-the-panels">Panels</a> · <a href="#the-icon-collection">Icons</a> · <a href="APPLICATIONS.md">Apps</a> · <a href="#switch-or-restore">Restore</a></p>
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

## Upgrading from 0.8.1

Already have the two panels? From your BeNext checkout, refresh them in place. The command keeps your widgets, favorites, panel positions and chosen variant.

```sh
git pull --ff-only
sudo dnf install fontconfig google-noto-sans-vf-fonts google-noto-sans-mono-vf-fonts
python3 install.py --refresh-panels --fonts
```

Sign out and back in to reload Plasma. The original BeNext launcher now shows just the **B** icon. Task buttons have more padding, and Workspaces and Pulse use English labels. A customized launcher stays as you set it.

To keep your current fonts, skip the font packages and omit `--fonts`. See [full upgrade instructions](docs/INSTALL.md#upgrading) to update the native plugins and application assets as well.

## Install on Fedora KDE

Use a regular Fedora KDE session with a writable system partition. The native plugins require KDecoration3, Qt 6 and a C++20 compiler.

```sh
sudo dnf install git gcc-c++ cmake make extra-cmake-modules qt6-qtbase-devel kf6-kcoreaddons-devel kdecoration-devel libksysguard ksystemstats glib2 fontconfig google-noto-sans-vf-fonts google-noto-sans-mono-vf-fonts
git clone https://github.com/minibota/benext-kde.git
cd benext-kde
python3 install.py --dry-run --apply --fonts
python3 install.py --apply --fonts
```

Run the installer as your regular user. It requests elevated privileges for the native plugins. To keep your current decoration and widget style, use [the user-only installation](docs/INSTALL.md#user-only-installation). Both paths preserve your panel layout.

The optional [font settings](docs/INSTALL.md#optional-fonts) use Noto Sans at 11 pt for menus and interface text, 10 pt for small labels and 12 pt semibold for titles. Fixed-width text uses Noto Sans Mono at 13.5 pt. Applications with a custom font may keep it.

## Set up the panels

| Top panel | Bottom panel |
| --- | --- |
| [Workspaces](docs/WORKSPACES.md) shows numbered or named virtual desktops. [Pulse](docs/PULSE.md) tracks CPU, memory and disk space, with temperature and storage activity in the expanded view. | **Kickoff**, open windows, the system tray and a clock. Attention indicators, unread counts and audio controls depend on the application and task manager. |

Choose the command that matches your primary display.

| Current layout | Command |
| --- | --- |
| No horizontal panels, or a bottom panel with tasks and system tray | `python3 install.py --layout` |
| Both edges occupied, want to add Workspaces and Pulse to the top | `python3 install.py --layout --merge-panels` |
| BeNext panels already in place | `python3 install.py --refresh-panels` |

The [merge option](docs/PANELS.md#keep-both-panels) adds only missing widgets and leaves the bottom panel alone. To choose the exact positions yourself, use **Edit Mode → Add Widgets**.

## The icon collection

![Light and Dark application, action, device and file icons](docs/apps-preview.png)

Each variant covers [**3,009 icon names** across 945 designs](docs/ICONS.md#coverage). Aliases cover common package names and Flatpak IDs. Breeze and hicolor fill gaps. Run `python3 install.py --audit-icons` to see which of your installed applications still use fallbacks.

[System tray](docs/tray-preview.png) · [Cursors](docs/cursors-preview.png) · [Office](docs/office-preview.png) · [SDDM Light](docs/sddm-Light.png) · [SDDM Dark](docs/sddm-Dark.png)

## Switch or restore

| Action | Command |
| --- | --- |
| Switch to Dark | `python3 install.py --switch Dark` |
| Return to Light | `python3 install.py --switch Light` |
| Restore only the previous fonts | `python3 install.py --restore-fonts` |
| Undo the panel setup | `python3 install.py --restore-layout` |
| Restore the saved desktop preferences and panels | `python3 install.py --restore` |

The installer keeps [backups](docs/INSTALL.md#restore-previous-settings) under `$XDG_STATE_HOME/beryllium`, usually `~/.local/state/beryllium`. BeNext retains the original Beryllium package IDs so earlier installations and backups continue to work.

## Make it yours

[Dolphin and Konsole](APPLICATIONS.md#dolphin) · [Chrome](APPLICATIONS.md#chrome) · [Firefox](APPLICATIONS.md#firefox) · [LibreOffice and OpenOffice](office/README.md) · [Login screens](docs/INSTALL.md#login-screen)

## Contributing

Read the [contribution guide](CONTRIBUTING.md) to report bugs, request icons or submit a pull request. For visual changes, include Light and Dark examples at the same scale with private details removed.

[Testing and asset generation](docs/TESTS.md) · [Standalone launcher](tools/release/README.md) · [Open issues](https://github.com/minibota/benext-kde/issues)

## License

- **Software and configuration** use the [GNU General Public License v3 or later](LICENSES/GPL-3.0-or-later.txt).
- **Original artwork and documentation** use [Creative Commons Attribution-ShareAlike 4.0 International](LICENSES/CC-BY-SA-4.0.txt).

See the [license guide](LICENSE.md) for mixed packages, [REUSE.toml](REUSE.toml) for file-level terms and [attributions](ATTRIBUTIONS.md) for credits, trademarks and a sample attribution.
