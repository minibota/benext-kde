"""KDE tray names from plasma-nm and BlueDevil, including tooltip variants."""
from pathlib import Path
import runpy
import unittest
from xml.etree import ElementTree

NETWORK = runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools/status/network.py"))
STEPS = (0, 20, 40, 60, 80, 100)


class NetworkIcons(unittest.TestCase):
    def test_tray_and_tooltip_names(self):
        names = {
            "network-bluetooth", "network-bluetooth-activated", "network-bluetooth-activated-locked",
            "network-bluetooth-inactive", "bluetooth-active", "network-wireless-bluetooth",
            "network-wireless-hotspot", "network-flightmode-on", "network-flightmode-off",
            "network-unavailable", "network-vpn", "network-wireless-on", "network-wireless-off",
            "network-wireless-disconnected", "network-mobile-on", "network-mobile-off",
            "network-wired-activated", "network-wired-activated-locked", "network-wired-activated-limited",
            "network-wired-available", "network-mobile-available", "network-wireless-available",
            "network-connect", "network-disconnect",
        }
        for level in ("00", "20", "25", "40", "50", "60", "75", "80", "100"):
            names.update({f"network-wireless-{level}", f"network-wireless-{level}-connected",
                          f"network-wireless-connected-{level}"})
        for night in (False, True):
            items = list(NETWORK["artwork"](night))
            icons = dict(items)
            self.assertEqual(len(items), len(icons))
            self.assertIn("network-wired-symbolic", icons)
            self.assertIn("preferences-system-bluetooth-symbolic", icons)
            for name in names:
                self.assertEqual(icons[name], icons[name + "-symbolic"], name)
            # Every distinct drawing has exactly one canonical label in the gallery.
            labeled = [icons[name] for name in NETWORK["LABELS"]]
            self.assertCountEqual(labeled, set(icons.values()))

    def test_radio_states_and_readability(self):
        for night in (False, True):
            icons = dict(NETWORK["artwork"](night))
            wifi = [f"network-wireless-{n}{state}" for n in STEPS for state in ("", "-locked", "-limited")]
            mobile = [f"network-mobile-{n}{radio}{lock}" for n in STEPS for lock in ("", "-locked")
                      for radio in ("", "-gprs", "-edge", "-umts", "-hspa", "-hsdpa", "-hsupa", "-lte", "-5g")]
            for ids in (wifi, mobile):
                self.assertEqual(len({icons[name] for name in ids}), len(ids))
                for name in ids:
                    self.assertEqual(icons[name], icons[name + "-symbolic"])
            for name, glyph in icons.items():
                root = ElementTree.fromstring("<g>" + glyph + "</g>")
                self.assertIn("currentColor", glyph, name)
                self.assertIsNone(root.find(".//text"))
                for item in root.iter():
                    if item.get("stroke"):
                        self.assertGreaterEqual(float(item.attrib["stroke-width"]), 1.8, name)
