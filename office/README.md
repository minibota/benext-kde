# BeNext for LibreOffice and Apache OpenOffice

## LibreOffice 25.2 and later

### Install the extension

The full BeNext `.pyz` installation copies [BerylliumIcons.oxt](BerylliumIcons.oxt) to `$XDG_DATA_HOME/beryllium/office/`. This single extension contains both themes, both icon sets and both color palettes. The launcher leaves activation to LibreOffice.

1. In Writer or Calc, open **Tools → Extensions** (`Ctrl+Alt+E`). If **BeNext Light and Dark · Icons and colors** is already enabled, skip to [Choose the theme and icons](#choose-the-theme-and-icons).
2. Click **Add** and select `~/.local/share/beryllium/office/BerylliumIcons.oxt` or the file you downloaded. If you set a custom `XDG_DATA_HOME`, use that directory in place of `~/.local/share`.
3. If prompted, install for your account. Close all LibreOffice windows and reopen Writer or Calc.

**From a source checkout** you can instead close LibreOffice and run the following command from the repository root as your desktop user.

```sh
python3 install.py --office
```

The source installer copies the office files and tries to register the extension with `unopkg`. If it cannot confirm registration, use **Tools → Extensions** in the LibreOffice installation you normally run. The `--office` option is available only in `install.py`.

### Choose the theme and icons

Open **Tools → Options → LibreOffice → Appearance** (`Alt+F12` opens Options). Check **Enable application theming** if available. Choose the theme under **LibreOffice Themes** and select the icons separately.

| Theme | Icon set | Optional document palette |
| --- | --- | --- |
| BeNext Light | Beryllium light | BerylliumLight |
| BeNext Dark | Beryllium (dark) | BerylliumDark |

- **LibreOffice 25.8 and later** — use **Appearance → Icons**.
- **LibreOffice 25.2** — use **View → Icon Theme**.

Click **OK**. If the names are missing, check **Help → About LibreOffice** for the version, confirm the extension is enabled and restart LibreOffice. The icon sets keep their original identifiers, `beryllium_light` and `beryllium_dark`.

The document palettes are optional. Choose one in a text or fill color picker to use the swatches in a document. Each has ten variant colors and thirty shared colors.

The extension provides 148 icon groups covering 257 UNO command names, including aliases, at 16, 24 and 32 px. LibreOffice supplies icons for other commands. Installing the extension preserves your current theme, page color and document styles. After switching your Plasma theme, check both selectors in LibreOffice.

To remove the extension, switch the appearance and icon settings back to automatic and remove BeNext in the Extension Manager.

## Apache OpenOffice 4

OpenOffice uses its native controls. Import the palettes and toolbar images manually from this directory or `~/.local/share/beryllium/office/` after a full installation. The OXT extension is for LibreOffice only.

1. Save any custom palette before loading a new one. In Draw, open **Format → Area → Colors → Load Color List** and select `BerylliumLight.soc` or `BerylliumDark.soc`.
2. In each application, open **Tools → Customize → Toolbars**. Select a command, then **Modify → Change Icon → Import**.
3. Choose a PNG from `OpenOffice/Light` or `OpenOffice/Dark`. Use the `16` directory for small icons or `26` for large icons. Try `open.png`, `save.png` and `print.png` first. Use **Reset Icon** in the same menu to undo an individual change.

## Rebuild and test

Run these commands from the repository root with `rsvg-convert` on your path. The generator shares artwork with `tools/icons/actions.py`.

```sh
python3 tools/office/generate.py
python3 -B -m unittest discover -s tests -p test_office.py
```

For details, see the LibreOffice guides to [bundling icon themes](https://design.blog.documentfoundation.org/2017/10/23/how-to-bundle-icon-themes/) and [appearance](https://help.libreoffice.org/latest/en-US/text/shared/optionen/01012000.html) and the Apache OpenOffice guides to [color palettes](https://wiki.openoffice.org/wiki/Documentation/AOO4_User_Guides/Getting_Started/Getting_Started_with_Draw/Choosing_and_Defining_Colors) and [toolbar icons](https://wiki.openoffice.org/wiki/Documentation/AOO4_User_Guides/Writer_Guide/Customizing_Writer/Customizing_Toolbars/Choosing_Icons_for_Toolbar_Commands).
