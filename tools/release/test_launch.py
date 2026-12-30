"""Offline launcher checks. All Git data, desktop commands and GitHub replies are local fixtures."""
from contextlib import redirect_stdout, redirect_stderr
import io
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import unittest
from unittest.mock import patch, call
from zipfile import ZipFile

import launch


HERE = Path(__file__).resolve().parent


class Launcher(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        env = patch.dict(os.environ, {"HOME": str(self.root), "PATH": os.environ["PATH"],
                                      "GIT_ALLOW_PROTOCOL": "file", "GIT_CONFIG_NOSYSTEM": "1"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(redirect_stderr(io.StringIO()))

    def check_mode(self, argv, expected, *, desktop=True, full=False, publish=False):
        with patch.object(sys, "argv", ["BeNext.pyz", *argv]), patch.object(os, "geteuid", return_value=1000), \
             patch.object(launch, "payload", return_value=b"data"), \
             patch.object(launch, "checkout", return_value=self.root), \
             patch.object(launch, "session") as session, patch.object(launch, "packages") as packages, \
             patch.object(launch, "missing_fonts", return_value=[]), \
             patch.object(launch, "installer") as installer, patch.object(launch, "publish") as publisher, \
             patch.object(launch, "output", side_effect=["BerylliumLight", "org.minibota.beryllium"]):
            launch.main()
            self.assertEqual(installer.call_args_list, [call(self.root, *args) for args in expected])
            self.assertEqual(session.call_count, int(desktop))
            self.assertEqual(publisher.call_args_list, [call(self.root)] if publish else [])
            if "--dry-run" in argv:
                packages.assert_not_called()
            else:
                packages.assert_called_once_with(launch.PACKAGES if full else [])

    def test_modes(self):
        default = [("Light", "--apply", "--fonts", "--dry-run"), ("Light", "--apply", "--fonts"), ("--layout",)]
        self.check_mode([], default, full=True)
        self.check_mode(["--merge-panels"], [("--layout", "--merge-panels")])
        self.check_mode(["--refresh-panels"], [("--refresh-panels",)])
        self.check_mode(["--refresh-panels", "--fonts"], [("--refresh-panels", "--fonts")])
        self.check_mode(["--fonts"], [("--fonts",)])
        self.check_mode(["--restore-fonts"], [("--restore-fonts",)])
        self.check_mode(["--panels"], [("--layout",)])
        self.check_mode(["--restore-panels"], [("--restore-layout",)])
        self.check_mode(["--restore"], [("--restore",)])
        self.check_mode(["--dry-run"], [("Light", "--apply", "--layout", "--fonts", "--dry-run")], desktop=False)
        self.check_mode(["--publish"], default, full=True, publish=True)
        self.check_mode(["--publish-only"], [], desktop=False, publish=True)

    def test_options_are_exclusive_and_explicit(self):
        for argv in (["--pub"], ["--publish", "--dry-run"], ["--publish-only", "--merge-panels"]):
            with patch.object(sys, "argv", ["launcher", *argv]), self.assertRaises(SystemExit) as result:
                launch.main()
            self.assertEqual(result.exception.code, 2)

    def test_bad_bundle(self):
        app = self.root / "bad.pyz"
        with ZipFile(app, "w") as archive:
            archive.writestr(launch.BUNDLE, b"tampered")
        with patch.object(sys, "argv", [str(app)]), self.assertRaisesRegex(RuntimeError, "failed verification"):
            launch.payload()

    def make_repository(self):
        repo = self.root / "source"
        repo.mkdir()

        def git(*args):
            return sp.check_output(["git", "-c", "user.name=Tester", "-c", "user.email=test@example.invalid",
                                    *args], cwd=repo, text=True).strip()

        git("init", "--quiet", "-b", "main")
        (repo / "install.py").write_text('import sys\nprint("stub", *sys.argv[1:])\n')
        git("add", "install.py")
        git("commit", "-qm", "Base")
        self.base = git("rev-parse", "HEAD")
        (repo / "file.bin").write_bytes(b"\x00\x01\xff")
        git("add", "file.bin")
        git("commit", "-qm", "Release")
        self.rev = git("rev-parse", "HEAD")
        git("checkout", "-qb", "side", self.base)
        (repo / "unrelated").write_text("extra branch")
        git("add", "unrelated")
        git("commit", "-qm", "Another branch")
        self.side = git("rev-parse", "HEAD")
        (repo / "install.py").write_text('raise RuntimeError("uncommitted")')
        return repo

    def test_pack_uses_main_and_offline_dry_run(self):
        repo = self.make_repository()
        output = self.root / "output"
        command = ["bash", str(HERE / "pack.sh"), str(repo), str(output)]
        rejected = sp.run([*command, self.side], capture_output=True)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertFalse(output.exists())
        sp.run([*command, self.rev], capture_output=True, check=True)
        app = output / f"BeNext-{launch.VERSION}.pyz"
        with ZipFile(app) as archive:
            self.assertEqual(archive.read(launch.BUNDLE), (output / launch.BUNDLE).read_bytes())
            self.assertIn(self.rev, archive.read("__main__.py").decode())
        with ZipFile(output / f"benext-kde-{launch.VERSION}.zip") as archive:
            self.assertEqual(archive.read("benext-kde/file.bin"), b"\x00\x01\xff")
            self.assertNotIn("benext-kde/unrelated", archive.namelist())
        if os.geteuid() != 0:
            dry = sp.check_output([sys.executable, "-I", str(app), "--dry-run"], text=True)
            self.assertIn("stub Light --apply --layout --fonts --dry-run", dry)

    def test_publish_is_fast_forward_only(self):
        repo = self.make_repository()
        target = dict(full_name=launch.FULL, owner=dict(id=1483356), visibility="public", default_branch="main",
                      fork=False, archived=False)
        account = dict(login="minibota", id=1483356)
        address = "repos/" + launch.FULL
        state = dict(sha=self.base)
        pushes = []
        real_run = sp.run

        def api(endpoint):
            return {"user": account, address: target, address + "/git/ref/heads/main": {"object": state}}[endpoint]

        def run(cmd, *args, **kwargs):
            if cmd == ["gh", "auth", "status", "--hostname", "github.com"]:
                return sp.CompletedProcess(cmd, 0)
            if cmd[:5] == ["git", "-c", "push.followTags=false", "merge-base", "--is-ancestor"]:
                return real_run(cmd, *args, **kwargs)
            if "ls-remote" in cmd:
                return sp.CompletedProcess(cmd, 0, state["sha"] + "\trefs/heads/main\n")
            if "push" in cmd:
                self.assertEqual(cmd[cmd.index("push"):], ["push", "--no-follow-tags", launch.URL + ".git",
                                                          self.rev + ":refs/heads/main"])
                pushes.append(cmd)
                state["sha"] = self.rev
                return sp.CompletedProcess(cmd, 0)
            raise AssertionError(f"Unexpected process: {cmd!r}")

        with patch.object(launch, "api", api), patch.object(sp, "run", run), \
             patch.object(launch.shutil, "which", return_value="gh"), \
             patch.object(launch, "BASE", self.base), patch.object(launch, "REV", self.rev):
            launch.publish(repo)
            launch.publish(repo)
            self.assertEqual(len(pushes), 1)
            for sha in (self.side, "a" * 40):
                state["sha"] = sha
                with self.assertRaisesRegex(RuntimeError, "incompatible"):
                    launch.publish(repo)
            state["sha"] = self.base
            with patch.dict(target, visibility="private"), self.assertRaisesRegex(RuntimeError, "destination"):
                launch.publish(repo)
            with patch.dict(account, login="other"), self.assertRaisesRegex(RuntimeError, "minibota"):
                launch.publish(repo)
            with patch.object(launch, "output", return_value=""), self.assertRaisesRegex(RuntimeError, "changed"):
                launch.publish(repo)
            self.assertEqual(len(pushes), 1)


if __name__ == "__main__":
    unittest.main()
