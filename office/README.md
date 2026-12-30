# BeNext for LibreOffice and Apache OpenOffice

Close your office suite. From the BeNext repository root, run the following command as your desktop user.

```sh
python3 install.py --office
```

The installer copies both variants to `$XDG_DATA_HOME/beryllium/office/` (usually `~/.local/share/beryllium/office/`) and attempts to register the LibreOffice extension for your account. You can also use the files in this directory directly.

## LibreOffice 25.2 and later

1. If automatic registration failed or you skipped it, open `BerylliumIcons.oxt` in the Extension Manager. Restart LibreOffice.
2. Open **Tools → Options → LibreOffice → Appearance**. Enable application themes if prompted and select **BeNext Light** or **BeNext Dark**.
3. Find **Icon Theme** under **View** or **Appearance**, depending on your version. Choose the matching icons. The selector may display the internal name with underscores. If native controls use a different background, choose whichever variant gives better contrast.
4. Open a text or fill color picker and select **BerylliumLight** or **BerylliumDark**. Each palette has 40 swatches. The first ten match the selected variant. The other thirty are shared.

The extension provides 148 icon groups covering 257 UNO command names, including aliases, at 16, 24 and 32 px. LibreOffice supplies icons for other commands. Installing the extension preserves your current theme, page color and document styles. After switching your Plasma theme, check both selectors in LibreOffice.

To remove the extension, switch the appearance and icon settings back to automatic and remove BeNext in the Extension Manager.

## Apache OpenOffice 4

OpenOffice uses its native controls. Import the palettes and toolbar images manually. The OXT extension is for LibreOffice only.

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
