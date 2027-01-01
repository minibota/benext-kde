# BeNext project page

Use Python 3.10+ and a checkout with the generated artwork. From the repository root, choose a new or empty output directory.

```sh
python3 -B site/build.py build-site
python3 -m http.server 8000 --bind 127.0.0.1 --directory build-site
```

Open [the local site](http://127.0.0.1:8000/). The builder reads the version from CMake, copies the public [previews](../tools/preview/README.md) and selected icons, and generates the [searchable icon catalog](../docs/ICONS.md) as a separate page. The home page requests only local assets. JavaScript enables preview controls and command copying. The download links and installation instructions also work with JavaScript disabled.

Publish the contents of the output directory at the GitHub Pages project root. All local paths are relative so the site also works under a repository subdirectory. The preview images use sample data. Only the installer link and the downloads list follow the latest release automatically. Check the versioned release link before each deployment.

## Before publishing

- Check Desktop, Apps and Login in both Light and Dark. Each **Full size** link should match the visible image.
- Navigate with Tab and activate buttons with Space. Test the narrowest layout at 320 CSS pixels.
- On HTTPS or localhost, verify that **Copy** puts just `python3 BeNext.pyz` on the clipboard.
- Search for Dolphin in the icon catalog and open its Light and Dark comparison.
- Verify that the [release](https://github.com/minibota/benext-kde/releases/latest) contains the installer, matching checksum and standalone assets.
