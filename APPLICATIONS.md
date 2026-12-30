# BeNext KDE application guide

The [full installer](docs/INSTALL.md) copies Light and Dark together. Paths below are relative to `$XDG_DATA_HOME`, usually `~/.local/share`. Switch the desktop with `python3 BeNext.pyz --switch Dark` or `python3 BeNext.pyz --switch Light`. For a source checkout, replace `BeNext.pyz` with `install.py`. Choose the appearance of each browser and Konsole profile separately.

## Window decoration

[See the KWin title tabs](docs/preview.png)

The Qt 6 decoration follows the window palette. Close is on the left, and maximize or restore is on the right. KWin hides unavailable actions and keeps the remaining ones in the window menu. Long titles lose text in the middle so you can still see both ends.

Hold **Shift** and drag the title text to slide a short tab along the top edge. It snaps near the left, center and right. **Shift + double-click** the title to reset it. A normal drag still moves the window. The tab keeps its relative position across resizing and restoring. Focus changes take 100 ms. Turning off KDE animations disables fades and stops the moving progress line.

When an application plays audio, click the speaker on its tab to mute or unmute its matching streams. BeNext watches playback events via `pactl` and uses the process ID or the application identity when available. It never records audio. Some browsers and multi-window apps share streams across several windows. A missing PulseAudio-compatible server or an unidentifiable stream leaves the button hidden.

Maximized windows use a shorter full-width title bar and drop their side and bottom borders. Desktops without transparency also use a full-width title bar. The transparent area beside a short tab is still part of the rectangular frame and can intercept clicks. Applications that draw their own title bars may keep them. The sliding and audio controls require a KWin-drawn tab. [BeNext Arrange](docs/ARRANGE.md) can stagger independent windows to expose their titles.

To limit the width of the yellow tab, set the following value in `~/.config/berylliumrc` and reopen the windows. The default is 460 logical pixels. Values from 160 to 1,200 are supported.

```ini
[Decoration]
MaxTabWidth=380
```

## Qt menus

The `berylliumstyle.so` plugin draws Qt 6 Widgets menus using Breeze as its base, with Fusion as a fallback. Shortcut labels use IBM Plex Mono when available, then Noto Sans Mono or the system monospace fallback. Qt handles shortcuts, keyboard navigation and accessibility. Plasma uses the desktop theme's SVG assets. GTK applications and custom menus may look different.

To keep the window decoration and restore the usual Qt controls, select **Breeze** under **Application Style** in System Settings and reopen the applications.

## Dolphin

The Qt style adds a yellow edge to a blue selection and a faint outline on hover. Icon buttons distinguish hover, pressed and checked states. The base style still draws keyboard focus and buttons with menus. Dolphin controls the toolbar layout and file views.

To customize a folder, open **Properties** and click its icon. Try `folder-development`, `folder-database`, `folder-git`, `folder-nextcloud` or `folder-docker`. The installer leaves your files and folder assignments alone.

- KIO supplies emblems for links, shared files and permissions.
- For Git status, install your distribution's Dolphin Git plugin and enable it under **Configure Dolphin → Context Menu**.
- Sync providers choose which states and icon names they report. Plugins with built-in artwork can keep their own icons.

Browse the [icon catalog and launcher audit](docs/ICONS.md) for additional names.

## Konsole

Open **Settings → Edit Current Profile → Appearance** and choose **BeNext Light** or **BeNext Dark**. The color schemes live in `konsole/`. The installer leaves your shell prompt and profile settings unchanged.

The BeNext title tab can show a continuous moving line for a foreground process lasting several seconds. It compares shell and foreground process IDs over the local session bus. It never reads command lines, titles or terminal output. Long-running interactive applications can also trigger it. The line stops when the shell resumes. KWin can mark an inactive window for attention.

For a green success or red failure flash, launch a command from a Konsole session using the downloaded launcher. Adjust the path if you saved it elsewhere.

```sh
python3 ~/Downloads/BeNext.pyz --run make test
```

This runs the specified program directly, returns its exit code and sends only the Konsole service, session path and result on the local session bus. It leaves shell startup files alone. Without the wrapper, BeNext cannot infer success from a disappearing process. Monitoring needs Konsole's D-Bus interface and one window per Konsole process. It follows the selected terminal session and skips ambiguous windows. Very short jobs can finish before the first sample. Focus mode hides tab activity.

## Chrome

Open `chrome://extensions`, enable **Developer mode** and choose **Load unpacked**. Select the installed `beryllium/chrome/Light` or `beryllium/chrome/Dark` folder. Keep the folder in place while you use the theme. Chrome controls the tab shape and can adjust the colors.

## Firefox

Firefox can draw its own title bar using GTK window buttons. To update the [minimize, maximize, restore and close icons](docs/ICONS.md#gtk-window-controls) on an existing installation, run `python3 BeNext.pyz --refresh-ui`. This also updates the [Plasma and clock fonts](docs/PANELS.md#task-labels-and-clock). Fully quit and reopen Firefox before testing the controls.

Open `about:debugging#/runtime/this-firefox`, choose **Load Temporary Add-on**, and select `manifest.json` in `beryllium/firefox/Light` or `beryllium/firefox/Dark`. Restarting Firefox ends the preview. The installer also builds two unsigned ZIP archives for submission to Mozilla.

Both browsers use themes without JavaScript or requested permissions. Installing BeNext or switching the Plasma palette leaves browser profiles unchanged. Sandboxed browsers may need access to the theme files through their own file picker.

## Office applications

![Light and Dark office palettes and toolbars](docs/office-preview.png)

Close LibreOffice before running the launcher. It detects LibreOffice 25.2 or later and selects matching colors and toolbar icons during installation and when you switch variants. Run `python3 BeNext.pyz --office` to synchronize separately or `python3 BeNext.pyz --restore-office` to restore the previous appearance.

The [office guide](office/README.md) covers version-specific settings, the experimental Flatpak integration and manual imports for Apache OpenOffice. Each variant includes a 40-color palette. Choosing an interface theme leaves document content and styles intact.

## Plasma controls

- **Notifications** have a yellow header edge and distinct read, pending and do-not-disturb icons. Applications and Plasma settings determine actions, contents, position and timeout.
- **Audio** uses yellow handles and blue tracks for native input and output sliders. The same assets style other Plasma sliders. Device routing, mute and level controls remain in the native mixer. Installation preserves volume levels.
- **Tasks** have [nine visual states](docs/frames.png), including attention and progress. Dark uses a yellow focus line. Badges and playback indicators require support from the application and task manager. A new [bottom panel](docs/PANELS.md) includes task labels.

## Cursors and backgrounds

[Preview the pointers](docs/cursors-preview.png)

The cursor theme provides 34 shapes, 95 aliases, scalable SVG sources and 11 Xcursor sizes from 16 to 96 px. Wait and progress cursors are animated. A link at `~/.icons/BerylliumCursors` supports older lookup paths.

The two blue Folds backgrounds are upscaled from 1672 × 941 to 3840 × 2160. The Plasma splash tracks session startup. Applying a wallpaper can affect several displays and activities. Only static image desktops exposed through Plasma's D-Bus interface are updated. Slideshows and other wallpaper plugins stay in place. Use `--keep-wallpaper` to preserve all backgrounds.
