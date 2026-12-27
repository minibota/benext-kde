# Beryllium preview renderer

From the repository root, with CMake, Qt 6.7+ Gui development files, Qt's JPEG and SVG plugins, Breeze icons and Noto Sans / Noto Sans Mono installed, run

```sh
cmake -S tools/preview -B build-preview
cmake --build build-preview
QT_QPA_PLATFORM=offscreen ./build-preview/beryllium-preview build-preview
```

The two 1280 × 720 PNGs, `beryl-desktop-Light.png` and `beryl-desktop-Dark.png`, are illustrative compositions for System Settings. Qt draws sample application contents using Beryllium palettes, icons and cursor. The window borders and shadows come from the decoration renderer. The panel and tasks use the theme's nine-slice SVG assets. No user settings change.
