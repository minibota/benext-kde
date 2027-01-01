"""Small, isolated checks for both binary package formats. CI also builds real plugins."""
from pathlib import Path
import shutil
import subprocess as sp
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "tools/native/build.sh"


class NativePackages(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)

    def shell(self, body, *args, check=True):
        return sp.run(["bash", "-c", 'source "$1" && shift\n' + body, "bash", str(SCRIPT), *args],
                      cwd=self.work, text=True, capture_output=True, check=check)

    def test_build_target_must_match_distribution_and_architecture(self):
        for target in ("deb debian 13 x86_64", "rpm fedora 44 x86_64"):
            self.shell('select_target "$@"', *target.split())
        for wrong in ("deb ubuntu 26.04 x86_64", "rpm fedora 44 aarch64",
                      "deb fedora 44 x86_64", "rpm fedora 43 x86_64"):
            with self.subTest(wrong=wrong):
                result = self.shell('select_target "$@"', *wrong.split(), check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Build deb on Debian", result.stderr)

    def test_first_install_protects_manual_plugins_and_broken_symlinks(self):
        for fmt, fresh, upgrade in (("deb", "install", "upgrade"), ("rpm", "1", "2")):
            with self.subTest(format=fmt):
                guard = self.shell("""
                    decoration="$PWD/decoration.so"
                    style="$PWD/style.so"
                    marker="$PWD/version"
                    preinstall "$1"
                """, fresh).stdout

                def run_guard(action):
                    return sp.run(["sh", "-c", guard, "guard", action], text=True, capture_output=True)

                self.assertEqual(run_guard(fresh).returncode, 0)
                for name in ("decoration.so", "style.so", "version"):
                    path = self.work / name
                    path.write_text("custom")
                    conflict = run_guard(fresh)
                    self.assertNotEqual(conflict.returncode, 0)
                    self.assertIn(str(path), conflict.stderr)
                    self.assertEqual(path.read_text(), "custom")
                    self.assertEqual(run_guard(upgrade).returncode, 0)
                    path.unlink()
                    path.symlink_to("missing")
                    self.assertNotEqual(run_guard(fresh).returncode, 0)
                    self.assertTrue(path.is_symlink())
                    path.unlink()

    @unittest.skipUnless(shutil.which("dpkg-deb"), "Install dpkg-deb to exercise the DEB format")
    def test_debian_archive_metadata_and_included_files(self):
        # Build a real archive from fixture bytes. The CI package job invokes
        # dpkg-shlibdeps with the actual Qt libraries in the target distribution.
        self.shell("""
            select_target deb debian 13 x86_64
            work="$PWD"
            stage="$work/stage"
            check="$work/extracted"
            version=2.3.4
            for file in "$decoration" "$style" "$marker" "$license"; do
                mkdir -p "$stage${file%/*}"
                printf 'fixture' >"$stage$file"
            done
            dpkg-shlibdeps() {
                test "$*" = "-O $stage$decoration $stage$style" || return 1
                echo 'shlibs:Depends=libkdecorations3-6, libqt6widgets6 (>= 6.7.0)'
            }
            build_deb
            dpkg-deb --control "$package" control
        """)
        package = self.work / "benext-native_2.3.4-1+deb13_amd64.deb"
        self.assertTrue(package.is_file())
        control = (self.work / "control/control").read_text()
        self.assertIn("Depends: libkdecorations3-6, libqt6widgets6 (>= 6.7.0)", control)
        self.assertIn("Architecture: amd64", control)
        guard = self.work / "control/preinst"
        self.assertTrue(guard.stat().st_mode & 0o111)
        self.assertIn("org.minibota.beryllium.so", guard.read_text())
        extracted = self.work / "extracted"
        plugins = "usr/lib/x86_64-linux-gnu/qt6/plugins/"
        self.assertEqual({str(p.relative_to(extracted)) for p in extracted.rglob("*") if p.is_file()},
                         {plugins + "org.kde.kdecoration3/org.minibota.beryllium.so",
                          plugins + "styles/berylliumstyle.so", "usr/share/benext-native/version",
                          "usr/share/doc/benext-native/copyright"})
