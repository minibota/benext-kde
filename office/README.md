# BeNext for LibreOffice and Apache OpenOffice

## LibreOffice 25.2 and later

### Automatic setup

Close all LibreOffice windows first. The BeNext launcher detects LibreOffice, registers [BerylliumIcons.oxt](BerylliumIcons.oxt) for your account and selects the theme and icons during installation and when you run `--switch Light` or `--switch Dark`.

To update LibreOffice independently of the desktop, download [BeNext.pyz](https://github.com/minibota/benext-kde/releases/latest/download/BeNext.pyz) (version 0.8.3 or later). Run these commands from the download folder.

```sh
python3 BeNext.pyz --office --dry-run
python3 BeNext.pyz --office
```

With no variant specified, `--office` reads the BeNext color scheme from KDE and falls back to Light. Use `--office Light` or `--office Dark` for a specific variant. With a source checkout, use `python3 install.py --office` instead. For initial setup from source, add `--office` to `--apply`.

The installer checks the native LibreOffice installation first and tries the standard Flatpak if no native installation is detected. It targets the standard user profile. **Flatpak support is experimental.** If the extension was disabled, enable it in **Tools → Extensions** before retrying. An enabled older version is upgraded automatically.

If LibreOffice is missing, unsupported or open, the desktop installation or switch can still finish. Close LibreOffice and retry with `--office` when a compatible version is available. Changing colors directly in Plasma System Settings does not trigger a sync.

Use `--restore-office` to restore only the original LibreOffice appearance. BeNext saves the previous theme, icon set, application appearance and theming preference in `$XDG_STATE_HOME/beryllium/libreoffice.json` (usually under `~/.local/state`). Restore leaves the extension installed. Documents and templates are untouched.

### Manual installation

The full installation copies both themes, icon sets and palettes in a single extension. If automatic setup is unavailable, install it from LibreOffice.

1. In Writer or Calc, open **Tools → Extensions** (`Ctrl+Alt+E`). If **BeNext Light and Dark · Icons and colors** is already enabled, skip to [Choose the theme and icons](#choose-the-theme-and-icons).
2. Click **Add** and select `~/.local/share/beryllium/office/BerylliumIcons.oxt` or the downloaded file. For a custom `XDG_DATA_HOME`, use that directory in place of `~/.local/share`.
3. If prompted, install for your account. Close all LibreOffice windows and reopen Writer or Calc.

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

The extension provides 148 icon groups covering 257 UNO command names, including aliases, at 16, 24 and 32 px. LibreOffice supplies icons for other commands. Installing the OXT manually leaves the current selection unchanged. The launcher selects both settings for you.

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
python3 -B -m unittest discover -s tests -p 'test_office*.py'
```

For details, see the LibreOffice guides to [bundling icon themes](https://design.blog.documentfoundation.org/2017/10/23/how-to-bundle-icon-themes/) and [appearance](https://help.libreoffice.org/latest/en-US/text/shared/optionen/01012000.html) and the Apache OpenOffice guides to [color palettes](https://wiki.openoffice.org/wiki/Documentation/AOO4_User_Guides/Getting_Started/Getting_Started_with_Draw/Choosing_and_Defining_Colors) and [toolbar icons](https://wiki.openoffice.org/wiki/Documentation/AOO4_User_Guides/Writer_Guide/Customizing_Writer/Customizing_Toolbars/Choosing_Icons_for_Toolbar_Commands).
