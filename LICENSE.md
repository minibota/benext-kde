# BeNext KDE licensing

Copyright © 2026 BeNext KDE contributors.

BeNext KDE uses two licenses. The one that applies depends on the material you reuse. [REUSE.toml](REUSE.toml) maps repository paths to SPDX license identifiers. The complete terms are in [LICENSES](LICENSES/).

| Material | License |
| --- | --- |
| C++ plugins, Plasma widgets, QML, scripts, installers, generators, tests and build files | [GNU GPL v3 or later](LICENSES/GPL-3.0-or-later.txt) |
| Theme definitions, color schemes, palettes, metadata and configuration | [GNU GPL v3 or later](LICENSES/GPL-3.0-or-later.txt) |
| Original artwork, including icons, SVG templates, Plasma graphics, cursors, wallpapers and preview images | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) |
| README, guides and other documentation | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) |

## Software and configuration

You may redistribute and modify the software and configuration under the GNU General Public License as published by the Free Software Foundation, either version 3 of the License or, at your option, any later version (`GPL-3.0-or-later`).

BeNext KDE is distributed in the hope that it will be useful, without any warranty, including the implied warranties of merchantability or fitness for a particular purpose. See the [full GPL text](LICENSES/GPL-3.0-or-later.txt) for the terms, including the requirements for distributing modified versions and providing corresponding source.

## Artwork and documentation

The contributors license their artwork and documentation under the [Creative Commons Attribution-ShareAlike 4.0 International License](https://creativecommons.org/licenses/by-sa/4.0/) (`CC-BY-SA-4.0`). When sharing these works, give appropriate credit, link to the license and indicate changes. Share adaptations under the same license or a compatible license permitted by its terms. See the [full legal code](LICENSES/CC-BY-SA-4.0.txt) and [example credit](ATTRIBUTIONS.md#how-to-credit-benext).

## Generated files and mixed packages

The code that draws an icon or renders a preview is GPL-licensed. The resulting artwork is available under CC BY-SA 4.0. This distinction also applies when the drawing data is embedded in a generator.

The [LibreOffice extension](office/BerylliumIcons.oxt) contains both kinds of material. Its XML manifest, extension description, XCU settings and SOC palettes use `GPL-3.0-or-later`. The PNG images inside its two icon archives use `CC-BY-SA-4.0`. The SPDX expression `GPL-3.0-or-later AND CC-BY-SA-4.0` records both sets of obligations for redistribution of the complete package. See the [extension generator](tools/office/generate.py) for the component sources.

## Third-party rights

These grants cover only rights the contributors can license. Third-party material remains subject to its own terms. Neither license grants trademark rights or implies endorsement. See [attributions and trademarks](ATTRIBUTIONS.md) before reusing brand imagery.
