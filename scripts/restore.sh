#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Go back to Fedora's own libfprint and fprintd packages.
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "Run as root: sudo $0"; exit 1; }

systemctl stop fprintd 2>/dev/null || true
# A COPR repo, if enabled, would keep offering the Epoch 1 builds
dnf -y copr disable "${COPR_PROJECT:-xdn27/synaptics-tudor-00c9}" >/dev/null 2>&1 || true
# distro-sync downgrades to the versions in the enabled Fedora repos
dnf -y distro-sync libfprint fprintd fprintd-pam
rpm -q libfprint fprintd fprintd-pam
echo "Restored Fedora packages. Enrolled prints on the sensor chip are unaffected;"
echo "the pairing key stays in /var/lib/fprint/0-persistent (remove it if you like)."
