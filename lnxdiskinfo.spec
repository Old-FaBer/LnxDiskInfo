Name:           lnxdiskinfo
Version:        0.1.6
Release:        2%{?dist}
Summary:        GTK application for inspecting disk SMART data
License:        MIT
URL:            https://github.com/Old-FaBer/LnxDiskInfo
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  desktop-file-utils
Requires:       python3
Requires:       python3-gobject
Requires:       python3-cairo
Requires:       gtk4 >= 4.10
Requires:       gobject-introspection
Requires:       smartmontools
Requires:       polkit

%description
LnxDiskInfo displays disk health and read-only SMART reports for HDDs and SSDs.

%prep
%autosetup

%install
desktop-file-validate io.github.OldFaBer.LnxDiskInfo.desktop
./packaging/install-files "%{buildroot}"

%files
%license LICENSE
%doc README.md docs
%{_bindir}/lnxdiskinfo
%{_libexecdir}/lnxdiskinfo-probe
%{_datadir}/lnxdiskinfo/
%{_datadir}/applications/io.github.OldFaBer.LnxDiskInfo.desktop
%{_datadir}/polkit-1/actions/io.github.OldFaBer.LnxDiskInfo.policy

%changelog
* Wed Dec 16 2026 Old-FaBer - 0.1.6-2
- Fix disk list contrast and scrollbar spacing and mark RAM usage bands.

* Tue Dec 15 2026 Old-FaBer - 0.1.6-1
- Add analog gauges, system telemetry and three dashboard skins.

* Mon Dec 14 2026 Old-FaBer - 0.1.5-3
- Monitor SMART automatically and left-align the File menu.

* Mon Dec 14 2026 Old-FaBer - 0.1.5-2
- Add text and image saving and a quit action to the File menu.

* Mon Dec 14 2026 Old-FaBer - 0.1.5-1
- Add local per-drive temperature charts.

* Sun Nov 29 2026 Old-FaBer - 0.1.4-1
- Make window controls visible on Breeze and export SMART reports as Markdown.

* Sun Nov 29 2026 Old-FaBer - 0.1.3-2
- Add the About dialog and dependency acknowledgments.

* Sun Nov 29 2026 Old-FaBer - 0.1.3-1
- Redesign the disk dashboard and improve the SMART table.

* Sun Nov 29 2026 Old-FaBer - 0.1.2-1
- Detect SATA through SAT and show disk temperatures in the overview.

* Sun Nov 29 2026 Old-FaBer - 0.1.1-1
- Add Debian packaging and support both smartctl paths.

* Sun Nov 29 2026 Old-FaBer - 0.1.0-1
- Initial release.
