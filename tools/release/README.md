# BeNext KDE installer

## Verify the download

Download [BeNext.pyz](https://github.com/minibota/benext-kde/releases/latest/download/BeNext.pyz) and [SHA256SUMS](https://github.com/minibota/benext-kde/releases/latest/download/SHA256SUMS) from the same [GitHub release](https://github.com/minibota/benext-kde/releases/latest). Open Konsole in the folder containing both files.

```sh
sha256sum --check SHA256SUMS
```

Continue when the check reports `BeNext.pyz: OK`. If it fails, discard the download and get both files from the same release again.

The [standalone components](../store/README.md) and [prebuilt plugins](../native/README.md) use a separate [PACKAGES.sha256](https://github.com/minibota/benext-kde/releases/latest/download/PACKAGES.sha256) file. Save it next to the optional packages and run `sha256sum --check --ignore-missing PACKAGES.sha256`. Confirm that every file you intend to use has its own `OK` line.

## Use the launcher

Use Python 3.10 or later in a Plasma 6.3+ session. Run as your regular user. A full installation requires a writable `/usr`. The launcher contains a source snapshot and uses local package tools. It never fetches a new version of itself. You can check the version or preview an update outside a Plasma session.

Close LibreOffice, open Konsole in the download folder and run the installer. The same command updates a previous installation.

```sh
python3 BeNext.pyz
```

Use `--version` to identify a build, `--help` for options, or `--dry-run` to preview changes.

On first installation, the launcher offers to install missing packages with DNF on Fedora or APT on Debian and Ubuntu. Other distributions need [manual dependency setup](../../docs/INSTALL.md#requirements). It builds the native plugins, applies Light with Noto fonts and sets up the [single bottom panel and desktop Pulse](../../docs/PANELS.md). Dark is installed alongside Light. Close LibreOffice before setup or switching variants. The launcher automatically selects the matching [LibreOffice theme and icons](../../office/README.md) when a compatible installation is available. Sign out and back in to reload Plasma. The [source installer](../../docs/INSTALL.md) lets you select individual components.

Each option below runs independently of the full installation. Use `python3 BeNext.pyz --help` for the complete list.

| Goal | Launcher option |
| --- | --- |
| Update an existing installation only | `--update` |
| Switch the active theme | `--switch Light` or `--switch Dark` |
| Match LibreOffice to the active BeNext variant | `--office` |
| Set only LibreOffice to Light or Dark | `--office Light` or `--office Dark` |
| Restore the previous LibreOffice appearance | `--restore-office` |
| Install [login assets](../../docs/INSTALL.md#login-screen) for manual selection | `--login auto`, `--login sddm`, `--login plasmalogin` or `--login both` |
| Apply the panel layout | `--panels` |
| Run a command with [Konsole result feedback](../../APPLICATIONS.md#konsole) | `--run make test` |
| Update panels and widgets in place | `--refresh-panels` |
| Update installed window control icons and [Plasma and clock fonts](../../docs/PANELS.md#task-labels-and-clock) | `--refresh-ui` |
| Restore the previous Plasma and clock fonts | `--restore-panel-fonts` |
| Apply or restore desktop fonts | `--fonts` or `--restore-fonts` |
| Remove managed panel additions and desktop Pulse | `--restore-panels` |
| Restore saved desktop settings | `--restore` |

Use `--dry-run` on its own or with `--update`, `--refresh-ui`, `--office`, `--restore-office` or `--login`. You can combine `--fonts` with `--refresh-panels`. Run the other actions separately.

## Update from a previous release

Close LibreOffice and run `python3 BeNext.pyz` with the new installer. The launcher reads the installed Plasma metadata before choosing an operation. It can recognize an existing desktop even when another theme is active. Only an absent desktop triggers first installation. A failed update never falls back to activation.

If you installed the optional **benext-native** package, install its matching update first. The launcher checks the version and leaves both libraries under the package manager's control. For launcher-only installations, the regular command handles the native plugins.

Use the following commands to preview and run an update while explicitly ruling out first installation.

```sh
python3 BeNext.pyz --update --dry-run
python3 BeNext.pyz --update
```

| Component | In-place update behavior |
| --- | --- |
| Desktop and applications | Installs missing files and updates known BeNext originals in both variants. Reports edited files and unexpected links. Leaves active settings and browser profiles alone. |
| Panels and fonts | Migrates the 0.x layout to the bottom panel and desktop Pulse. Updates the backed-up BeNext Semibold preset to Medium if it is still active. Keeps custom fonts, manual clock settings and personal widgets. |
| LibreOffice | Checks the extension and applies matching colors and icons to an unconfigured profile when BeNext is active. Preserves existing appearance choices. Close a locked profile and repeat the update. |
| Login screen | Checks the detected display manager and requests `sudo` for missing system assets. Keeps custom login files, theme selection and authentication settings. |
| Native plugins | Rebuilds changed [managed plugin sources](../../docs/INSTALL.md#upgrading) and checks installed binary hashes before replacing the pair. For a legacy activation record, checks BeNext identifiers and backs up the old pair before the first upgrade. |

If the panel migration or native update fails, the launcher exits with an error. Optional integrations can be unavailable or locked. Review the messages, resolve the reported problem and repeat the same command. Reopen applications and sign out and back in to reload Plasma.

## Build from a commit

Run the following commands at the root of a trusted Git checkout with Bash, Python 3 and Git. The output directory must be outside the repository.

```sh
python3 -B tools/release/test_launch.py -v
bash tools/release/pack.sh . ../benext-dist "$(git rev-parse HEAD)"
cd ../benext-dist
sha256sum --check SHA256SUMS
python3 BeNext.pyz --version
python3 BeNext.pyz --help
python3 BeNext.pyz --dry-run
```

The packager checks each file against the selected commit and writes `BeNext.pyz` and `SHA256SUMS`. It includes the source, licenses and documentation. Git history, local changes and untracked files stay out of the archive. Fixed ZIP metadata makes it possible to compare independent builds of the same revision.

## Publish a release

The [release workflow](../../.github/workflows/release.yml) runs on the upstream `main` branch. Keep the version consistent across CMake, the launcher, component metadata, generators and the LibreOffice extension. Record the hashes of superseded user assets in [previous.json](../../beryllium/previous.json) and test an upgrade from the previous release.

Add release notes in `tools/release/notes/<version>.md`. To publish on push, the commit that adds the notes must have the exact subject `Release BeNext KDE <version>`. Merge through a pull request. For a squash merge, edit the final commit title to remove the PR number. The workflow also supports manual dispatch with the version number.

The workflow checks the version and builds the installer from the triggering commit. The [package jobs](../../.github/workflows/packages.yml) run the Debian, Fedora and Plasma checks. The publishing job checks the exact file list in [checksums.py](checksums.py), publishes all 15 assets under the tag `v<version>`, downloads them again and compares the files and hashes. It refuses to overwrite an existing tag. Keep the latest download URLs stable when adding components.

When GitHub Pages is enabled, the [site workflow](../../.github/workflows/pages.yml) deploys the [website](../../site/README.md) after publication. Review the [KDE Store listings](../../docs/STORE.md) and [community drafts](../../docs/ANNOUNCEMENTS.md) separately. No workflow submits listings or posts.
