#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Build the libfprint (synatlsmoc) and fprintd (persistent-data) RPMs.
# Runs on Fedora, either on the host or in a container:
#   docker run --rm -v "$PWD":/src:Z -w /src fedora:45 scripts/build-rpms.sh
# Result: ./out/*.rpm
set -euo pipefail

REPO=$(cd "$(dirname "$0")/.." && pwd)
OUT=${OUT:-$REPO/out}
TOP=$(mktemp -d)
trap 'rm -rf "$TOP"' EXIT

SUDO=""
[ "$(id -u)" = 0 ] || SUDO=sudo

$SUDO dnf -y install rpm-build rpmdevtools 'dnf-command(builddep)' >/dev/null
mkdir -p "$TOP"/{SOURCES,SPECS,RPMS,SRPMS,BUILD} "$OUT"

build() { # $1 = spec dir
  local dir=$REPO/rpm/$1 spec=$REPO/rpm/$1/$1.spec
  cp -L "$dir"/* "$TOP/SOURCES/"
  spectool -g -C "$TOP/SOURCES" "$spec"
  $SUDO dnf -y builddep "$spec"
  rpmbuild --define "_topdir $TOP" -ba "$spec"
}

# 1. libfprint, then install it so fprintd builds against it
build libfprint
$SUDO dnf -y install "$TOP"/RPMS/*/libfprint-1.94*.rpm "$TOP"/RPMS/*/libfprint-devel-*.rpm
# 2. fprintd
build fprintd

cp "$TOP"/RPMS/*/*.rpm "$TOP"/SRPMS/*.rpm "$OUT/"
ls -1 "$OUT"
