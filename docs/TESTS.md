# Testing BeNext KDE

The repository includes the generated assets. Only run the [generators](#regenerate-assets) when editing those assets. Run the tests from the repository root.

## Dependencies

Start with the [Fedora KDE build packages](INSTALL.md#fedora-kde). On Debian 13, the native plugins require `build-essential cmake extra-cmake-modules qt6-base-dev qt6-qpa-plugins libkf6coreaddons-dev libkdecorations3-dev`.

- Add KF6 Config and KSvg development packages for frame tests. Node.js enables the JavaScript panel cases in the Python suite.
- QML tests use Qt 6 Quick, Controls Basic, Layouts and QtTest. Plasma tests also use Plasma Components 3, Kirigami and KSvg.
- Put Qt 6's `qmltestrunner` on your path or set `QMLTESTRUNNER` to its absolute path. Install the [Pulse sensor dependencies](PULSE.md#requirements) to use `--sensors`.

## Run the suites

```sh
python3 -B -m unittest discover -s tests -v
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

### Native plugins and Plasma controls

- **Decoration** renders `build/preview.png` at several widths and scales from 100% to 200%. When the private KDecoration3 API is available, the test also loads the plugin through KPluginFactory with a simulated compositor.
- **KSvg** produces `build-frames/preview.png`. It checks 430 frame combinations across five scales and 720 additional edge cases. The `hint-stretch-borders` hint prevents a one-pixel repeat outside the border at fractional scales.
- **Menus and Dolphin** load the Qt plugin and check selection, keyboard navigation and toolbar states in both text directions. The Dolphin test covers both palettes.
- **Controls** cover 330 frames and 80 slider elements. The mixer test uses two independent Plasma Components 3 sliders with simulated levels, testing keyboard and mouse input, limits and disabled states.
- **Panels** use a simulated Plasma scripting API. QML tests supply virtual desktops, attention requests and sensor readings. The optional sensor test loads the installed module and tolerates missing readings.

### Icons

The Qt lookup test isolates both theme directories. It renders all 3,009 names at ten sizes from 16 to 256 px in each variant, totaling 60,180 renders. Each lookup must resolve by exact name, return the requested size, include visible pixels and belong to one family.

The `tray-icons` test compares Qt lookups with direct SVG renders for 969 names at 16, 22 and 24 px in each theme. It writes `build-icons/tray-preview.png` and checks dimensions and antialiasing on 30 examples at 125%, 150% and 200%. Inspect the sheet for legibility.

The settings inventory uses Debian's Plasma 6.3 categories and modules. Network and power fixtures reflect Plasma NM, BlueDevil and `WorkspaceComponents.BatteryIcon`. Battery tests use sample data.

The installer suite checks that `--icons-only` skips compilation, limits changes to the two icon sets and leaves a second run unchanged. Audit cases cover generated IDs, fixed paths, user overrides and hidden launchers. To review the [gallery](ICONS.md), search by alias, change size and palette, and compare the downloaded SVG with the displayed icon.

## Previous validation and limits

Earlier checks used temporary profiles and redirected system paths. They document the scope of previous checks, not a certification of every release or distribution.

- **Installer** checks covered upgrades from 0.3.0 through 0.7.0, switching to Dark and back to Light, and restoring Breeze. The 0.8.1 rename was checked against 0.8.0 with `--skip-plugins` and a repeat installation. Package IDs and installation paths remained stable.
- **Desktop** checks loaded the notification window and plasma-pa slider offscreen. Wallpaper tests simulated desktops with QJSEngine and D-Bus message serialization. Panel checks included package discovery with `kpackagetool6`.
- **Login** tests use simulated data and signals. Both installed themes previously loaded in `sddm-greeter-qt6 --test-mode`. Live authentication, power actions and Plasma Login sessions need separate validation.
- **Dolphin** Git plugin checks used Dolphin 25.04.3 with staged, modified, untracked and clean files in a temporary repository. Full KIO views and online sync require a desktop session.
- **Office** checks on LibreOffice 25.2.3 covered `unopkg` registration, icon and palette paths, and both UNO appearance schemes. All 1,542 icons retrieved through the API matched the extension PNGs pixel for pixel. Registration remained unconfirmed on a headless 26.8 development build. Apache OpenOffice checks cover the assets only. Inspect real toolbars in both suites separately.

## Live session checklist

1. Run `python3 install.py --dry-run --apply --login auto`. Check the detected display manager and native plugin paths.
2. Use a test account with two displays at different scales. Switch Light → Dark → Light. Inspect focus, long titles, maximized windows, KWin shadows and panel edges.
3. Switch and create desktops, trigger a window attention request and check unread counts where supported. Compare Pulse readings with KSystemStats. Play audio and test the input and output controls.
4. Check the [login screen](INSTALL.md#login-screen) in use. For SDDM, start in test mode with sample data and verify the keyboard layout and session list.
5. Run `python3 install.py --restore`. Verify settings and wallpapers on each display. A [reused bottom panel](PANELS.md#restore-the-layout) should retain its settings.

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
