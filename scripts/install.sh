#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Install the libfprint (synatlsmoc) + fprintd (persistent-data) RPMs.
#
#   sudo scripts/install.sh            # RPMs from the latest GitHub release
#   sudo scripts/install.sh ./out      # RPMs you built with build-rpms.sh
#
# Undo with: sudo scripts/restore.sh
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "Run as root: sudo $0 $*"; exit 1; }

GH_REPO=${GH_REPO:-xdn27/synaptics-tudor-00c9-fedora}
SRC=${1:-}

. /etc/os-release
[ "${ID:-}" = fedora ] || echo "WARNING: built and tested for Fedora; this is ${PRETTY_NAME:-unknown}."

echo "== Sensor check"
if ! lsusb -d 06cb: 2>/dev/null | grep -qiE "06cb:(00be|00c9|00d1|00d6|00d8|00e7|00e9|00eb|00f3|0169)"; then
  echo "WARNING: no Synaptics sensor listed by the synatlsmoc driver was found:"
  lsusb -d 06cb: || true
  read -r -p "Continue anyway? [y/N] " a; [ "$a" = y ] || exit 1
fi

if [ -z "$SRC" ]; then
  SRC=$(mktemp -d)
  trap 'rm -rf "$SRC"' EXIT
  fc=$(rpm -E %fedora)
  echo "== Downloading RPMs for fc$fc from the latest release of $GH_REPO"
  urls=$(curl -fsSL "https://api.github.com/repos/$GH_REPO/releases/latest" \
         | grep -oE '"browser_download_url": *"[^"]+\.fc'"$fc"'\.x86_64\.rpm"' \
         | cut -d'"' -f4 | grep -vE 'debug(info|source)')
  [ -n "$urls" ] || { echo "No fc$fc RPMs in the latest release; build them with scripts/build-rpms.sh"; exit 1; }
  for u in $urls; do curl -fsSL -o "$SRC/$(basename "$u")" "$u"; done
fi

mapfile -t rpms < <(ls "$SRC"/libfprint-1*.x86_64.rpm "$SRC"/fprintd-1*.x86_64.rpm "$SRC"/fprintd-pam-1*.x86_64.rpm 2>/dev/null)
[ "${#rpms[@]}" -ge 3 ] || { echo "Expected libfprint, fprintd and fprintd-pam RPMs in $SRC"; exit 1; }
printf '  %s\n' "${rpms[@]##*/}"

# A manual install may have blocked these packages in dnf.conf
if grep -qE '^\s*excludepkgs=.*(libfprint|fprintd)' /etc/dnf/dnf.conf; then
  echo "== Removing libfprint/fprintd from excludepkgs in /etc/dnf/dnf.conf (backup: dnf.conf.bak-fprint)"
  cp -a /etc/dnf/dnf.conf /etc/dnf/dnf.conf.bak-fprint
  sed -i -E '/^\s*excludepkgs=libfprint,fprintd\s*$/d' /etc/dnf/dnf.conf
fi

echo "== Installing"
systemctl stop fprintd 2>/dev/null || true
dnf -y install "${rpms[@]}"

echo "== Enabling fingerprint login/sudo (authselect)"
authselect enable-feature with-fingerprint >/dev/null || true
authselect apply-changes >/dev/null || true

cat <<'EOF'

Done. Now, as your normal user (not root):
  fprintd-enroll -f right-index-finger    # touch-lift repeatedly, shift a little each time
  fprintd-verify
Fedora updates will not replace these packages (they carry Epoch 1).
Undo: sudo scripts/restore.sh
EOF
