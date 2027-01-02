# BeNext project page

Use Python 3.10+ and a checkout with the generated artwork. From the repository root, choose a new or empty output directory.

```sh
python3 -B site/build.py build-site
python3 -m http.server 8000 --bind 127.0.0.1 --directory build-site
```

Open [the local site](http://127.0.0.1:8000/). The builder reads the version from CMake, copies the public [previews](../tools/preview/README.md) and selected icons, and generates the [searchable icon catalog](../docs/ICONS.md) as a separate page. The home page requests only local assets. JavaScript enables preview controls and command copying. The download links and installation instructions also work with JavaScript disabled.

Set **Settings → Pages → Build and deployment → Source** to **GitHub Actions**. The [site workflow](../.github/workflows/pages.yml) stages pull request previews without deploying them. Once Pages is enabled, the release workflow deploys the site after verifying the downloads. For the first deployment or a site-only update, use **Actions → Project website → Run workflow** on `main`.

All local paths are relative so the site also works under a repository subdirectory. The preview images use sample data. The installer and individual download links follow the latest release. Check the versioned release link before each deployment.

## Before publishing

- Check Desktop, Apps and Login in both Light and Dark. Each **Full size** link should match the visible image.
- Navigate with Tab and activate buttons with Space. Test the narrowest layout at 320 CSS pixels.
- On HTTPS or localhost, verify that **Copy** puts just `python3 BeNext.pyz` on the clipboard.
- Search for Dolphin in the icon catalog and open its Light and Dark comparison.
- Check that the [KDE Store section](https://minibota.github.io/benext-kde/#kde-store) and the [README](../README.md#individual-downloads) link to the same [ten listings](../docs/STORE.md). Confirm the Light and Dark links open the correct variants.
- Verify that the [release](https://github.com/minibota/benext-kde/releases/latest) contains the installer, matching checksum and standalone assets.
