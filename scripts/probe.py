#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Check whether a Synaptics fingerprint sensor can use the synatlsmoc driver.

Read-only: sends a single GET_VERSION (0x01) command and decodes the reply
with the same field layout the synatlsmoc driver uses. Nothing is written to
the sensor. Needs root (USB access) and pyusb:

    sudo python3 -m pip install pyusb   # or: sudo dnf install python3-pyusb
    sudo python3 scripts/probe.py
"""
import struct
import sys

try:
    import usb.core
    import usb.util
except ImportError:
    sys.exit("pyusb missing: sudo dnf install python3-pyusb")

SYNAPTICS_VID = 0x06CB
EP_OUT, EP_IN = 0x01, 0x81
# PIDs listed by the synatlsmoc driver (github.com/vojtapl/libfprint)
SYNATLSMOC_PIDS = {0x00BE, 0x00C9, 0x00D1, 0x00D6, 0x00D8, 0x00E7, 0x00E9,
                   0x00EB, 0x00F3, 0x0169}


def hexs(b):
    return " ".join(f"{x:02x}" for x in b)


def get_version(dev):
    if dev.is_kernel_driver_active(0):
        dev.detach_kernel_driver(0)
    usb.util.claim_interface(dev, 0)
    try:
        try:  # drain a stale reply, if any
            dev.read(EP_IN, 1024, timeout=200)
        except usb.core.USBTimeoutError:
            pass
        dev.write(EP_OUT, b"\x01", timeout=1000)
        return bytes(dev.read(EP_IN, 1024, timeout=2000))
    finally:
        usb.util.release_interface(dev, 0)
        usb.util.dispose_resources(dev)


def decode(r):
    # status u16, build_time u32, build_num u32, major, minor, target,
    # product, silicon_rev, formal_release, platform, patch, serial[6],
    # security u8, interface u8, 8 unknown, device_type u16, 1 unknown,
    # provision_state u8  -> 38 bytes total
    if len(r) < 38:
        return None
    status, build_time, build_num = struct.unpack_from("<HII", r, 0)
    (vmaj, vmin, target, product, silicon, formal, platform,
     patch) = struct.unpack_from("<8B", r, 10)
    serial = r[18:24]
    security, iface = r[24], r[25]
    device_type = struct.unpack_from("<H", r, 34)[0]
    provision = r[37]
    return dict(status=status, build_time=build_time, build_num=build_num,
                version=f"{vmaj}.{vmin}", target=target, product=product,
                silicon_rev=silicon, formal_release=formal,
                platform=platform, patch=patch, serial=hexs(serial),
                security=security, interface=iface,
                device_type=device_type, provision_state=provision)


def main():
    devs = list(usb.core.find(find_all=True, idVendor=SYNAPTICS_VID))
    if not devs:
        sys.exit("No Synaptics (06cb) USB device found.")
    for dev in devs:
        pid = dev.idProduct
        print(f"== 06cb:{pid:04x}")
        try:
            r = get_version(dev)
        except usb.core.USBError as e:
            print(f"   GET_VERSION failed: {e} (run as root?)")
            continue
        print(f"   raw: {hexs(r)}")
        v = decode(r)
        if v is None:
            print("   reply too short; not a Tudor/VCSFW sensor")
            continue
        for k, val in v.items():
            print(f"   {k:16s}= {val}")
        listed = pid in SYNATLSMOC_PIDS
        adv = bool(v["security"] & 0x1)
        prov = (v["provision_state"] & 0xF) == 3
        print(f"   listed in synatlsmoc driver : {'yes' if listed else 'NO'}")
        print(f"   advanced security (TLS)     : {'yes' if adv else 'NO'}")
        print(f"   provisioned                 : {'yes' if prov else 'NO'}")
        if listed and adv and prov and v["status"] == 0:
            print("   => looks compatible with synatlsmoc")
        elif not prov:
            print("   => not provisioned: the driver cannot pair. Provisioning "
                  "is only done by the Windows driver.")
        else:
            print("   => not known to work; see README before installing")


if __name__ == "__main__":
    main()
