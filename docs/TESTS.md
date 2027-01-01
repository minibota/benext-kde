# Testing BeNext KDE

The repository includes the generated assets. Only run the [generators](#regenerate-assets) when editing those assets. Run the tests from the repository root.

The [BeNext installer check](../.github/workflows/installer.yml) runs on pull requests targeting `main` and pushes to `main`. It runs the Python suites, packages the tested revision, verifies the checksum and previews both first installation and update in an isolated profile. Platform-specific tests can skip missing dependencies.

On Debian 13, a second job builds the native plugins, tests them with a private D-Bus session and checks playback controls with two silent streams. It also renders the Light and Dark frames and controls with KSvg at several scales and builds the [preview tool](../tools/preview/README.md). Live desktop tests remain separate.

The [distribution jobs](../.github/workflows/packages.yml) build RPM and DEB files in disposable Fedora 44 and Debian 13 containers. They verify conflict handling, installation, detection, reinstallation and removal. A separate job installs and removes the Plasma and KWin packages in a temporary profile and compares two builds of all ten standalone downloads. The pull request then assembles the installer, packages and both checksum manifests without publishing. The [project website](../site/README.md) is staged separately.

## Dependencies

Start with the [build packages for your distribution](INSTALL.md#requirements). Debian and Ubuntu also need `qt6-qpa-plugins` for offscreen rendering.

- Frame tests require KF6 Config, KSvg, Qt QML development files and the Qt SVG plugin. On Debian 13, install `libkf6config-dev libkf6svg-dev qt6-declarative-dev qt6-svg-plugins`. Node.js enables the JavaScript panel cases in the Python suite.
- Install GTK 3 and PyGObject for the symbolic window button rendering tests. The launcher tests require Python 3.11 or later, Git and Bash.
- QML tests use Qt 6 Quick, Controls Basic, Layouts and QtTest. Plasma tests also use Plasma Components 3, Kirigami and KSvg.
- Put Qt 6's `qmltestrunner` on your path or set `QMLTESTRUNNER` to its absolute path. Install the [Pulse sensor dependencies](PULSE.md#requirements) to use `--sensors`.

## Run the suites

```sh
python3 -B -m unittest discover -s tests -v
python3 -B tools/release/test_launch.py -v
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
cmake -S tests/frames -B build-frames
cmake --build build-frames
ctest --test-dir build-frames --output-on-failure
cmake -S tools/icons -B build-icons
cmake --build build-icons
ctest --test-dir build-icons --output-on-failure
sh tests/volume/run.sh
sh tests/pulse/run.sh --sensors
```

Run the remaining QML tests in their own output directory to keep the generated images together.

```sh
repo="$PWD"
mkdir -p build-qml
(
    cd build-qml
    export QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software
    "${QMLTESTRUNNER:-qmltestrunner}" -input "$repo/tests/workspaces"
    "${QMLTESTRUNNER:-qmltestrunner}" -input "$repo/tests/sddm"
    "${QMLTESTRUNNER:-qmltestrunner}" -input "$repo/tests/splash"
)
```

## What the tests cover

### Installer and launcher

- **Launcher** tests check first installation and update routing, DNF and APT package selection, invalid combinations, archive integrity and reproducible builds from a detached checkout. Follow [Build from a commit](../tools/release/README.md#build-from-a-commit) to test the release artifact.
- **Updates** cover installation detection, downgrade refusal, custom files and links, native plugin fingerprints, Plasma and clock font backups, repeat runs and restoration. Login checks exercise both display managers without installing system files.
- **LibreOffice** tests use temporary profiles and simulated extension registration. They cover version-specific preferences, upgrades, locked profiles, disabled extensions and restoration. Use a disposable account for live application checks.

### Native plugins and Plasma controls

- **Decoration** renders `build/preview.png` at several widths and scales from 100% to 200%. When the private KDecoration3 API is available, the test also loads the plugin through KPluginFactory with a simulated compositor.
- **Activity** uses `dbus-run-session` with simulated Konsole objects and synthetic audio streams. It checks foreground activity, exit status, attention and Focus mode. The default test skips the audio server. On a system with PulseAudio and its command-line tools, run `sh tests/playback.sh "$PWD/build/activity-test"` as a regular user to verify two independent playback streams, mute, unmute and teardown on a private null sink.
- **Arrange** uses Node.js to test shortcut dispatch, geometry, desktop and output selection, window exclusions and restore behavior.
- **KSvg** produces `build-frames/preview.png`. It checks 430 frame combinations across five scales, including odd widths, gaps between buttons, the active underline, attention light and transparent progress overlay. The `hint-stretch-borders` hint prevents a one-pixel repeat outside the border at fractional scales.
- **Menus and Dolphin** load the Qt plugin and check selection, keyboard navigation and toolbar states in both text directions. The Dolphin test covers both palettes.
- **Controls** cover 330 frames and 80 slider elements. The mixer test uses two independent Plasma Components 3 sliders with simulated levels, testing keyboard and mouse input, limits and disabled states.
- **Panels** use a simulated Plasma scripting API. QML tests supply virtual desktops, attention requests and sensor readings. The optional sensor test loads the installed module and tolerates missing readings.

### Icons

GTK 3 tests render the four symbolic window buttons in both variants at 16, 20, 24 and 32 px. They check the foreground color and transparent areas after GTK recolors the SVGs.

The Qt lookup test isolates both theme directories. It renders all 3,009 names at ten sizes from 16 to 256 px in each variant, totaling 60,180 renders. Each lookup must resolve by exact name, return the requested size, include visible pixels and belong to one family.

The `tray-icons` test compares Qt lookups with direct SVG renders for 969 names at 16, 22 and 24 px in each theme. It writes `build-icons/tray-preview.png` and checks dimensions and antialiasing on 30 examples at 125%, 150% and 200%. Inspect the sheet for legibility.

The settings inventory uses Debian's Plasma 6.3 categories and modules. Network and power fixtures reflect Plasma NM, BlueDevil and `WorkspaceComponents.BatteryIcon`. Battery tests use sample data.

The installer suite checks that `--icons-only` skips compilation, limits changes to the two icon sets and leaves a second run unchanged. Audit cases cover generated IDs, fixed paths, user overrides and hidden launchers. To review the [gallery](ICONS.md), search by alias, change size and palette, and compare the downloaded SVG with the displayed icon.

## Live session checklist

Use a disposable account in a Plasma session. Offscreen tests cover rendering and simulated input. Live authentication, KWin behavior, session services and application integrations require separate checks.

1. Run `python3 install.py --dry-run --apply --login auto`. Check the detected display manager and native plugin paths. Install with `python3 install.py --apply` in the test account and verify that repeating `python3 install.py --layout` preserves the layout.
2. Switch Light → Dark → Light. Test Shift-drag, Shift-double-click, ordinary moves, button presses, compact maximized frames and fractional scales. Enable [BeNext Arrange](ARRANGE.md), test every shortcut and restore original positions.
3. Switch and create desktops, trigger a window attention request and check unread counts where supported. Compare Pulse readings with KSystemStats. Play audio in two applications and mute one from its tab. Check the mixer, focus toggle and Konsole loop. Try `python3 BeNext.pyz --run sleep 6` and a failing command.
4. Verify the [login screen](INSTALL.md#login-screen) in use. For SDDM, start in test mode with sample data and verify the keyboard layout and session list.
5. Check [Dolphin](../APPLICATIONS.md#dolphin) emblems for clean, staged, modified and untracked files in a temporary Git repository. Verify sync status with a supported provider.
6. Run `python3 install.py --refresh-ui`. Reopen Firefox and check the window buttons in both variants. Inspect task labels and clock size after signing back in. Adjust the clock manually, repeat the update and verify the preference survives. Test `--restore-panel-fonts`.
7. With LibreOffice closed, run `python3 install.py --office Light`. Open Writer to verify the theme and toolbar icons. Close it and repeat with Dark, then test `--restore-office`. Check [manual imports for Apache OpenOffice](../office/README.md#apache-openoffice-4) separately.
8. Run `python3 install.py --restore`. Verify settings and wallpapers on each display. A [reused bottom panel](PANELS.md#restore-the-layout) should retain its settings.

## Regenerate assets

| Command | Output and dependencies |
| --- | --- |
| `python3 tools/icons/generate.py` | Applications, settings, actions, devices, file types, emblems and folders |
| `python3 tools/status/generate.py` | Compact and regular tray, network, power and launcher SVGs |
| `python3 tools/icons/catalog.py icons.html` | Offline icon gallery using the Python standard library |
| `python3 tools/office/generate.py` | Office extension, palettes and PNG sets using `rsvg-convert` |
| `python3 tools/cursors/build.py --preview docs/cursors-preview.png` | Cursor theme and preview using `rsvg-convert` and `xcursorgen` |
| `python3 tools/plasma/generate.py` | Plasma style, global themes and wallpaper metadata using ImageMagick's `convert` for splash images |

Follow the [preview guide](../tools/preview/README.md) to render the desktop compositions. Each global theme ships `preview.png`, `fullscreenpreview.jpg` and `splash.png` under `contents/previews/`.
