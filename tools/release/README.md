# Build the standalone Fedora launcher

From a trusted checkout with the complete Git history, review the local `main` branch and build into a directory outside the repository. The Python launcher embeds the full history reachable from that branch. Keep private commits, personal configuration and credentials out of the branch.

```sh
python3 -B tools/release/test_launch.py -v
bash tools/release/pack.sh . ../benext-dist "$(git rev-parse refs/heads/main)"
```

The packager verifies the Git bundle, compares every source ZIP entry with the committed blob and prints SHA-256 checksums. Inspect the console output before distributing the files. A clean checkout ensures the launcher template matches the code being packaged.

## Use the launcher

Run as your regular user in a Fedora KDE session. The default installation offers to install missing RPM dependencies, builds the native plugins, applies Light with Noto fonts and requests the standard two-panel layout. The [source installer](../../docs/INSTALL.md) gives finer control over the individual steps.

```sh
cd ../benext-dist
python3 BeNext-0.8.2.pyz --help
python3 BeNext-0.8.2.pyz --dry-run
python3 BeNext-0.8.2.pyz
```

The following actions are independent of the full installation.

| Goal | Launcher option |
| --- | --- |
| Refresh an existing BeNext setup and match the preview fonts | `--refresh-panels --fonts` |
| Refresh the widgets and panel styling while keeping your fonts | `--refresh-panels` |
| Install the standard panels | `--panels` |
| Add the missing widgets to an existing top panel | `--merge-panels` |
| Apply or restore just the fonts | `--fonts` or `--restore-fonts` |
| Undo the installed layout or merged widgets | `--restore-panels` |
| Restore saved desktop settings | `--restore` |

## Publishing

Publishing is an explicit maintainer operation. The launcher checks the signed-in GitHub CLI account, public repository identity and remote history. It can only fast-forward the upstream `main` branch from a compatible revision in the verified bundle. It never force-pushes, creates repositories or publishes tags.

Use `--publish-only` for publication without desktop changes. The combined `--publish` command attempts both installation and publication independently. A local desktop error does not cancel the requested publication.
