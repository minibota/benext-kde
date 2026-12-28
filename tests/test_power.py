"""Check the charge/profile lookup grid used by WorkspaceComponents.BatteryIcon."""
from pathlib import Path
import runpy
import unittest
from xml.etree import ElementTree

POWER = runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools/status/power.py"))


class PowerIcons(unittest.TestCase):
    def test_all_charge_levels_and_profiles_remain_distinct(self):
        for night in (False, True):
            icons = dict(POWER["artwork"](night))
            seen = set()
            for suffix in ("", "-charging"):
                for profile in ("", "-profile-powersave", "-profile-balanced", "-profile-performance"):
                    for level in range(0, 101, 10):
                        name = f"battery-{level:03d}{suffix}{profile}"
                        shape = icons[name]
                        self.assertEqual(shape, icons[name + "-symbolic"])
                        self.assertNotIn(shape, seen, name)
                        seen.add(shape)
                        # The fill grows independently of profile symbols and charging.
                        cell = ElementTree.fromstring(f"<g>{shape}</g>")
                        bars = [el for el in cell.findall("rect") if el.get("rx") == ".75"]
                        self.assertEqual(len(bars), int(level > 0))
                        if bars:
                            h = float(bars[0].get("height"))
                            self.assertAlmostEqual(h, 11 * level / 100)
                            self.assertAlmostEqual(h + float(bars[0].get("y")), 19.1)

    def test_accessories_profiles_and_brightness(self):
        expected = {
            "battery-missing", "battery-ups", "phone-battery", "input-gaming-battery",
            "audio-headphones-battery", "audio-headset-battery", "input-keyboard-battery",
            "input-mouse-battery", "preferences-system-bluetooth-battery", "brightness-high",
            "brightness-low", "video-display-brightness", "input-keyboard-color",
            "input-keyboard-brightness", "speedometer", "battery-profile-performance",
            "battery-profile-powersave", "battery-profile-balanced", "ac-adapter",
            "system-suspend-inhibited", "system-suspend-uninhibited",
        }
        for night in (False, True):
            pairs = list(POWER["artwork"](night))
            icons = dict(pairs)
            self.assertEqual(len(pairs), len(icons))
            self.assertEqual(set(icons.values()), {icons[k] for k in POWER["LABELS"]})
            for name in expected:
                self.assertEqual(icons[name], icons[name + "-symbolic"])
            for fragment in set(icons.values()):
                group = ElementTree.fromstring(f"<g>{fragment}</g>")
                for node in group.iter():
                    if "stroke" in node.attrib:
                        self.assertGreaterEqual(float(node.get("stroke-width")), 2.0)
            for name, level in (("empty", 0), ("caution", 10), ("low", 40), ("good", 70), ("full", 100)):
                for suffix in ("", "-charging"):
                    self.assertEqual(icons["battery-" + name + suffix], icons[f"battery-{level:03d}" + suffix])
