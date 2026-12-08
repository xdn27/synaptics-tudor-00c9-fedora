# libfprint with the synatlsmoc driver (Synaptics Tudor match-on-chip,
# e.g. 06cb:00c9 in the HP ENVY x360 13-ar) from github.com/vojtapl/libfprint.
# Based on Fedora's libfprint.spec. Epoch 1 so it replaces Fedora's package
# (which has a higher upstream version but lacks this driver).

%global commit      6e8724c994f73b77b2561bb4fe7b4501aa52c6df
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global commitdate  20261201

Name:           libfprint
Epoch:          1
Version:        1.94.9
Release:        0.1.%{commitdate}git%{shortcommit}.synatlsmoc%{?dist}
Summary:        Toolkit for fingerprint scanner (with synatlsmoc driver)

# Most of the code is LGPL-2.1-or-later; libfprint/nbis is NIST-PD
License:        LGPL-2.1-or-later AND NIST-PD
URL:            https://github.com/vojtapl/libfprint
Source0:        %{url}/archive/%{commit}/libfprint-%{shortcommit}.tar.gz

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  git
BuildRequires:  openssl-devel
BuildRequires:  pkgconfig(glib-2.0) >= 2.50
BuildRequires:  pkgconfig(gio-2.0) >= 2.44.0
BuildRequires:  pkgconfig(gusb) >= 0.3.0
BuildRequires:  pkgconfig(nss)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  libgudev-devel
# For the udev.pc to install the rules
BuildRequires:  systemd
BuildRequires:  gobject-introspection-devel

# Fedora's test subpackage is not built here
Obsoletes:      libfprint-tests < %{epoch}:%{version}-%{release}

%description
libfprint offers support for consumer fingerprint reader devices.

This build is taken from github.com/vojtapl/libfprint and adds the
synatlsmoc driver for Synaptics Tudor match-on-chip sensors (TLS),
such as 06cb:00c9. It needs the matching fprintd build that stores
the sensor pairing data.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{epoch}:%{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%prep
%autosetup -S git -n libfprint-%{commit}

%build
%meson -Ddrivers=all -Ddoc=false -Dinstalled-tests=false -Dgtk-examples=false
%meson_build

%install
%meson_install

%ldconfig_scriptlets

%files
%license COPYING
%doc NEWS THANKS AUTHORS README.md
%{_libdir}/*.so.*
%{_libdir}/girepository-1.0/*.typelib
%{_udevhwdbdir}/60-autosuspend-libfprint-2.hwdb
%{_udevrulesdir}/70-libfprint-2.rules
%{_datadir}/metainfo/org.freedesktop.libfprint.metainfo.xml

%files devel
%doc HACKING.md
%{_includedir}/*
%{_libdir}/*.so
%{_libdir}/pkgconfig/%{name}-2.pc
%{_datadir}/gir-1.0/*.gir

%changelog
* Tue Dec 08 2026 synaptics-tudor-00c9-fedora - 1:1.94.9-0.1.20261201git6e8724c.synatlsmoc
- Build vojtapl/libfprint 6e8724c (synatlsmoc driver, 06cb:00c9 support)
- Tested on HP ENVY x360 13-ar0xxx (06cb:00c9, firmware 10.1): enroll + verify
