# Release status and tablet testing

[Release 2](https://github.com/linuxgamer/uke-fedora/releases/tag/r2) offers two Fedora 45 images for the Xiaomi Pad 7 and POCO Pad X1 (`uke`). The hardware results below are from Xiaomi Pad 7 and identify the tested image or session. A rebuilt image needs its own clean-install and recovery checks.

## Preview status

| Profile | Xiaomi Pad 7 evidence | Remaining checks |
| --- | --- | --- |
| **KDE** | On a local build with the Release 2 kernel payload, touch-only setup worked and the same account switched between Plasma Mobile and desktop Plasma. Both sessions passed basic app and touch checks. Short suspend and touch or power-button wake were observed on local builds. | Repeat clean setup, cold boot, slot-A acknowledgement and both sessions on the downloadable revision. |
| **Phosh + GNOME** | On a local rebuild, Phosh booted at 144 Hz and Stevia typed and followed text focus. GNOME testing also confirmed auto-rotation, the brightness slider with automatic brightness enabled, and opening and closing the cover while the panel was blanked. | Retest the exact downloadable pair. Phosh can fall back to 60 Hz when selecting 144 Hz and can lose a running app’s overview card. GNOME lid-only wake from system suspend still needs a matched kernel fix. [Phosh workarounds](rootfs/DESKTOPS.md#phosh-workarounds) |
| **TTY** | The stand-alone Fedora 45 image with Buffyboard passed host checks. | Verify touch-only password setup, console typing and the transition to an installed graphical session. |

POCO Pad X1 still needs a separate hardware pass. Camera capture, hibernation and offline charging remain outside Release 2 coverage.

- **Hardware checks on earlier images.** Plasma used Freedreno for native EGL and Xwayland GLX. Internal speakers, four-channel microphone capture, Bluetooth, rotation, ext4 growth, zram and slot-A acknowledgement were exercised. The PMIC restored the clock during an offline cold boot after the initial network sync. Native Iris H.264 and HEVC encode/decode and VP9 decode were tested with the optional firmware. The stand-alone VA-API RPM still needs installed playback testing.
- **Known limitations.** On one access point, the PC lost LAN access to the tablet after idle while the tablet could still reach the internet. A Windows hotspot passed the same interval. A slow Discover launch recovered on retry. The battery can discharge on a low-power USB data port while the kernel reports Charging.
- **Accessories.** Touch alignment across every orientation, stylus, docks and external displays still need coverage. Focus Keyboard validation requires a tester with the accessory.

## Qualify an image

1. Build from the source revision linked in the release or download one matched pair. Verify both image hashes, the filesystem and the boot identity on the host.
2. Follow the [installation guide](INSTALL.md) on the hardware. Record the device model, firmware, image hashes, first boot, cold boot and slot-A acknowledgement. Preserve slot B.
3. Use the [desktop checklist](TESTING.md#desktop-support-checklist) for each offered session. Record panel blanking and wake from system suspend separately. Test recovery and return to the matching stock ROM before declaring those paths verified.

- [Remaining feature parity](PARITY.md)
- [Build and firmware inputs](build/README.md)
- [Kernel source and updates](kernel/README.md)
- [Root filesystem](rootfs/README.md)
