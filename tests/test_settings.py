"""Protect desktop-entry coverage without depending on a running Plasma session."""
from pathlib import Path
import runpy
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
MODULE = runpy.run_path(str(ROOT / "tools/icons/settings.py"))
SETTINGS, LABELS = MODULE["SETTINGS"], MODULE["LABELS"]

# Distinct Icon values in the 24 categories and 69 KCM entries examined
# in the Debian 13 Plasma 6.3 packages. Some entries share a design.
CATEGORIES = set("""
applications-all preferences-desktop preferences-desktop-default-applications
preferences-desktop-display preferences-desktop-font preferences-desktop-keyboard
preferences-desktop-locale preferences-desktop-mouse preferences-desktop-multimedia
preferences-desktop-peripherals preferences-desktop-search preferences-desktop-theme-global
preferences-desktop-touchscreen preferences-desktop-user preferences-security preferences-system
preferences-system-disks preferences-system-login preferences-system-network
preferences-system-network-connection preferences-system-windows
""".split())

OTHER_MODULES = set("""
battery emblem-music-symbolic flatpak-discover input-keyboard-virtual krunner ktip
plasma-search preferences-desktop-accessibility preferences-desktop-activities
preferences-desktop-baloo preferences-desktop-color preferences-desktop-cursors
preferences-desktop-display-randr preferences-desktop-effects preferences-desktop-feedback
preferences-desktop-font-installer preferences-desktop-gaming preferences-desktop-icons
preferences-desktop-keyboard-shortcut preferences-desktop-notification-bell
preferences-desktop-plasma-theme preferences-desktop-sound preferences-desktop-tablet
preferences-desktop-theme-applications preferences-desktop-theme-windowdecorations
preferences-desktop-touchpad preferences-desktop-user-password preferences-desktop-virtual
preferences-desktop-wallpaper preferences-devices-printer preferences-kde-connect
preferences-security-firewall preferences-smart-status preferences-system-bluetooth
preferences-system-network-proxy preferences-system-power-management
preferences-system-session-services preferences-system-splash preferences-system-tabbox
preferences-system-time preferences-system-users preferences-system-windows-actions
preferences-web-browser-shortcuts redshift-status-on system-file-manager system-log-out
system-run system-software-update tools-check-spelling user-trash xorg
""".split())


class SettingsIcons(unittest.TestCase):
    def test_category_and_module_coverage(self):
        names = [name for row in SETTINGS for name in row.split()]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(set(LABELS), {row.split()[0] for row in SETTINGS})
        self.assertTrue(all(label.strip() for label in LABELS.values()))
        self.assertTrue({"kcm_lookandfeel", "kcm_kscreen", "kcm_bluetooth",
                         "settings-appearance", "settings-network"} <= set(names))
        for theme in ("Beryllium", "BerylliumDark"):
            root = ROOT / "icons" / theme
            installed = {f.stem for f in root.glob("*/*/*.svg")}
            self.assertFalse((CATEGORIES | OTHER_MODULES) - installed)
            for family in ("compact", "scalable"):
                files = {f.stem for f in (root / "apps" / family).glob("*.svg")}
                self.assertFalse(set(names) - files)

    def test_smooth_edges_and_small_size_tier(self):
        for theme in ("Beryllium", "BerylliumDark"):
            root = ROOT / "icons" / theme / "apps"
            for name in LABELS:
                for family, size in (("compact", "24"), ("scalable", "96")):
                    with self.subTest(theme=theme, name=name, family=family):
                        svg = ElementTree.parse(root / family / (name + ".svg")).getroot()
                        self.assertEqual(svg.get("width"), size)
                        self.assertEqual(svg.get("stroke-linecap"), "round")
                        self.assertEqual(svg.get("stroke-linejoin"), "round")
                        # Ground shadows are decorative and disappear in the small tier.
                        self.assertEqual(bool(svg.findall("{*}ellipse")), family == "scalable")
