# Prebuilt BeNext plugins

The optional **benext-native** package provides the KWin window decoration with sliding yellow title tabs and the Qt 6 widget style. It lets you install the full desktop without compiling these plugins locally.

**Already using the full BeNext installer?** Keep running [BeNext.pyz](../../README.md#update-an-existing-installation) on its own. A first package installation stops if it finds either plugin or a version marker from another installation.

## Install

Choose this route on a fresh KDE Plasma desktop with a writable `/usr`. For other distributions, versions or architectures, use the [regular installer](../../README.md#install-on-kde-plasma).

1. Open the [latest GitHub release](https://github.com/minibota/benext-kde/releases/latest). Download **BeNext.pyz**, **SHA256SUMS**, **PACKAGES.sha256** and the one package matching your system.
2. Open Konsole in a directory containing only these four files. Verify both downloads.

```sh
sha256sum --check SHA256SUMS
sha256sum --check --ignore-missing PACKAGES.sha256
```

Check for an `OK` line for the launcher and another for the matching native package. Stop if either is missing or fails.

3. Install the package with your system package manager. Use the exact filename you downloaded. These examples are for BeNext 1.1.0.

**Debian 13, amd64**

```sh
sudo apt install ./benext-native_1.1.0-1+deb13_amd64.deb
```

**Fedora 44, x86_64**

```sh
sudo dnf install ./benext-native-1.1.0-1.fc44.x86_64.rpm
```

4. Close LibreOffice and run the matching launcher as your regular user to install the desktop assets and apply the theme.

```sh
python3 BeNext.pyz
```

Sign out and back in. The launcher can still request missing runtime packages, fonts and system login assets. The two native plugins remain under the control of APT or DNF.

## Update or remove

For an update, install the new native package first, then run the matching launcher. Download both files from the same release. The launcher checks the package version and both plugin files before using them. If a package is incomplete, repair it through the package manager before retrying.

Before removal, [restore your previous desktop](../../docs/INSTALL.md#restore-previous-settings) or switch the window decoration and application style to Breeze. Run `sudo apt remove benext-native` on Debian or `sudo dnf remove benext-native` on Fedora. Sign out and back in. Removing the package keeps your personal desktop assets.

## Build and test

Use the matching distribution on x86_64. The [package workflow](../../.github/workflows/packages.yml) lists the build dependencies for each target. Run one of these commands from the source root as a regular user.

```sh
# Debian 13
bash tools/native/build.sh deb ../dist

# Fedora 44
bash tools/native/build.sh rpm ../dist
```

The build uses CMake, runs offscreen Qt and private D-Bus tests, then stages both plugins under a temporary root. The package tools derive library dependencies from the compiled binaries. The builder extracts the finished package, checks the file list and runs the menu and Dolphin tests against the extracted style. It writes the verified package to the output directory. Only the disposable CI containers run system package installation and removal tests.

Each package contains two plugin libraries, the GPL license and `/usr/share/benext-native/version`. The [release source](https://github.com/minibota/benext-kde/releases) contains the corresponding C++ code and packaging scripts. See [licensing](../../LICENSE.md#software-and-configuration).
