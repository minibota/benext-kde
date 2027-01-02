# Install BeNext KDE from source

The [standalone launcher](../tools/release/README.md#use-the-launcher) bundles the source and handles the default installation. For the simplest setup, download [BeNext.pyz](https://github.com/minibota/benext-kde/releases/latest/download/BeNext.pyz) and run `python3 BeNext.pyz` in Konsole for either a first installation or an upgrade. Use the source commands below for individual components.

The source installer includes Light and Dark. Light is the default with `--apply`. Run the commands from the repository root in a Plasma session.

**Run Python as your regular user.** By default, a full installation builds the KWin decoration and Qt widget style in a temporary directory. It calls `sudo` to install those two plugins and any requested system-wide login assets. Your personal themes, widgets and application resources go under `$XDG_DATA_HOME`, usually `~/.local/share`.

To keep your current layout, choose individual components on [KDE Store](https://store.kde.org/u/minibota1) or use the [standalone downloads and setup guide](../tools/store/README.md). To install the full desktop without compiling on a fresh Debian 13 or Fedora 44 x86-64 system, [install the matching native package](../tools/native/README.md) before running the launcher. With a matching package, the launcher checks runtime dependencies and fonts and skips the compiler and build tools.

## Requirements

The full build targets Plasma 6.3 or later with KDecoration3, Qt 6.7 or later, KF6 CoreAddons, CMake 3.22 or later, Extra CMake Modules and a C++20 compiler. The full installation requires a writable `/usr`. Keep Breeze installed for fallback icons and Qt controls. The panel installer needs `gdbus`, and Pulse needs the KSysGuard sensor module and KSystemStats. Install Plasma System Monitor for the Monitor button. The title tab audio control uses `pactl` with PulseAudio or the PipeWire PulseAudio server. The decoration uses Qt DBus for local activity signals.

### Fedora KDE

```sh
sudo dnf install gcc-c++ cmake make extra-cmake-modules qt6-qtbase-devel kf6-kcoreaddons-devel kdecoration-devel libksysguard ksystemstats glib2 pulseaudio-utils plasma-systemmonitor
```

### Debian and Ubuntu

Use a release with a compatible Plasma stack, such as Debian 13 or Kubuntu 26.04. On Ubuntu, KDE packages may require the Universe repository. The following command assumes you are already running Plasma.

```sh
sudo apt-get install build-essential cmake extra-cmake-modules qt6-base-dev libkf6coreaddons-dev libkdecorations3-dev qml6-module-org-kde-ksysguard ksystemstats libglib2.0-bin pulseaudio-utils plasma-systemmonitor
```

### Other distributions

Install equivalent packages with your distribution's package manager. Check the Plasma and Qt versions, KDecoration3 headers and Qt plugin paths. BeNext accepts the standard Qt 6 plugin directories under `/usr/lib`, `/usr/lib64` and Debian-style multiarch directories.

## First installation

Preview the operation, then activate Light.

```sh
python3 install.py --dry-run --apply
python3 install.py --apply
```

Activation includes the [bottom panel](PANELS.md#install) and Pulse on the desktop. It installs the optional [BeNext Arrange](ARRANGE.md) KWin script disabled. Enable it in System Settings if you want keyboard tiling and Focus mode.

Reopen Qt applications to load the new menu style. Sign out and back in if icons, cursors or widgets have not refreshed.

### User-only installation

If you want to try the themes without installing system plugins, or your OS manages a read-only `/usr`, use the user-only mode.

```sh
python3 install.py --skip-plugins --apply
```

This keeps the current window decoration and application style. Switch variants with `--switch` because both Global Theme presets in System Settings refer to the native plugins. The yellow KWin title tabs and Qt menu style require those plugins.

## Optional fonts

`install.py` keeps your current fonts by default. To use **Noto Sans** for the interface and **Noto Sans Mono** for fixed-width text, first install both families and Fontconfig. On Fedora KDE, run the following command.

```sh
sudo dnf install google-noto-sans-vf-fonts google-noto-sans-mono-vf-fonts fontconfig
```

On Debian and Ubuntu, install the corresponding font packages.

```sh
sudo apt-get install fonts-noto-core fonts-noto-mono fontconfig
```

Choose one command based on what you want to update.

| Goal | Command |
| --- | --- |
| Set the fonts only | `python3 install.py --fonts` |
| Install and activate Light with Noto | `python3 install.py --apply --fonts` |
| Restore only the previous fonts | `python3 install.py --restore-fonts` |
| Refresh GTK window controls, Plasma labels and the bottom clock | `python3 install.py --refresh-ui` |
| Restore the previous Plasma and clock fonts | `python3 install.py --restore-panel-fonts` |

The installer saves your previous desktop fonts in `$XDG_STATE_HOME/beryllium/fonts.json`, usually `~/.local/state/beryllium/fonts.json`. Restart applications to pick up font changes. The separate [Plasma and clock update](PANELS.md#task-labels-and-clock) requires Noto Sans and keeps its own backup.

## Installer options

Run `python3 install.py --help` for the complete list. A dry run checks local file conflicts and shows the planned actions. It cannot confirm live panel compatibility.

| Goal | Command |
| --- | --- |
| Update an installed desktop in place | `python3 install.py --update` |
| Install both variants without activating either | `python3 install.py` |
| Start in Dark with the current wallpaper | `python3 install.py Dark --apply --keep-wallpaper` |
| Switch without rebuilding | `python3 install.py --switch Light` or `python3 install.py --switch Dark` |
| Switch while keeping the current wallpaper | `python3 install.py --switch Dark --keep-wallpaper` |
| Set up the [bottom panel and Pulse](PANELS.md) only | `python3 install.py --layout` |
| Refresh installed Plasma styles and widgets in place | `python3 install.py --refresh-panels` |
| Undo only the installer's panel changes | `python3 install.py --restore-layout` |
| Check [launcher icon coverage](ICONS.md#missing-icons) | `python3 install.py --audit-icons` |
| Install or update both icon themes only | `python3 install.py --icons-only` |
| Install [office resources](../office/README.md) and activate matching LibreOffice colors and icons | `python3 install.py --office` |
| Apply a specific variant to LibreOffice only | `python3 install.py --office Dark` or `python3 install.py --office Light` |
| Restore the previous LibreOffice appearance | `python3 install.py --restore-office` |
| Install login assets only for the detected manager | `python3 install.py --login-only auto` |
| Install the desktop and both sets of login assets | `python3 install.py --apply --login both` |
| Restore all saved preferences, including panels, fonts and LibreOffice | `python3 install.py --restore` |

A full installation copies both widgets, the layout template, the [application themes](../APPLICATIONS.md) and the office files. Activation includes the panel. Add `--office` to configure LibreOffice. Close LibreOffice before using `--office`. The following commands combine these steps with Light and the detected display manager’s assets.

```sh
python3 install.py --dry-run --apply --office --login auto
python3 install.py --apply --office --login auto
```

The installer applies the appearance before setting up the panel. See [panel compatibility](PANELS.md#existing-panels) for layout requirements. After LibreOffice setup, source installations with a saved LibreOffice backup also synchronize on `--switch`. The launcher requests synchronization on every switch.

## Upgrading

If you installed the optional **benext-native** RPM or DEB, update it to the same version as the launcher first. The installer checks the package marker and both plugin files before updating desktop assets. It leaves package-managed libraries alone, even with `--replace-plugins`. If you used only the launcher, keep using it on its own.

Use an updated checkout and close LibreOffice. The [launcher](../tools/release/README.md#update-from-a-previous-release) detects installed desktops automatically. The source installer requires an explicit update request.

```sh
python3 install.py --update --dry-run
python3 install.py --update
```

The updater uses installed Plasma package IDs and versions. It refuses to downgrade or apply fresh settings when it cannot identify an incomplete installation. It installs missing assets, replaces recognized originals using [previous.json](../beryllium/previous.json) and keeps locally edited or linked files. The update keeps the active application style, color scheme and wallpaper. It migrates the former BeNext layout to the [single bottom panel](PANELS.md#existing-panels) and records which components it owns. Subsequent updates keep your layout edits.

New native builds record the plugin source and binary hashes under `$XDG_STATE_HOME/beryllium/native.json`. Updates rebuild the pair when their source changes, then check both installed binaries before replacing either. Keep the build dependencies installed. If a 0.x installation saved both the KWin and widget style settings, the updater checks for the BeNext plugin identifiers and saves a copy of the old libraries in `$XDG_STATE_HOME/beryllium/legacy-plugins/` before replacement. The default state directory is `~/.local/state`. A 0.x custom build carrying those same identifiers can be replaced during this first migration. Builds with a conflicting recorded hash stop the native update. User-only installations keep their existing system plugins.

If the installer cannot identify your previous installation, inspect the paths and back up custom builds. To replace them explicitly and establish a record, use the commands below. These also refresh user assets and leave appearance settings in place. The explicit installation stops on a user file conflict.

```sh
python3 install.py --dry-run --replace-plugins
python3 install.py --replace-plugins
```

Sign out and back in to reload Plasma. The global themes appear as **BeNext Light** and **BeNext Dark**. Package IDs, plugin names and backup paths retain `beryllium` for compatibility.

## Login screen

The login screen belongs to the system display manager. Fedora KDE installations may use [Plasma Login Manager or SDDM](https://fedoraproject.org/wiki/Changes/PlasmaLoginManager), even on the same Fedora release. Check the configured manager before choosing a theme.

```sh
readlink -f /etc/systemd/system/display-manager.service
```

| Service | What BeNext provides | Where to select it in System Settings |
| --- | --- | --- |
| `plasmalogin.service` | Two Folds wallpapers for KDE's sign-in form | Search for **Login Screen** and open **Configure Appearance…** |
| `sddm.service` | Two Qt 6 sign-in themes with their own form and background | Search for **Login Screen (SDDM)** |

### Install only the login assets

With [BeNext.pyz](https://github.com/minibota/benext-kde/releases/latest/download/BeNext.pyz), preview the file list and then install the assets for the detected manager.

```sh
python3 BeNext.pyz --login auto --dry-run
python3 BeNext.pyz --login auto
```

From a source checkout, use `--login-only` for the same operation.

```sh
python3 install.py --login-only auto --dry-run
python3 install.py --login-only auto
```

Both commands accept `sddm`, `plasmalogin` or `both` in place of `auto`. An unrecognized manager skips automatic installation. To include login assets in a full source installation, use `python3 install.py --apply --login auto`.

In-place updates also check for missing assets for the detected manager. Only missing assets require `sudo` and a writable `/usr`. The installer leaves the service, authentication settings, default session and automatic login unchanged. Select the theme or background separately and click **Apply**. This affects all accounts. Switching your desktop between Light and Dark leaves the sign-in screen unchanged.

### SDDM

The Qt 6 greeter provides username and password fields, a Caps Lock warning, session and keyboard selectors, and the power actions offered by the system. If your account uses additional authentication prompts, verify compatibility before switching.

| Light | Dark |
| --- | --- |
| ![Light SDDM preview](sddm-Light.png) | ![Dark SDDM preview](sddm-Dark.png) |

If your distribution ships `sddm-greeter-qt6`, preview the installed theme with sample input. Replace `BerylliumLight` with `BerylliumDark` to try Dark.

```sh
sddm-greeter-qt6 --test-mode --theme /usr/share/sddm/themes/BerylliumLight
```

Then select **BeNext Light** or **BeNext Dark** in the SDDM section of System Settings.

### Plasma Login Manager and screen locking

Open **Login Screen → Configure Appearance…**. Set **Wallpaper type** to **Image** and choose **BeNext Light · Folds** or **BeNext Dark · Folds**. The [login wallpaper guide](../plasmalogin/README.md) lists the exact JPEG paths if the images are missing from the gallery. Screen locking is independent. Choose the same background in your own lock screen settings if desired.

## Restore previous settings

Use `--apply` for the first activation so the installer can save your previous settings. The files live in `$XDG_STATE_HOME/beryllium/`, usually `~/.local/state/beryllium/`.

| File | Saved state |
| --- | --- |
| `appearance.json` | Previous values of the settings changed by the installer. Color recovery uses the scheme name and falls back to Breeze Light if none was set. |
| `wallpapers.json` | Previous image paths for each desktop reported by Plasma. Slideshows and other wallpaper plugins stay in place. |
| `panels.json` | Identifiers and ownership information for [undoing the panel installation](PANELS.md#restore-the-layout). |
| `libreoffice.json` | Original LibreOffice appearance settings. Close LibreOffice before using `--restore-office` or `--restore`. |
| `fonts.json` | Font preferences saved when you opted into [Noto](#optional-fonts). Use `--restore-fonts` to restore them separately. |
| `native.json` | Fingerprints of managed native builds. This record never specifies a system destination. |
| `panel-fonts.json` | Plasma Shell and primary bottom clock settings saved before managed changes. Use `--restore-panel-fonts` to restore them separately. |

```sh
python3 install.py --restore
```

This removes managed panel additions and restores the saved appearance, wallpapers, LibreOffice settings and fonts. It does not recreate retired BeNext 0.x panels. If a display is disconnected, reconnect it and repeat the command to restore its pending backgrounds. Installed assets remain available. Undo manual changes to login, lock screen and application profiles in their respective settings.

### Recovery from a text console

If you need to switch back to Breeze before starting a new session, run these commands under your own account.

```sh
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
```

Before removing native plugins, switch away from them, check whether other users depend on them, and sign out. For a DEB or RPM, [remove the package through APT or DNF](../tools/native/README.md#update-or-remove). For a local build, remove only `org.minibota.beryllium.so` and `berylliumstyle.so` at the paths printed by the installer. Select a different login theme or wallpaper before removing system-wide login assets.
