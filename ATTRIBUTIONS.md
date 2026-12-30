# Attributions and trademarks

[BeNext KDE](https://github.com/minibota/benext-kde) is an independent project maintained by [@minibota](https://github.com/minibota) with contributions recorded in the [project history](https://github.com/minibota/benext-kde/commits/main). The name Beryllium remains in early commits, package identifiers and installation paths.

## How to credit BeNext

For an adapted icon, a credit could read as follows. Replace the filename, source link and modification note with the details of the work you share.

> Based on [the BeNext launcher icon](https://github.com/minibota/benext-kde/blob/main/docs/benext.svg) by the BeNext KDE contributors, © 2026. Licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Colors adjusted for a high-contrast theme.

Keep any supplied attribution and modification notices. For code, configuration and packages that include both software and artwork, see the [license guide](LICENSE.md).

## Design and sources

- **BeOS and [Haiku](https://www.haiku-os.org/)** inspired the compact yellow window tabs and the emphasis on visible window state.
- **Icons and cursors** come from the project's [icon generators](tools/icons/), [status glyphs](tools/status/) and [cursor drawings](tools/cursors/shapes.py). The [Office tools](tools/office/) adapt BeNext artwork for LibreOffice and Apache OpenOffice.
- **Folds Light and Dark** were generated with ChatGPT image generation for BeNext and upscaled from 1672 × 941 to 3840 × 2160. The [Plasma generator](tools/plasma/generate.py) makes the splash backgrounds from these [wallpapers](wallpapers/). The artwork license applies to the extent the contributors hold rights in these images.
- **Desktop previews** use the project's [Qt and Plasma rendering tools](tools/preview/README.md) with sample windows, notifications and sensor readings.

## Software and typefaces

| Project | Role in BeNext |
| --- | --- |
| [KDE Plasma](https://kde.org/plasma-desktop/), [KWin](https://invent.kde.org/plasma/kwin), [KDecoration](https://invent.kde.org/plasma/kdecoration) and [KDE Frameworks](https://develop.kde.org/frameworks/) | Desktop shell, window decoration API, widgets and system integration |
| [Qt 6](https://doc.qt.io/qt-6/) | Painting, Qt Widgets, Qt Quick and QML |
| [Breeze](https://invent.kde.org/plasma/breeze), [Breeze Icons](https://invent.kde.org/frameworks/breeze-icons) and [hicolor](https://specifications.freedesktop.org/icon-theme-spec/latest/) | Runtime style and icon fallbacks |
| [Noto Sans](https://fonts.google.com/noto/specimen/Noto+Sans) and [Noto Sans Mono](https://fonts.google.com/noto/specimen/Noto+Sans+Mono) | Optional system fonts used in the previews and typography preset |
| [librsvg](https://gnome.pages.gitlab.gnome.org/librsvg/) and [xcursorgen](https://gitlab.freedesktop.org/xorg/app/xcursorgen) | Rendering and packaging tools for generated assets |

BeNext uses these projects through system libraries, packages and tools. Each project retains its own license. The repository includes no Noto font binaries. See the [installation guide](docs/INSTALL.md) and [build notes](docs/TESTS.md) for dependencies.

## Trademarks

The BeNext name and launcher symbol identify this project. The artwork license covers copyright in the drawing. It grants no right to present a fork as an official BeNext release.

Application names, icons and package identifiers help users recognize the software on their desktops. Marks such as KDE, Firefox, Microsoft Edge, ChatGPT and JetBrains belong to their respective owners. BeNext claims no ownership of third-party marks or underlying logos. Their appearance here does not imply affiliation, sponsorship or endorsement. Review each owner's guidelines before reusing a brand image.

To [report a missing credit](https://github.com/minibota/benext-kde/issues/new), include the affected repository path, the original source, the creator and the applicable terms.
