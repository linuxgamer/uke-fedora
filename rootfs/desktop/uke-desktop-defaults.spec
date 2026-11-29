Name:       uke-desktop-defaults
Version:    1.0
Release:    1%{?dist}
Summary:    Desktop settings for the Uke Fedora port
License:    GPL-3.0-only
URL:        https://github.com/linuxgamer/uke-fedora
Source0:    %{name}.tar.gz
BuildArch:  noarch
Requires:   glib2
Requires:   python3

%description
Desktop defaults and display input helpers for Fedora on the Xiaomi Pad 7
and POCO Pad X1. Installable with or without a graphical session.

%prep
%setup -q -c

%install
mkdir -p "%{buildroot}"
cp -a etc usr "%{buildroot}/"

%files
%license LICENSE
%dir %{_sysconfdir}/phosh
%dir %{_sysconfdir}/systemd/system/plasmalogin.service.d
%dir %{_sysconfdir}/systemd/user/gnome-session@gnome.target.d
%dir %{_sysconfdir}/systemd/user/plasma-kwin_wayland.service.d
%dir %{_sysconfdir}/systemd/user/plasma-login-kwin_wayland.service.d
%dir %{_datadir}/gnome-shell
%dir %{_datadir}/gnome-shell/extensions
%dir %{_datadir}/gnome-shell/extensions/uke-brightness@uke-fedora
%dir %{_datadir}/uke
# Retain the existing image paths so RPM can adopt the files on installed tablets.
%config(noreplace) %{_sysconfdir}/phosh/phoc.ini
%config(noreplace) %{_sysconfdir}/systemd/system/plasmalogin.service.d/70-uke-greeter-audio.conf
%config(noreplace) %{_sysconfdir}/systemd/system/uke-plasma-display-input@.service
%config(noreplace) %{_sysconfdir}/systemd/user/gnome-session@gnome.target.d/70-uke-lid.conf
%config(noreplace) %{_sysconfdir}/systemd/user/plasma-kwin_wayland.service.d/70-uke-render-node.conf
%config(noreplace) %{_sysconfdir}/systemd/user/plasma-login-kwin_wayland.service.d/70-uke-render-node.conf
%config(noreplace) %{_sysconfdir}/systemd/user/uke-gnome-lid.service
%config(noreplace) %{_sysconfdir}/systemd/user/uke-plasma-greeter-lid.service
%config(noreplace) %{_sysconfdir}/udev/rules.d/70-uke-plasma-touch-wake.rules
%config(noreplace) %{_sysconfdir}/xdg/kscreenlockerrc
%config(noreplace) %{_sysconfdir}/xdg/kwinoutputconfig.json
%config(noreplace) %{_sysconfdir}/xdg/monitors.xml
%config(noreplace) %{_sysconfdir}/xdg/powerdevilrc
%{_libexecdir}/uke-kwin-wayland.py
%{_libexecdir}/uke-plasma-touch-wake.py
%{_datadir}/glib-2.0/schemas/90-uke-fedora.gschema.override
%{_datadir}/glib-2.0/schemas/91-uke-fedora-gnome.gschema.override
%{_datadir}/gnome-shell/extensions/uke-brightness@uke-fedora/extension.js
%{_datadir}/gnome-shell/extensions/uke-brightness@uke-fedora/metadata.json
%{_datadir}/uke/greeter-wireplumber.conf
%{_datadir}/uke/plasma-greeter-tmpfiles.conf
