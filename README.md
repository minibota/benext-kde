<div align="center">
  <img src="docs/benext.svg" width="72" height="72" alt="">
  <h1>BeNext KDE</h1>
  <p><strong>A BeOS-inspired desktop for KDE Plasma 6.</strong><br>
  Yellow window tabs, blue folders and two panels that keep your work in view.</p>

  <a href="#install-on-fedora-kde"><img alt="KDE Plasma 6.3 or later" src="https://img.shields.io/badge/KDE_Plasma-6.3%2B-1769bc?logo=kde&amp;logoColor=white"></a>
  <a href="CMakeLists.txt"><img alt="Qt 6.7 or later" src="https://img.shields.io/badge/Qt-6.7%2B-287647?logo=qt&amp;logoColor=white"></a>
  <a href="#the-icon-collection"><img alt="945 icon designs" src="https://img.shields.io/badge/icon_designs-945-ffcd36?labelColor=263444"></a>
  <a href="https://github.com/minibota/benext-kde/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/minibota/benext-kde?color=1769bc"></a>

  <p><a href="#install-on-fedora-kde">Install</a> · <a href="#set-up-the-panels">Panels</a> · <a href="#the-icon-collection">Icons</a> · <a href="#switch-or-restore">Switch or restore</a></p>
</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="plasma/look-and-feel/org.minibota.beryllium.dark/contents/previews/preview.png">
  <img alt="BeNext desktop with Dolphin, Konsole, workspace tabs and an expanded Pulse monitor" src="plasma/look-and-feel/org.minibota.beryllium.light/contents/previews/preview.png" width="100%">
</picture>

[View Light](plasma/look-and-feel/org.minibota.beryllium.light/contents/previews/preview.png) · [View Dark](plasma/look-and-feel/org.minibota.beryllium.dark/contents/previews/preview.png) · [Window details](docs/preview.png)

The active window gets a short yellow title tab. The same yellow marks your current workspace and active task. A red dot tells you when a window on another desktop needs attention.

**Light and Dark install together.** Both include a C++ KWin decoration, a Qt 6 widget style, Plasma and Dolphin artwork, cursors, wallpapers, and matching themes for Konsole, Firefox and Chromium browsers. Light is the default.

The previews are rendered with Qt and Plasma components using sample data. KWin controls window placement. You can arrange windows freely or use your own tiling setup.

## Install on Fedora KDE

Use a regular Fedora KDE session with a writable system partition. The native plugins require KDecoration3, Qt 6 and a C++20 compiler.

```sh
sudo dnf install git gcc-c++ cmake make extra-cmake-modules qt6-qtbase-devel kf6-kcoreaddons-devel kdecoration-devel libksysguard ksystemstats glib2
git clone https://github.com/minibota/benext-kde.git
cd benext-kde
python3 install.py --dry-run --apply
python3 install.py --apply
```

Run the installer as your regular user. It requests elevated privileges for the native plugins. To keep your current decoration and widget style, use `python3 install.py --skip-plugins --apply`. Both commands preserve your panel layout.

## Set up the panels

| Top panel | Bottom panel |
| --- | --- |
| **Workspaces** shows numbered or named virtual desktops. **Pulse** tracks CPU, memory and disk space, with temperature and storage activity in the expanded view. | **Kickoff**, open windows, the system tray and a clock. Attention indicators, unread counts and audio controls depend on the application and task manager. |

```sh
python3 install.py --layout
```

This creates both panels on the primary display or keeps a compatible bottom panel and adds the top one. If the top edge is occupied, the installer stops before changing your panels. You can place Workspaces and Pulse yourself in Plasma’s **Edit Mode → Add Widgets**.

## The icon collection

![Light and Dark application, action, device and file icons](docs/apps-preview.png)

Each variant covers **3,009 icon names** across 945 designs. Aliases cover common package names and Flatpak IDs. Breeze and hicolor fill gaps. Run `python3 install.py --audit-icons` to see which of your installed applications still use fallbacks.

[System tray](docs/tray-preview.png) · [Cursors](docs/cursors-preview.png) · [Office](docs/office-preview.png) · [SDDM Light](docs/sddm-Light.png) · [SDDM Dark](docs/sddm-Dark.png)

## Switch or restore

| Action | Command |
| --- | --- |
| Switch to Dark | `python3 install.py --switch Dark` |
| Return to Light | `python3 install.py --switch Light` |
| Undo the panel setup | `python3 install.py --restore-layout` |
| Restore the saved desktop preferences and panels | `python3 install.py --restore` |

The installer keeps backups under `$XDG_STATE_HOME/beryllium`, usually `~/.local/state/beryllium`. BeNext retains the original Beryllium package IDs so earlier installations and backups continue to work.

## Contributing

Run `python3 -B -m unittest discover -s tests -v` before submitting a change. Install Node.js to include the panel scripting tests. For visual changes, include Light and Dark examples with the Plasma version, display scale and panel height. Use sample data and remove personal information from screenshots and logs.
