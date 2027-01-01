#!/usr/bin/env bash
# Build in a matching distribution. No installation into the running system.
set -euo pipefail

select_target() {
    case "$1:$2:$3:$4" in
        deb:debian:13:x86_64)
            qt=/usr/lib/x86_64-linux-gnu/qt6/plugins
            license=/usr/share/doc/benext-native/copyright
            ;;
        rpm:fedora:44:x86_64)
            qt=/usr/lib64/qt6/plugins
            license=/usr/share/licenses/benext-native/GPL-3.0-or-later.txt
            ;;
        *)
            echo "Build deb on Debian 13 amd64 or rpm on Fedora 44 x86_64." >&2
            return 1
            ;;
    esac
    decoration="$qt/org.kde.kdecoration3/org.minibota.beryllium.so"
    style="$qt/styles/berylliumstyle.so"
    marker=/usr/share/benext-native/version
}

# On first installation both package managers can overwrite unowned files.
# Never adopt a pair previously built by the launcher or installed by hand.
preinstall() {
    cat <<EOF_GUARD
if [ "\$1" = "$1" ]; then
    for path in "$decoration" "$style" "$marker"; do
        if [ -e "\$path" ] || [ -L "\$path" ]; then
            echo "BeNext already exists at \$path. Keep using the original installation method." >&2
            exit 1
        fi
    done
fi
EOF_GUARD
}

build_deb() {
    release="$version-1+deb13"
    package="$work/benext-native_${release}_amd64.deb"
    mkdir -p debian "$stage/DEBIAN"
    # dpkg-shlibdeps resolves the exact SONAMEs against this Debian system.
    cat >debian/control <<'EOF_SOURCE'
Source: benext-native
Section: kde
Priority: optional
Maintainer: BeNext KDE contributors <minibota@users.noreply.github.com>

Package: benext-native
Architecture: amd64
Description: BeNext window decoration and Qt widget style
EOF_SOURCE
    deps=$(dpkg-shlibdeps -O "$stage$decoration" "$stage$style")
    deps=${deps#shlibs:Depends=}
    [[ "$deps" == *libkdecorations3* && "$deps" == *libqt6widgets6* ]]
    cat >"$stage/DEBIAN/control" <<EOF_CONTROL
Package: benext-native
Version: $release
Architecture: amd64
Section: kde
Priority: optional
Maintainer: BeNext KDE contributors <minibota@users.noreply.github.com>
Homepage: https://github.com/minibota/benext-kde
Depends: $deps
Recommends: pulseaudio-utils
Description: BeNext window decoration and Qt widget style
 Native plugins for KDE Plasma 6. The BeNext launcher installs the
 matching desktop assets and applies the theme separately.
EOF_CONTROL
    { echo '#!/bin/sh'; preinstall install; } >"$stage/DEBIAN/preinst"
    chmod 0755 "$stage/DEBIAN/preinst"
    dpkg-deb --build --root-owner-group "$stage" "$package"
    dpkg-deb --info "$package"
    dpkg-deb --extract "$package" "$check"
}

build_rpm() {
    # Files are already built and stripped by CMake. Leave dependency
    # generation enabled so rpmbuild records the actual Qt and KDE ABIs.
    mkdir -p "$work/rpm/SOURCES"
    cp -a "$stage" "$work/rpm/SOURCES/payload"
    cat >"$work/benext-native.spec" <<EOF_SPEC
%global debug_package %{nil}
%global _build_id_links none
Name: benext-native
Version: $version
Release: 1.fc44
Summary: BeNext window decoration and Qt widget style
License: GPL-3.0-or-later
URL: https://github.com/minibota/benext-kde
ExclusiveArch: x86_64
Recommends: pulseaudio-utils

%description
Native plugins for KDE Plasma 6. The BeNext launcher installs the
matching desktop assets and applies the theme separately.

%install
mkdir -p "%{buildroot}"
cp -a "%{_sourcedir}/payload/." "%{buildroot}/"

%pre
$(preinstall 1)

%files
%license $license
%dir /usr/share/benext-native
$marker
$decoration
$style
EOF_SPEC
    rpmbuild -bb --define "_topdir $work/rpm" "$work/benext-native.spec"
    package="$work/rpm/RPMS/x86_64/benext-native-$version-1.fc44.x86_64.rpm"
    deps=$(rpm -qp --requires "$package")
    echo "$deps"
    [[ "$deps" == *libkdecorations3.so* && "$deps" == *libQt6Widgets.so* ]]
    (cd "$check" && rpm2cpio "$package" | cpio -id --no-absolute-filenames)
}

check_payload() {
    diff -u <(printf '%s\n' "$style" "$decoration" "$license" "$marker" | sort) \
        <(find "$check" -mindepth 1 ! -type d -printf '/%P\n' | sort)
    cmp "$stage$marker" "$check$marker"
    cmp "$stage$license" "$check$license"
    for plugin in "$decoration" "$style"; do
        [[ -f "$check$plugin" && ! -L "$check$plugin" ]]
        readelf -h "$check$plugin" | grep 'Type:.*DYN'
    done
    # Run Qt against the extracted style without touching the actual system.
    "$work/build/menu-test" "$check$qt"
    "$work/build/dolphin-test" "$check$qt"
}

main() {
    if [[ $# != 2 || -z $2 ]]; then
        echo 'Usage: bash tools/native/build.sh deb|rpm OUTPUT_DIRECTORY' >&2
        return 2
    fi
    . /etc/os-release
    select_target "$1" "$ID" "$VERSION_ID" "$(uname -m)"
    root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -P)
    output=$(realpath -m "$2")
    umask 022
    work=$(mktemp -d)
    trap 'rm -rf -- "$work"' EXIT
    stage="$work/stage"
    check="$work/extracted"
    mkdir -p "$check" "$work/home"
    cd "$work"
    export HOME="$work/home" QT_QPA_PLATFORM=offscreen LC_ALL=C
    export XDG_CONFIG_HOME="$HOME/.config" XDG_DATA_HOME="$HOME/.local/share"
    cmake -S "$root" -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr
    version=$(sed -nE 's/^CMAKE_PROJECT_VERSION:STATIC=([0-9]+\.[0-9]+\.[0-9]+)$/\1/p' build/CMakeCache.txt)
    [[ -n "$version" ]]
    # Only use public KDecoration APIs here. The separate Debian job also
    # exercises the compositor's version-specific private bridge.
    cmake --build build --parallel 2 --target beryllium berylliumstyle activity-test menu-test dolphin-test render-test
    ctest --test-dir build -R '^(activity|menus|dolphin|render)$' --output-on-failure --no-tests=error
    DESTDIR="$stage" cmake --install build --strip
    test -f "$stage$decoration"
    test -f "$stage$style"
    install -Dm644 "$root/LICENSES/GPL-3.0-or-later.txt" "$stage$license"
    install -d "$stage/usr/share/benext-native"
    echo "$version" >"$stage$marker"
    if [[ $1 == deb ]]; then
        build_deb
    else
        build_rpm
    fi
    check_payload
    mkdir -p "$output"
    install -m644 "$package" "$output/"
    echo "Verified $output/${package##*/}"
}

if [[ ${BASH_SOURCE[0]} == "$0" ]]; then
    main "$@"
fi
