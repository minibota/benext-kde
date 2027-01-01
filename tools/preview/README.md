# Render BeNext Light and Dark

Generate desktop compositions without installing the plugins or changing the current Plasma session. In addition to the [build dependencies](../../docs/INSTALL.md#requirements), install the Qt SVG and JPEG plugins, Qt 6 Quick Test tools, Plasma Components 3, the KF6 Config and KSvg development packages, and Noto Sans. Set `QMLTESTRUNNER` to the path of Qt 6's `qmltestrunner` if needed.

Run from the repository root.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr
cmake --build build --parallel 2 --target berylliumstyle
cmake -S tools/preview -B build-preview
cmake --build build-preview --parallel 2
sh tools/preview/panels/render.sh build-preview
QT_QPA_PLATFORM=offscreen ./build-preview/beryllium-preview build-preview build
QT_QPA_PLATFORM=offscreen ./build-preview/beryllium-preview build-preview build --apps
QT_QPA_PLATFORM=offscreen ./build-preview/beryllium-preview build-preview build --settings
QT_QPA_PLATFORM=offscreen ./build-preview/beryllium-preview build-preview build --files
```

## Outputs

Look in `build-preview/` for the following images. Each desktop view has a `Light` and a `Dark` file.

| Option | File | Contents |
| --- | --- | --- |
| Default | `beryl-desktop-Light.png` | Single bottom panel, desktop Pulse, Dolphin and a sample terminal at 1536 × 864 |
| Default | `beryl-office.png` | Office palettes and toolbar buttons in both variants |
| `--apps` | `beryl-apps-Light.png` | Dolphin, a Qt 6 context menu and the volume mixer |
| `--settings` | `beryl-settings-Light.png` | System Settings |
| `--files` | `beryl-files-Light.png` | A larger file manager view |

The default run also produces `panels-preview.png` and `fullscreen-Light.jpg` / `fullscreen-Dark.jpg`. Qt Quick Test renders the panel widgets and popups in temporary profiles with real KSvg frames and Plasma controls. Workspaces and Pulse use sample windows, desktops and sensor data. The compositor uses the decoration code and the compiled Qt style for selections and menus. The office sheet combines both SOC palettes, OpenOffice PNGs and icons extracted from the LibreOffice extension by `office.py`.

The [bottom panel comparison](../../docs/panels-preview.png) renders each button with KSvg using the frame definitions and margins in [both Plasma styles](../../plasma/desktoptheme). Task titles, counts and playback status are samples. The renderer fits Noto Sans Condensed Medium to the clock area with a 48 pt upper limit. For a close match, install the condensed face. Plasma also considers the available panel height and the date format. See [task labels and clock](../../docs/PANELS.md#task-labels-and-clock).

The [icon tests](../../docs/TESTS.md#icons) produce the separate tray comparison sheet.
