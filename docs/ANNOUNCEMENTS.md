# BeNext KDE 1.1.0 launch drafts

These drafts are for review. Check that the release and its downloads are live before posting. The [repository previews](../tools/preview/README.md) are rendered with sample data. Use the previews with a caption on KDE Discuss. For r/unixporn, capture a real Plasma session with two apps, remove private information and check the [community rules](https://www.reddit.com/r/unixporn/about/rules/) before posting. The [credits](../ATTRIBUTIONS.md) cover the origin of the Folds wallpapers.

## KDE Discuss

### BeNext KDE 1.1.0 brings sliding BeOS-style title tabs to Plasma 6

I built BeNext around one of my favorite ideas from BeOS. A small yellow tab marks the active window, and you can slide it along the top edge when windows overlap.

[Light and Dark previews](https://github.com/minibota/benext-kde/tree/v1.1.0#readme) · Rendered with Qt and Plasma components using sample windows and readings.

In a window decorated by KWin, hold Shift and drag the title to move its tab. Shift + double-click resets it. Apps that draw their own title bars can look different.

The desktop has one bottom panel. Numbered workspaces sit beside the launcher, and the Pulse widget shows CPU and memory. Open Pulse for disk space, temperatures and network activity.

You can try the [Plasma styles, icons and other components on KDE Store](https://store.kde.org/u/minibota1) without changing your layout. [Pulse](https://store.kde.org/p/2386122/) and [Workspaces](https://store.kde.org/p/2386123/) also work independently. The sliding tabs need the native KWin decoration. The full installer handles both Light and Dark, starts in Light and uses the same command for updates.

[Get BeNext 1.1.0](https://github.com/minibota/benext-kde/releases/tag/v1.1.0) · [Requirements and installation](https://github.com/minibota/benext-kde/blob/v1.1.0/docs/INSTALL.md)

I'd especially like feedback on the panel at fractional scaling and the tab positions on multi-monitor setups. Please include your distribution, Plasma version, display scale and whether the app draws its own title bar when [reporting a problem](https://github.com/minibota/benext-kde/issues).

## r/unixporn

### [KDE Plasma] BeNext • Sliding yellow tabs and a single panel

Suggested details comment for a live session using BeNext Light, Dolphin and Konsole. Adjust the list to match the actual screenshot.

> I built BeNext because I wanted to slide window titles along the top edge like in BeOS. In KWin, Shift + drag moves the tab. Shift + double-click puts it back on the left.
>
> - Desktop and window manager — KDE Plasma 6 and KWin
> - Global theme, window decoration, icons and cursors — BeNext Light
> - Widgets — BeNext Workspaces, BeNext Pulse and Plasma's Task Manager
> - Apps — Dolphin and Konsole
> - Panel font — Noto Sans Medium
> - Wallpaper — Folds Light from the [BeNext collection](https://github.com/minibota/benext-kde/tree/v1.1.0/wallpapers), generated with ChatGPT
> - [Source and setup](https://github.com/minibota/benext-kde) · [Individual components on KDE Store](https://store.kde.org/u/minibota1) · [Downloads](https://github.com/minibota/benext-kde/releases/tag/v1.1.0)
