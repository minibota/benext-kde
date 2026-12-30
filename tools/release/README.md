# BeNext KDE installer

## Verify the download

Download [BeNext.pyz](https://github.com/minibota/benext-kde/releases/latest/download/BeNext.pyz) and [SHA256SUMS](https://github.com/minibota/benext-kde/releases/latest/download/SHA256SUMS) from the same [GitHub release](https://github.com/minibota/benext-kde/releases/latest). Open Konsole in the folder containing both files.

```sh
sha256sum --check SHA256SUMS
```

Continue when the check reports `BeNext.pyz: OK`. If it fails, discard the download and get both files from the same release again.

## Use the launcher

Run as a regular user on Fedora KDE with a writable `/usr`. The launcher includes a snapshot of the release source. Installation uses Python 3 and the system package manager. You can run the version check and dry run without a Plasma session.

```sh
python3 BeNext.pyz --version
python3 BeNext.pyz --dry-run
python3 BeNext.pyz
```

The default installation offers to install missing RPM dependencies, builds the native plugins, applies Light with Noto fonts and requests the standard [panel layout](../../docs/PANELS.md). Dark is installed alongside Light. Close LibreOffice before setup or switching variants. The launcher automatically selects the matching [LibreOffice theme and icons](../../office/README.md) when a compatible installation is available. Sign out and back in to reload Plasma. The [source installer](../../docs/INSTALL.md) lets you select individual components.

Each option below runs independently of the full installation. Use `python3 BeNext.pyz --help` for the complete list.

| Goal | Launcher option |
| --- | --- |
| Switch the active theme | `--switch Light` or `--switch Dark` |
| Match LibreOffice to the active BeNext variant | `--office` |
| Set only LibreOffice to Light or Dark | `--office Light` or `--office Dark` |
| Restore the previous LibreOffice appearance | `--restore-office` |
| Install [login assets](../../docs/INSTALL.md#login-screen) for manual selection | `--login auto`, `--login sddm`, `--login plasmalogin` or `--login both` |
| Apply the panel layout | `--panels` |
| Add missing widgets to an existing layout | `--merge-panels` |
| Update panels and widgets in place | `--refresh-panels` |
| Update installed window control icons and [Plasma and clock fonts](../../docs/PANELS.md#task-labels-and-clock) | `--refresh-ui` |
| Restore the previous Plasma and clock fonts | `--restore-panel-fonts` |
| Apply or restore desktop fonts | `--fonts` or `--restore-fonts` |
| Undo the installed layout or merged widgets | `--restore-panels` |
| Restore saved desktop settings | `--restore` |

Use `--dry-run` on its own or with `--refresh-ui`, `--office`, `--restore-office` or `--login`. You can combine `--fonts` with `--refresh-panels`. Run the other actions separately.

## Update from a previous release

Download the new installer and checksum together. After verification, run `python3 BeNext.pyz --version` to confirm the version and source commit. For the 0.8.3 changes, run `--refresh-ui` in your Plasma session, then close LibreOffice and run `--office` if you use it. These actions preserve the layout. Use the [source upgrade instructions](../../docs/INSTALL.md#upgrading) to replace previously installed native plugins.

## Build from a commit

Run the following commands at the root of a trusted Git checkout with Bash, Python 3 and Git. The output directory must be outside the repository.

```sh
python3 -B tools/release/test_launch.py -v
bash tools/release/pack.sh . ../benext-dist "$(git rev-parse HEAD)"
cd ../benext-dist
sha256sum --check SHA256SUMS
python3 BeNext.pyz --version
python3 BeNext.pyz --dry-run
```

The packager checks each file against the selected commit and writes `BeNext.pyz` and `SHA256SUMS`. It includes the source, licenses and documentation. Git history, local changes and untracked files stay out of the archive. Fixed ZIP metadata makes it possible to compare independent builds of the same revision.

## Publish a release

The [release workflow](../../.github/workflows/release.yml) runs on the upstream `main` branch. Keep the version consistent across CMake, the launcher, component metadata, generators and the LibreOffice extension. Record the hashes of superseded user assets in [previous.json](../../beryllium/previous.json) and test an upgrade from the previous release.

Add release notes in `tools/release/notes/<version>.md`. To publish on push, the commit that adds the notes must have the exact subject `Release BeNext KDE <version>`. The workflow also supports manual dispatch with the version number.

The workflow checks the version, tests the launcher, builds from the triggering commit and publishes the installer and checksum under the tag `v<version>`. It refuses to overwrite an existing tag. Keep the two asset names stable so links to the latest release work across versions.
