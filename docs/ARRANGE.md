# BeNext Arrange

**Enable Arrange before using the shortcuts.** Open **System Settings → Window Management → KWin Scripts**, select **BeNext Arrange** and click **Apply**. The installer places the script in `$XDG_DATA_HOME/kwin/scripts/benext-arrange/` and leaves activation up to you.

Arrange moves windows only when you use a shortcut. To check for conflicts or change a binding, open **System Settings → Keyboard → Shortcuts** and search for **BeNext** after enabling the script.

Hold **Meta + Ctrl + Alt** and press one key.

| Key | Action |
| --- | --- |
| T | Tile eligible windows with 8 logical pixels of space between them. |
| D | Tile and leave a 410 px column on the right for the desktop Pulse widget. |
| S | Stack windows with a vertical offset so their title bars remain clickable. |
| N | Bring the back window of the stack to the front and reposition the stack. |
| R | Restore saved window positions on the current screen and desktop. |
| F | Toggle Focus while a BeNext-decorated window is open. |

The script works on the current screen, desktop and activity, within the area available above the panel. It skips dialogs, pinned windows, minimized, maximized, fullscreen and already tiled windows, as well as windows with fixed positions or sizes. If the windows cannot fit, it leaves their positions unchanged.

**Stacking keeps each window independent.** It exposes the titles physically because transparent areas on a KWin decoration can intercept clicks. You can still [slide a title tab](../APPLICATIONS.md#window-decoration) using Shift + drag. The script keeps original positions in memory until you restore them, close the windows or stop the script. Restore positions before disabling the script.

**Focus** hides BeNext tab activity, stops the focus animation, hides the workspace attention bars and replaces panel readings with a small label. The low-space warning and the full desktop monitor remain available. It leaves Plasma notifications, application audio and the system tray alone. The mode ends when you toggle it off or close the last window using the decoration.
