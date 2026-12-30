# Install BeNext KDE

BeNext KDE 0.8.2 includes Light and Dark. Light is the default when you use `--apply`. Run the commands from the repository root in your Plasma session.

**Already using BeNext panels?** [Refresh them in place](PANELS.md#refresh-installed-panels) with `python3 install.py --refresh-panels`. Add `--fonts` if you also want the [Noto fonts](#optional-fonts).

**Run Python as your regular user.** A full installation builds the KWin decoration and Qt widget style in a temporary directory. It calls `sudo` to install those two plugins and any requested system-wide login assets. Your personal themes, widgets and application resources go under `$XDG_DATA_HOME`, usually `~/.local/share`.

## Fedora KDE

The full build targets Plasma 6.3 or later with KDecoration3, Qt 6.7 or later, KF6 CoreAddons, CMake 3.22 or later, Extra CMake Modules and a C++20 compiler. The commands below assume a conventional RPM installation with a writable `/usr`. Keep Breeze installed for fallback icons and Qt controls. The panel installer needs `gdbus`, and Pulse needs the KSysGuard sensor module and KSystemStats.

```sh
sudo dnf install gcc-c++ cmake make extra-cmake-modules qt6-qtbase-devel kf6-kcoreaddons-devel kdecoration-devel libksysguard ksystemstats glib2
```

Preview the operation, then activate Light.

```sh
python3 install.py --dry-run --apply
python3 install.py --apply
```

This keeps your current panel layout. If the top edge of your primary display is free, try the [two-panel layout](PANELS.md#existing-panels) separately. You can check the appearance first and retry the layout without rebuilding.

```sh
python3 install.py --layout
```

If you already have both a top and a bottom panel on the primary display, use [`python3 install.py --layout --merge-panels`](PANELS.md#keep-both-panels) instead. It adds missing BeNext widgets to the top panel and leaves the bottom panel untouched.

Reopen Qt applications to load the new menu style. Sign out and back in if icons, cursors or widgets have not refreshed.

### User-only installation

If you want to try the themes without installing system plugins, or your OS manages a read-only `/usr`, use the user-only mode.

```sh
python3 install.py --skip-plugins --apply
```

This keeps the current window decoration and application style. Switch variants with `--switch` because both Global Theme presets in System Settings refer to the native plugins. The yellow KWin title tabs and Qt menu style require the full build.

## Optional fonts

BeNext keeps your current fonts by default. To use **Noto Sans** for the interface and **Noto Sans Mono** for fixed-width text, first install both families and Fontconfig. On Fedora KDE, run the following command.

```sh
sudo dnf install google-noto-sans-vf-fonts google-noto-sans-mono-vf-fonts fontconfig
```

Choose one command based on what you want to update.

| Goal | Command |
| --- | --- |
| Set the fonts only | `python3 install.py --fonts` |
| Install and activate Light with Noto | `python3 install.py --apply --fonts` |
| Refresh installed panels and set the fonts | `python3 install.py --refresh-panels --fonts` |
| Restore only the previous fonts | `python3 install.py --restore-fonts` |

The installer saves your previous font settings in `$XDG_STATE_HOME/beryllium/fonts.json`, usually `~/.local/state/beryllium/fonts.json`. Restart applications to pick up font changes. After a panel refresh, sign out and back in to reload Plasma.

## Installer options

Run `python3 install.py --help` for the complete list. A dry run checks local file conflicts and shows the planned actions. It cannot confirm live panel compatibility.

| Goal | Command |
| --- | --- |
| Install both variants without activating either | `python3 install.py` |
| Start in Dark with the current wallpaper | `python3 install.py Dark --apply --keep-wallpaper` |
| Switch without rebuilding | `python3 install.py --switch Light` or `python3 install.py --switch Dark` |
| Switch while keeping the current wallpaper | `python3 install.py --switch Dark --keep-wallpaper` |
| Install and apply the [panels](PANELS.md) only | `python3 install.py --layout` |
| Add missing widgets to an [existing pair of panels](PANELS.md#keep-both-panels) | `python3 install.py --layout --merge-panels` |
| [Refresh installed BeNext panels](PANELS.md#refresh-installed-panels) and keep the current fonts | `python3 install.py --refresh-panels` |
| Undo only the installer's panel changes | `python3 install.py --restore-layout` |
| Check [launcher icon coverage](ICONS.md#missing-icons) | `python3 install.py --audit-icons` |
| Install or update both icon themes only | `python3 install.py --icons-only` |
| Install [office resources](../office/README.md) and try to register the LibreOffice extension | `python3 install.py --office` |
| Install the desktop and both sets of login assets | `python3 install.py --apply --login both` |
| Restore saved desktop preferences, panels and fonts | `python3 install.py --restore` |

A full installation copies both widgets, the layout template, the [application themes](../APPLICATIONS.md) and the office files. Applying the layout and registering the office extension are optional. Close LibreOffice before using `--office`. The following commands combine these steps with Light and the detected display manager’s assets.

```sh
python3 install.py --dry-run --apply --layout --office --login auto
python3 install.py --apply --layout --office --login auto
```

The installer applies the appearance before the panels. If the panel step fails, check [panel compatibility](PANELS.md#existing-panels) and retry just the layout command that fits your desktop.

## Upgrading

BeNext KDE is the new name for Beryllium KDE. Existing package IDs, backup locations, plugin names and paths still contain `beryllium`. Some selectors show those technical names. The global themes appear as **BeNext Light** and **BeNext Dark**.

- **From 0.8.x**, use `python3 install.py --refresh-panels` to [update panel styling and widgets](PANELS.md#refresh-installed-panels) in place. Sign out and back in to reload the widgets.
- **From 0.7.0**, if you activated the old panel through the installer, run `python3 install.py --restore-layout` from the new checkout before applying the new layout. Manage manually created panels in Plasma's Edit Mode.
- **For icon updates alone**, `python3 install.py --icons-only` preserves your active variant, cursors and other desktop settings.

For a full upgrade, review the plugin paths in a dry run. If you want to replace the existing BeNext binaries, run the second command. Substitute `Dark` for `Light` to activate Dark.

```sh
python3 install.py Light --dry-run --apply --replace-plugins
python3 install.py Light --apply --replace-plugins
```

The installer reuses identical files and updates known previous versions of user assets using the hashes in [previous.json](../beryllium/previous.json). If it encounters a customized file or an unexpected symbolic link, it stops. Back up your changes and inspect the reported path before retrying. System login assets have a separate check that refuses to overwrite different files. Omit `--login` to update the desktop independently. The older flags `--skip-decoration` and `--replace-decoration` remain aliases for `--skip-plugins` and `--replace-plugins`.

## Login screen

The optional `--login auto` flag checks the target of `/etc/systemd/system/display-manager.service`. An unrecognized manager skips that step. You can also specify `--login sddm`, `--login plasmalogin` or `--login both`. The installer leaves the service, authentication settings, default session and automatic login unchanged. You choose the appearance in System Settings.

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

Plasma Login Manager keeps the KDE form. Select a **BeNext Light · Folds** or **BeNext Dark · Folds** image in the [login wallpaper settings](../plasmalogin/README.md). Screen locking is independent. Choose the same background in your own lock screen settings if desired.

## Restore previous settings

Use `--apply` for the first activation so the installer can save your previous settings. The files live in `$XDG_STATE_HOME/beryllium/`, usually `~/.local/state/beryllium/`.

| File | Saved state |
| --- | --- |
| `appearance.json` | Previous values of the settings changed by the installer. Color recovery uses the scheme name and falls back to Breeze Light if none was set. |
| `wallpapers.json` | Previous image paths for each desktop reported by Plasma. Slideshows and other wallpaper plugins stay in place. |
| `panels.json` | Identifiers and ownership information for [undoing the panel installation](PANELS.md#restore-the-layout). |
| `fonts.json` | Font preferences saved when you opted into [Noto](#optional-fonts). Use `--restore-fonts` to restore them separately. |

```sh
python3 install.py --restore
```

This restores the saved panel layout, appearance, wallpapers and font preferences. If a display is disconnected, reconnect it and repeat the command to restore its pending backgrounds. Installed assets remain available. Undo manual changes to login, lock screen and application profiles in their respective settings.

### Recovery from a text console

If you need to switch back to Breeze before starting a new session, run these commands under your own account.

```sh
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
```

Before removing native plugins, switch away from them, check whether other users depend on them, and sign out. Remove only `org.minibota.beryllium.so` and `berylliumstyle.so` at the paths printed by the installer. Select a different login theme or wallpaper before removing system-wide login assets.
