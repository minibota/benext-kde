"""Simulated XDG search paths. Never enumerate the test runner's desktop apps."""
from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from beryllium import audit


class LauncherAudit(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.data = self.root / "user"
        self.system = self.root / "system"
        self.flatpak = self.root / "flatpak/exports/share"
        self.snap = self.root / "snapd/desktop"

    def launcher(self, key, name, icon="", extra="", base=None):
        path = (base or self.data) / "applications" / (key + ".desktop")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"[Desktop Entry]\nType=Application\nName={name}\nIcon={icon}\n{extra}\n",
                        encoding="utf-8")
        return path

    def run_report(self):
        result = io.StringIO()
        with patch.dict(os.environ, XDG_DATA_DIRS=str(self.system)), \
                patch.object(audit, "EXPORTS", (self.flatpak, self.snap)), redirect_stdout(result):
            audit.report(self.data)
        return result.getvalue()

    def test_priority_visibility_groups_and_exports(self):
        self.launcher("masked", "System override", base=self.system)
        self.launcher("masked", "User override", extra="Hidden=true")
        self.launcher("other", "Other system override", base=self.system)
        self.launcher("other", "Internal", extra="NoDisplay=true")
        self.launcher("games/editor", "Duplicate", base=self.system)
        self.launcher("games-editor", "Editor", "kate", "OnlyShowIn=KDE;GNOME;")
        self.launcher("hidden", "Hidden", extra="NotShowIn=KDE;")
        self.launcher("gnome", "GNOME", extra="OnlyShowIn=GNOME;")
        self.launcher("action", "Direct", "konsole", "[Desktop Action Test]\nName=Extra\nIcon=missing")
        self.launcher("user-export", "Drive", "google-drive", base=self.data / "flatpak/exports/share")
        exported = self.launcher("com.microsoft.Edge", "Edge", "com.microsoft.Edge", base=self.flatpak)
        link = self.root / "outside.desktop"
        exported.rename(link)
        exported.symlink_to(link)
        self.launcher("snap", "Snap launcher", "/snap/fixed.svg", base=self.snap)
        result = self.run_report()
        self.assertIn("5 lanzadores", result)
        self.assertIn("incluido 4 · Por revisar 1", result)
        self.assertIn("Snap launcher", result)
        self.assertNotIn("override", result)

    def test_browser_generated_identifiers_and_brand_aliases(self):
        self.launcher("chrome-abcdefghijkl-Default", "ChatGPT", "chrome-abcdefghijkl-Default")
        self.launcher("msedge-abcd-Profile_1", "Chat de trabajo", "/private/fixed.svg",
                      'Exec=msedge --app="https://chat.google.com/room/example" %U')
        self.launcher("jetbrains-idea-251.12345", "IDE", "/opt/JetBrains/bin/brand.svg")
        self.launcher("strange", "PyCharm Professional Edition", "fixed-path")
        self.launcher("other", "Otro", "/opt/JetBrains/bin/goland.svg")
        self.launcher("browser", "Brave Browser", "/opt/relative.svg")
        self.launcher("browser2", "Vivaldi", "vivaldi-weird")
        self.launcher("browser3", "Otro navegador", "foreign-launcher-04", "StartupWMClass=msedge")
        self.launcher("browser4", "Opera Browser", "/snap/bin/op.svg")
        self.launcher("md.obsidian.Obsidian", "Notas", "")
        result = self.run_report()
        for name in ("chatgpt", "google-chat", "jetbrains-idea", "jetbrains-pycharm", "jetbrains-goland",
                     "brave-browser", "vivaldi", "microsoft-edge", "opera", "obsidian"):
            self.assertIn(f"«{name}»", result)
        self.assertIn("nombre no incluido «vivaldi-weird»", result)
        self.assertNotIn("/private", result)
        self.assertNotIn("example", result)

    def test_malformed_entries_and_private_text_are_safe(self):
        self.launcher("noexec", "Control\x1b[31m", "/home/alguien/private/icon.svg",
                      f"Exec=touch {self.root}/should-not-exist\nName[es]=/private/files")
        self.launcher("web", "No reconocido", "missing",
                      "Exec=browser --app=https://not-chatgpt.com.example/path\n"
                      "[Desktop Action Other]\nName=Google Chat")
        self.launcher("broken", "Unusable").write_bytes(b"\xff")
        self.launcher("link", "Non-app").write_text("[Desktop Entry]\nType=Link\nName=Link\n")
        self.launcher("big", "Oversized").write_bytes(b"x" * (audit.MAX_ENTRY + 1))
        before = {p: p.read_bytes() for p in self.root.rglob("*.desktop")}
        result = self.run_report()
        self.assertIn("noexec", result)
        self.assertIn("2 lanzadores", result)
        self.assertNotIn("sugerencia", result)
        self.assertNotIn("\x1b", result)
        self.assertNotIn("private", result)
        self.assertFalse((self.root / "should-not-exist").exists())
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*.desktop")})


if __name__ == "__main__":
    unittest.main()
