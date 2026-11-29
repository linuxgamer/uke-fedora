# Root filesystem

The builder uses Fedora’s AArch64 repositories for the base root and stock hardware services such as BlueZ and UPower. The port keeps its device configuration and services in `rootfs/`.

DNF composes the base from [the common package list](../../rootfs/packages.txt) and the selected [profile](../../rootfs/profiles.toml), and installs the shared `uke-desktop-defaults` RPM. The packager adds profile-specific files, firmware and matching Senemos modules and audio data. The local Plasma Mobile Settings launcher remains an image overlay because it shadows Fedora’s launcher with the same desktop ID. All profiles include DNF with the COPR plugin, NetworkManager, BlueZ, and the diagnostics tools `evtest`, `lsusb`, and `ip`. [Build the desktop-defaults RPM](../build/README.md#build-the-desktop-defaults-rpm-separately)

| Build profile | First login |
| --- | --- |
| `plasma` (default) | Plasma Setup creates the local account. Plasma Login Manager launches KDE Plasma. |
| `gnome` | GNOME Initial Setup creates the local account. GDM offers GNOME. |
| `kde` | Plasma Setup creates the local account. Plasma Login Manager preselects Plasma Mobile and also offers desktop Plasma. |
| `phosh-gnome` | GNOME Initial Setup creates the local account. GDM offers Phosh and GNOME, with Phosh configured as the fallback. |
| `tty` | `systemd-firstboot` prompts for a root password on tty1. Buffyboard provides touch input on the framebuffer. |

Graphical profiles use Fedora's default zram swap configuration. After boot, check it with `swapon --show`.

The packaged root account starts unprovisioned. The target initializes its machine ID on first boot. [systemd-firstboot](https://www.freedesktop.org/software/systemd/man/latest/systemd-firstboot.html)

- [Boot, power, and clock](RUNTIME.md)
- [Desktop and console defaults](DESKTOPS.md)
- [Device integration](DEVICE-INTEGRATION.md)
