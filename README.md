# Synaptics Tudor `06cb:00c9` fingerprint on Fedora

Fingerprint login and `sudo` on Fedora for the Synaptics Tudor
match-on-chip sensor **`06cb:00c9`** (HP ENVY x360 13-ar0xxx and others).
Stock Fedora lists this sensor as unsupported.

This repository holds **no driver code of its own**. It packages two
existing pieces for Fedora and fixes a bug in one of them:

| Piece | Source | What it does |
|---|---|---|
| `libfprint` with the `synatlsmoc` driver | [vojtapl/libfprint](https://github.com/vojtapl/libfprint), pinned to `6e8724c` | Talks to the sensor over TLS, enrolls and matches on the chip |
| `fprintd` + [`patches/fprintd-persistent-data.patch`](patches/fprintd-persistent-data.patch) | Fedora `fprintd` 1.94.5 | Keeps the TLS pairing key across restarts in `/var/lib/fprint/0-persistent/` |

The fprintd patch comes from
[Dorten8/hp-envy-x360-13-ar0xxx-linux](https://github.com/Dorten8/hp-envy-x360-13-ar0xxx-linux),
with these fixes:

- The storage path pointed at a developer's home directory
  (`/home/vojtapl/test`) instead of `/var/lib/fprint`. With it, fprintd stores
  every print in a directory that does not exist.
- `contents` was an uninitialised `g_autofree` pointer. When no pairing file
  existed yet (first use), fprintd freed garbage.
- A missing pairing file now counts as "not paired yet", not as an error.
- Leftover `g_critical()` debug output was removed.

## Is my sensor supported?

```
lsusb | grep 06cb
sudo dnf install python3-pyusb
sudo python3 scripts/probe.py
```

`probe.py` sends one read-only `GET_VERSION` command and prints whether the
sensor is listed by the driver, uses TLS ("advanced security") and is
provisioned. All three must be `yes`. Example from the tested laptop:

```
== 06cb:00c9
   version         = 10.1
   product         = 65
   security        = 15
   provision_state = 3
   serial          = (redacted)
   listed in synatlsmoc driver : yes
   advanced security (TLS)     : yes
   provisioned                 : yes
   => looks compatible with synatlsmoc
```

The driver also lists `00be 00d1 00d6 00d8 00e7 00e9 00eb 00f3 0169`. Only
`00c9` was tested with these packages.

## Install

### From COPR (recommended)

```
sudo dnf copr enable xdn27/synaptics-tudor-00c9
sudo dnf upgrade libfprint fprintd fprintd-pam
sudo authselect enable-feature with-fingerprint && sudo authselect apply-changes
```

Packages are built for Fedora 45 and 44 at
[copr.fedorainfracloud.org/coprs/xdn27/synaptics-tudor-00c9](https://copr.fedorainfracloud.org/coprs/xdn27/synaptics-tudor-00c9/).
Updates arrive through `dnf`. Only Fedora 45 has been tested with real hardware.

Then, as your normal user:

```
fprintd-enroll -f right-index-finger   # touch and lift repeatedly, moving the finger a little each time
fprintd-verify
```

### From the GitHub release RPMs

```
git clone https://github.com/xdn27/synaptics-tudor-00c9-fedora
cd synaptics-tudor-00c9-fedora
sudo scripts/install.sh
```

The script downloads the RPMs for your Fedora release from the latest GitHub
release, installs them, and turns on `with-fingerprint` in authselect. Then
enroll as shown above.

### Build the RPMs yourself

```
scripts/build-rpms.sh                     # on Fedora (uses sudo dnf builddep)
# or in a throwaway container:
docker run --rm -v "$PWD":/src:Z -w /src fedora:45 scripts/build-rpms.sh
sudo scripts/install.sh ./out
```

### Undo

```
sudo scripts/restore.sh
```

This disables the COPR repo (if enabled) and runs `dnf distro-sync` back to
Fedora's own packages.

## Things to know

- **Updates.** The packages carry `Epoch: 1`, so Fedora's `libfprint` and
  `fprintd` updates no longer replace them. That keeps the driver working,
  but those two packages then get updates only from this repository. Watch
  this repo, or run `restore.sh` once upstream libfprint supports the sensor.
- **Windows prints.** The first open pairs the sensor with Linux, so prints
  enrolled under Windows stop working. Windows can pair it again later.
- **Provisioning.** The driver needs a sensor that was provisioned at the
  factory or by the Windows driver. It cannot provision a blank sensor.
- **Enrollment timeout.** If no finger touches the sensor for 60 seconds,
  enrollment stops with "transfer timed out". Run it again and keep tapping.
- **Driver quality.** `synatlsmoc` is a community reverse-engineered driver,
  not an upstream libfprint driver. See the
  [vojtapl/libfprint](https://github.com/vojtapl/libfprint) issues.

## Tested

| Laptop | Sensor | Firmware | Fedora | Result |
|---|---|---|---|---|
| HP ENVY x360 13-ar0xxx | `06cb:00c9` | 10.1 (product 65) | 45 | enroll ✔, verify ✔, verify after fprintd restart ✔ |

Has it worked on other hardware? Open an issue with the `probe.py` output
(remove the serial).

## Upstream status

The goal is for this repository to become unnecessary. Open contributions:

- [vojtapl/libfprint#11](https://github.com/vojtapl/libfprint/issues/11): `06cb:00c9` test report
- [vojtapl/libfprint#10](https://github.com/vojtapl/libfprint/pull/10): adds the fixed fprintd patch the README links to
- [Dorten8/hp-envy-x360-13-ar0xxx-linux#1](https://github.com/Dorten8/hp-envy-x360-13-ar0xxx-linux/pull/1): fixes the storage path and uninitialised free in that repo's copy of the patch

## Credits

- [vojtapl/libfprint](https://github.com/vojtapl/libfprint): the
  `synatlsmoc` driver.
- [Dorten8/hp-envy-x360-13-ar0xxx-linux](https://github.com/Dorten8/hp-envy-x360-13-ar0xxx-linux):
  the original fprintd persistent-data patch and the bug analysis for this
  laptop.
- [libfprint](https://gitlab.freedesktop.org/libfprint/libfprint) and
  [fprintd](https://gitlab.freedesktop.org/libfprint/fprintd).

## License

The scripts, spec files and patch in this repository are GPL-2.0-or-later
(see `LICENSE`). The packaged projects keep their own licences: libfprint is
LGPL-2.1-or-later (NBIS: NIST-PD), fprintd is GPL-2.0-or-later.

---

### Ringkasan (Bahasa Indonesia)

Repo ini membuat sensor sidik jari Synaptics Tudor `06cb:00c9` (mis. HP ENVY
x360 13-ar) berfungsi di Fedora untuk login dan `sudo`. Isinya paket RPM
dari driver komunitas `synatlsmoc` (vojtapl/libfprint), ditambah `fprintd`
yang menyimpan kunci pairing sensor. Cek sensor dengan `scripts/probe.py`,
pasang dengan `sudo dnf copr enable xdn27/synaptics-tudor-00c9` lalu
`sudo dnf upgrade libfprint fprintd fprintd-pam` (atau `sudo scripts/install.sh`), lalu daftarkan jari dengan
`fprintd-enroll`. Untuk kembali ke paket bawaan Fedora, jalankan
`sudo scripts/restore.sh`.
