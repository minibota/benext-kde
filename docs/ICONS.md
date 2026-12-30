# BeNext KDE icons

![Application icons at compact and large sizes in Light and Dark](apps-preview.png)

## Coverage

Each variant includes 945 designs under 3,009 names. Aliases cover distribution packages, Qt contexts, launchers and Flatpak IDs. The totals count indicator states separately and count size and color variants once.

| Family | Designs | Names per variant |
| --- | ---: | ---: |
| Applications | 147 | 477 |
| Actions | 224 | 906 |
| Devices | 27 | 86 |
| File types | 68 | 281 |
| Folders and places | 47 | 100 |
| Emblems | 25 | 36 |
| Settings | 67 | 154 |
| System tray and status | 79 | 226 |
| Connectivity | 153 | 440 |
| Power and display | 108 | 303 |
| **Total** | **945** | **3,009** |

The application set covers KDE utilities, browsers, messaging apps, editors, development tools and database clients. Applications, settings, devices and file types have compact drawings through 24 px and detailed drawings from 25 px. Action symbols follow the text color. Breeze and hicolor provide fallbacks.

[Browse a sample of the collection](icons-preview.png) or generate the complete gallery from the repository root with Python 3.

```sh
python3 tools/icons/catalog.py icons.html
```

Open `icons.html` locally. Search by name or alias, compare Light and Dark, and inspect directional variants at 16, 22, 24 or 64 px. Select a design to download its SVG. The gallery works offline.

## GTK window controls

The minimize, maximize, restore and close symbols use filled shapes with transparent cutouts. This keeps them legible when GTK recolors the title bar in Light and Dark. Applications with their own artwork may look different.

To update the symbols and [Plasma fonts](PANELS.md#task-labels-and-clock), run `python3 BeNext.pyz --refresh-ui`. To update only the two icon themes from source, run `python3 install.py --icons-only`. Reopen affected applications to reload their icons.

## System tray

![Status, connectivity, battery and settings icons in both palettes](tray-preview.png)

Rounded joins and stroke ends keep small symbols legible. Main strokes are about 2.3 units wide on a 24-unit grid. Compact SVGs use heavier strokes up to 18 px. Regular versions start at 19 px. The requested name, size and scale determine which file Qt loads.

- Status icons cover notifications, audio, privacy, playback, clipboard, removable media, KDE Connect, updates and input devices.
- Connectivity covers Wi-Fi, Ethernet, Bluetooth, VPN, airplane mode and mobile networks.
- Battery symbols combine 11 levels, two charging states and four profile options, including the plain indicator. A bolt, leaf or lock conveys meaning independently of color. Display symbols include brightness and Night Light.

The 67 settings designs cover all 72 distinct names in a reference sample of 24 categories and 69 modules from Plasma 6.3. Available modules vary by distribution and version.

## Missing icons

Audit local launchers from the repository root, even before installation.

```sh
python3 install.py --audit-icons
```

The audit compares user, system, Flatpak and Snap launcher entries with both themes. It flags fixed icon paths and missing names, and suggests an alternative for recognized applications. It reads `.desktop` files without running or rewriting them.

If an application keeps its original icon, open KDE Menu Editor and choose the suggested name in the launcher's icon picker. A running window may advertise a different icon. Apps that provide their own tray bitmaps can bypass the theme.

To update just the two icon collections, run `python3 install.py --icons-only`. See the [Dolphin guide](../APPLICATIONS.md#dolphin) for folder assignments and emblems.
