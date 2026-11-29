Name:           lnxdiskinfo
Version:        0.1.0
Release:        1%{?dist}
Summary:        GTK application for inspecting disk SMART data
License:        MIT
URL:            https://github.com/Old-FaBer/LnxDiskInfo
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  desktop-file-utils
Requires:       python3
Requires:       python3-gobject
Requires:       gtk4
Requires:       smartmontools
Requires:       polkit

%description
LnxDiskInfo displays disk health and read-only SMART reports for HDDs and SSDs.

%prep
%autosetup

%install
install -Dm0755 lnxdiskinfo %{buildroot}%{_bindir}/lnxdiskinfo
install -Dm0755 lnxdiskinfo-probe %{buildroot}%{_libexecdir}/lnxdiskinfo-probe
install -Dm0644 disk_report.py %{buildroot}%{_datadir}/lnxdiskinfo/disk_report.py
desktop-file-install --dir=%{buildroot}%{_datadir}/applications io.github.OldFaBer.LnxDiskInfo.desktop
install -Dm0644 io.github.OldFaBer.LnxDiskInfo.policy %{buildroot}%{_datadir}/polkit-1/actions/io.github.OldFaBer.LnxDiskInfo.policy

%files
%license LICENSE
%doc README.md
%{_bindir}/lnxdiskinfo
%{_libexecdir}/lnxdiskinfo-probe
%{_datadir}/lnxdiskinfo/
%{_datadir}/applications/io.github.OldFaBer.LnxDiskInfo.desktop
%{_datadir}/polkit-1/actions/io.github.OldFaBer.LnxDiskInfo.policy

%changelog
* Sun Nov 29 2026 Old-FaBer - 0.1.0-1
- Initial release.
