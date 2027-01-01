"""Offline checks for the public launcher and its source snapshot."""
from contextlib import redirect_stdout, redirect_stderr
import hashlib
import io
import os
from pathlib import Path
import shutil
import stat
import subprocess as sp
import sys
import tempfile
import unittest
from unittest.mock import patch, call
from zipfile import ZipFile, ZipInfo

import launch


HERE = Path(__file__).resolve().parent


class Launcher(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.enterContext(patch.object(launch, "PACKAGE_VERSION", self.root / "version"))
        env = patch.dict(os.environ, {"HOME": str(self.root), "PATH": os.environ["PATH"],
                                      "GIT_ALLOW_PROTOCOL": "file", "GIT_CONFIG_NOSYSTEM": "1"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(redirect_stderr(io.StringIO()))

    def check_mode(self, argv, expected, *, fresh=False):
        with patch.object(sys, "argv", ["BeNext.pyz", *argv]), patch.object(os, "geteuid", return_value=1000), \
             patch.object(launch, "payload", return_value=b"data"), \
             patch.object(launch, "unpack", return_value=self.root), \
             patch.object(launch, "session") as session, patch.object(launch, "dependencies") as deps, \
             patch.object(launch, "installer") as installer, \
             patch.object(launch, "output", side_effect=["BerylliumLight", "org.minibota.beryllium"]):
            if fresh:
                installer.side_effect = [sp.CalledProcessError(3, "install.py")] + [None] * (len(expected) - 1)
            launch.main()
            self.assertEqual(installer.call_args_list, [call(self.root, *args) for args in expected])
            self.assertEqual(session.call_count, int(not set(argv).intersection({"--dry-run", "--office", "--restore-office", "--login"})))
            if fresh:
                deps.assert_called_once_with(dry_run="--dry-run" in argv)
            elif "--fonts" in argv:
                deps.assert_called_once_with(fonts_only=True)
            else:
                deps.assert_not_called()

    def test_modes(self):
        default = [("Light", "--apply", "--fonts", "--office", "--dry-run"), ("Light", "--apply", "--fonts", "--office")]
        self.check_mode([], [("--update",), *default], fresh=True)
        self.check_mode([], [("--update",)])
        self.check_mode(["--update"], [("--update",)])
        self.check_mode(["--update", "--dry-run"], [("--update", "--dry-run")])
        self.check_mode(["--dry-run"], [("--update", "--dry-run")])
        for variant in ("Light", "Dark"):
            self.check_mode(["--switch", variant], [("--switch", variant, "--office")])
            self.check_mode(["--office", variant], [("--office", variant)])
        self.check_mode(["--office"], [("--office", "auto")])
        self.check_mode(["--office", "--dry-run"], [("--office", "auto", "--dry-run")])
        self.check_mode(["--restore-office"], [("--restore-office",)])
        self.check_mode(["--login"], [("--login-only", "auto")])
        self.check_mode(["--login", "sddm", "--dry-run"], [("--login-only", "sddm", "--dry-run")])
        self.check_mode(["--merge-panels"], [("--layout", "--merge-panels")])
        self.check_mode(["--refresh-panels"], [("--refresh-panels",)])
        self.check_mode(["--refresh-ui"], [("--refresh-ui",)])
        self.check_mode(["--refresh-ui", "--dry-run"], [("--refresh-ui", "--dry-run")])
        self.check_mode(["--restore-panel-fonts"], [("--restore-panel-fonts",)])
        self.check_mode(["--refresh-panels", "--fonts"], [("--refresh-panels", "--fonts")])
        self.check_mode(["--fonts"], [("--fonts",)])
        self.check_mode(["--restore-fonts"], [("--restore-fonts",)])
        self.check_mode(["--panels"], [("--layout",)])
        self.check_mode(["--restore-panels"], [("--restore-layout",)])
        self.check_mode(["--restore"], [("--restore",)])
        self.check_mode(["--dry-run"], [("--update", "--dry-run"),
                                         ("Light", "--apply", "--layout", "--fonts", "--office", "--dry-run")],
                        fresh=True)

    def test_failed_or_explicit_update_never_installs(self):
        for code, explicit in [(1, False), (2, False), (3, True), (1, True)]:
            with patch.object(launch, "installer", side_effect=sp.CalledProcessError(code, "update")) as run, \
                 patch.object(launch, "dependencies") as deps, self.assertRaises((RuntimeError, sp.CalledProcessError)):
                try:
                    launch.install_or_update(self.root, update_only=explicit)
                finally:
                    run.assert_called_once_with(self.root, "--update")
                    deps.assert_not_called()

    def test_existing_native_preflight(self):
        state = self.root / ".local/state/beryllium"
        state.mkdir(parents=True)
        (state / "appearance.json").write_text('{"WidgetStyle":"Breeze","library":"breeze"}')
        with patch.object(launch, "installer") as installer, patch.object(launch, "dependencies") as deps:
            launch.install_or_update(self.root)
            deps.assert_called_once_with(dry_run=False)
            self.assertEqual(installer.call_args_list, [call(self.root, "--update", "--dry-run"),
                                                       call(self.root, "--update")])

    def test_dependency_exit_code_is_not_an_install_request(self):
        state = self.root / ".local/state/beryllium"
        state.mkdir(parents=True)
        (state / "native.json").write_text("{}")
        with patch.object(launch, "installer") as installer, \
                patch.object(launch, "dependencies", side_effect=sp.CalledProcessError(3, "dnf")), \
                patch.object(launch, "appearance") as reset, self.assertRaises(sp.CalledProcessError):
            try:
                launch.install_or_update(self.root)
            finally:
                installer.assert_called_once_with(self.root, "--update", "--dry-run")
                reset.assert_not_called()

    def test_job_status_only(self):
        with patch.dict(os.environ, KONSOLE_DBUS_SERVICE=":1.55", KONSOLE_DBUS_SESSION="/Sessions/3"), \
                patch.object(launch.shutil, "which", return_value="/usr/bin/gdbus"), \
                patch.object(sp, "call", return_value=2) as job, patch.object(sp, "run") as signal:
            self.assertEqual(launch.run_job(["make", "test"]), 2)
            job.assert_called_once_with(["make", "test"])
            self.assertEqual(signal.call_args.args[0][-3:], [":1.55", "/Sessions/3", "2"])
            self.assertNotIn("make", str(signal.call_args))

    def test_dependencies_by_distribution(self):
        for distro, manager, compiler, font in (
                ("fedora", "dnf", "gcc-c++", "google-noto-sans-mono-vf-fonts"),
                ("debian", "apt-get", "build-essential", "fonts-noto-mono"),
                ("ubuntu", "apt-get", "build-essential", "fonts-noto-mono")):
            with self.subTest(distro=distro), \
                    patch.object(launch.platform, "freedesktop_os_release", return_value={"ID": distro}), \
                    patch.object(launch.shutil, "which", return_value="/usr/bin/test"), \
                    patch.object(launch, "output", return_value="Noto Sans"), \
                    patch.object(launch, "installed", side_effect=lambda _, p: p not in (compiler, font)), \
                    patch.object(launch, "run") as run:
                launch.dependencies(dry_run=True)
                run.assert_not_called()
                launch.dependencies()
                run.assert_called_once_with(["sudo", manager, "install", compiler, font])
        with patch.object(launch, "package_manager", return_value=None), \
                patch.object(launch, "missing_fonts", return_value=[]), \
                patch.object(launch.shutil, "which", return_value="cmake"), patch.object(launch, "run") as run:
            launch.dependencies()
            run.assert_not_called()

    def test_packaged_plugins_need_runtime_but_no_compiler(self):
        launch.PACKAGE_VERSION.write_text(launch.VERSION)
        for manager in ("apt-get", "dnf"):
            with self.subTest(manager=manager), \
                    patch.object(launch, "package_manager", return_value=manager), \
                    patch.object(launch, "missing_fonts", return_value=["test-font"]), \
                    patch.object(launch.shutil, "which", return_value="/usr/bin/test"), \
                    patch.object(launch, "installed", return_value=False), \
                    patch.object(launch, "run") as run:
                launch.dependencies()
                run.assert_called_once_with(["sudo", manager, "install", *launch.RUNTIME[manager], "test-font"])

    def test_debian_query_requires_installed_status(self):
        for state in ("installed", "unpacked", "config-files", ""):
            with patch.object(sp, "run", return_value=sp.CompletedProcess([], 0, stdout=state)):
                self.assertEqual(launch.installed("apt-get", "cmake"), state == "installed")

    def test_options_are_exclusive_and_explicit(self):
        for argv in (["--update", "--switch", "Dark"], ["--update", "--fonts"], ["--update", "--office"],
                     ["--pub"], ["--publish"], ["--publish-only"], ["--switch", "Unknown"], ["--office", "Classic"],
                     ["--login", "--office"], ["--restore-office", "--office"], ["--office", "--fonts"],
                     ["--refresh-ui", "--fonts"], ["--dry-run", "--restore-panel-fonts"],
                     ["--switch", "Dark", "--fonts"], ["--panels", "--restore"]):
            with patch.object(sys, "argv", ["launcher", *argv]), self.assertRaises(SystemExit) as result:
                launch.main()
            self.assertEqual(result.exception.code, 2)

    def test_bad_snapshot(self):
        app = self.root / "bad.pyz"
        with ZipFile(app, "w") as archive:
            archive.writestr(launch.SOURCE, b"tampered")
        with patch.object(sys, "argv", [str(app)]), self.assertRaisesRegex(RuntimeError, "failed verification"):
            launch.payload()

    def test_unpack_rejects_bad_entries_before_writing(self):
        for name, mode in (("../outside", 0o100644), ("/absolute", 0o100644), ("links/out", 0o120777),
                           ("nested/./file", 0o100644), (".git/config", 0o100644), ("nested\\file", 0o100644)):
            with self.subTest(name=name):
                data = io.BytesIO()
                with ZipFile(data, "w") as archive:
                    archive.comment = launch.REV.encode()
                    for path, permissions in (("install.py", 0o100644), (name, mode)):
                        item = ZipInfo(path)
                        item.external_attr = permissions << 16
                        archive.writestr(item, b"sample")
                with self.assertRaisesRegex(RuntimeError, "Invalid file"):
                    launch.unpack(self.root, data.getvalue())
                self.assertEqual(list(self.root.iterdir()), [])

    def make_repository(self):
        repo = self.root / "source"
        repo.mkdir()

        def git(*args):
            return sp.check_output(["git", "-c", "user.name=Tester", "-c", "user.email=test@example.invalid",
                                    *args], cwd=repo, text=True).strip()

        git("init", "--quiet", "-b", "main")
        (repo / "private.txt").write_text("outside the release tree")
        git("add", "private.txt")
        git("commit", "-qm", "Base")
        self.base = git("rev-parse", "HEAD")
        (repo / "private.txt").unlink()
        scripts = repo / "tools/release"
        scripts.mkdir(parents=True)
        for name in ("launch.py", "pack.sh"):
            shutil.copyfile(HERE / name, scripts / name)
        (repo / "CMakeLists.txt").write_text(f"project(BeNext VERSION {launch.VERSION} LANGUAGES CXX)\n")
        (repo / "install.py").write_text('import sys\nprint("stub", *sys.argv[1:])\n'
                                        'if "--update" in sys.argv: sys.exit(3)\n')
        (repo / "file.bin").write_bytes(b"\x00\x01\xff")
        git("add", "-A")
        git("commit", "-qm", "Release")
        self.rev = git("rev-parse", "HEAD")
        detached = self.root / "checkout"
        git("clone", "--quiet", "--depth=1", repo.as_uri(), str(detached))
        sp.run(["git", "checkout", "--detach", "--quiet", self.rev], cwd=detached, check=True)
        (detached / "untracked").write_text("outside the release tree")
        (detached / "install.py").write_text('raise RuntimeError("uncommitted")')
        (detached / "tools/release/launch.py").write_text('raise RuntimeError("dirty launcher")')
        return detached

    def test_pack_detached_and_offline(self):
        repo = self.make_repository()
        output = self.root / "output"
        command = ["bash", str(HERE / "pack.sh"), str(repo), str(output)]
        rejected = sp.run([*command, self.base], capture_output=True)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertFalse(output.exists())
        sp.run([*command, self.rev], capture_output=True, check=True)
        self.assertEqual({p.name for p in output.iterdir()}, {"BeNext.pyz", "SHA256SUMS"})
        app = output / "BeNext.pyz"
        digest = hashlib.sha256(app.read_bytes()).hexdigest()
        self.assertEqual((output / "SHA256SUMS").read_text(), digest + "  BeNext.pyz\n")
        with ZipFile(app) as archive:
            self.assertEqual(archive.namelist(), ["__main__.py", launch.SOURCE])
            self.assertIn(self.rev, archive.read("__main__.py").decode())
            with ZipFile(io.BytesIO(archive.read(launch.SOURCE))) as source:
                self.assertEqual(source.comment.decode(), self.rev)
                self.assertEqual(source.read("file.bin"), b"\x00\x01\xff")
                self.assertTrue(all(stat.S_ISREG(f.external_attr >> 16) for f in source.infolist()))
                self.assertNotIn("private.txt", source.namelist())
                self.assertNotIn("untracked", source.namelist())
                self.assertFalse(any(name.startswith(".git/") for name in source.namelist()))
        with patch.dict(os.environ, TZ="Pacific/Honolulu"):
            sp.run([*command, self.rev], capture_output=True, check=True)
        self.assertEqual(hashlib.sha256(app.read_bytes()).hexdigest(), digest)
        with patch.dict(os.environ, PATH=""):
            def run(*args):
                return sp.check_output([sys.executable, "-I", str(app), *args], text=True)
            self.assertEqual(run("--version").strip(), f"BeNext KDE {launch.VERSION} ({self.rev})")
            help_text = run("--help")
            self.assertIn("--switch", help_text)
            self.assertNotIn("--publish", help_text)
            self.assertIn("stub Light --apply --layout --fonts --office --dry-run", run("--dry-run"))


if __name__ == "__main__":
    unittest.main()
