# Pogo keyboard support (WN8030 + genuine MiAuth)

This is the complete userspace + driver source for the pogo pin keyboard on the
Xiaomi Pad 7 (`uke`), as validated on the device. It closes
[#1](https://github.com/linuxgamer/uke-fedora/issues/1).

## How it works

The keyboard MCU (Nanosic WN8030) only reports input after a MiAuth handshake:

1. The HID driver (`hid-nanosic-wn8030.c`, GPL-2.0) forwards the MCU's UID and
   challenge over `/dev/nanosic_auth` when `mi_auth=1`.
2. `uke-keyboard-auth` reads the challenge and asks the signed `devauth` TrustZone
   application (loaded through `qteesupplicant`/`sfs_config`) for a token.
3. The token is written back to the kernel driver, which answers the MCU. The
   keyboard then enumerates normally.

The signed `devauth` TA is Xiaomi firmware (`modem_a` partition,
`image/devauth.*`); it is included at `usr/lib/uke-keyboard-auth/devauth.mbn`
because it cannot be rebuilt from source.

## Files

- `hid-nanosic-wn8030.c` - HID driver source, vendored from
  `map220v/sm8550-mainline` (GPL-2.0) with the uke `mi_auth` gate.
- `../rootfs/etc/modprobe.d/nanosic-mi-auth.conf` - enables `mi_auth=1`.
- `../rootfs/etc/systemd/system/uke-keyboard-auth.service` - token provider.
- `../rootfs/etc/systemd/system/qteesupplicant.service` - QTEE listener.
- `../rootfs/etc/systemd/system/sfsconfig.service` - secure filesystem setup.
- `../rootfs/usr/libexec/uke-keyboard-auth` - token provider binary (source not
  in the tree).
- `../rootfs/etc/systemd/system/nanosic-backlight.service.d/no-idle-rebind.conf` -
  stops the old idle-rebind workaround from invalidating `/dev/nanosic_auth`.
