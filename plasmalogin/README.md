# Plasma Login Manager

BeNext supplies the wallpaper. KDE keeps its own sign-in form and authentication settings.

From the folder containing [BeNext.pyz](https://github.com/minibota/benext-kde/releases/latest/download/BeNext.pyz), preview the two system-wide wallpapers and then install them.

```sh
python3 BeNext.pyz --login plasmalogin --dry-run
python3 BeNext.pyz --login plasmalogin
```

From a source checkout, use `python3 install.py --login-only plasmalogin`. Both methods request `sudo` only for missing files.

In System Settings, search for **Login Screen → Configure Appearance…**, set **Wallpaper type** to **Image** and select **BeNext Light · Folds** or **BeNext Dark · Folds**. If the gallery has not refreshed, select a JPEG directly.

| Variant | Wallpaper |
| --- | --- |
| Light | `/usr/share/wallpapers/BerylliumLight/contents/images/3840x2160.jpg` |
| Dark | `/usr/share/wallpapers/BerylliumDark/contents/images/3840x2160.jpg` |

This choice affects the login screen for all accounts. Changing the theme in your own session leaves it in place. To use the same image on the lock screen, select it separately in your account's screen locking settings.

The two `*.conf.example` files document the wallpaper keys for `org.kde.image`. The installer leaves `/etc/plasmalogin.conf` untouched. **Do not replace your configuration file with either snippet.** It may contain other local settings.

See the [installation guide](../docs/INSTALL.md#login-screen), [Plasma Login Manager](https://github.com/KDE/plasma-login-manager) and KDE's [image wallpaper plugin](https://github.com/KDE/plasma-workspace/tree/master/wallpapers/image).
