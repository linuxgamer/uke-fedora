# Remaining feature parity

## Remaining feature parity

| Area | Remaining work |
| --- | --- |
| Desktop profiles | Qualify the exact downloadable KDE and Phosh + GNOME pairs. Verify TTY first login and touchscreen typing separately. Retest Phosh task switching when Fedora packages the upstream launch fix. |
| Video and apps | Test installed playback with the optional Iris VA-API RPM, including VLC, longer Firefox playback, additional codecs and higher resolutions. Plasma provides Discover and GNOME provides Software for Fedora RPMs. Flatpak and Flathub still need coverage. |
| Input and display | Verify multitouch and rotation alignment in all orientations, internal VRR, both panel variants, stylus input and Phosh’s refresh-rate control. Focus Keyboard input, lighting and resume require a tester with the accessory. |
| Graphics | Qualify Vulkan image and transfer workloads, OpenCL compute, and browser GL. Track WebGPU separately because the upstream results are partial. |
| Docks and audio | Verify USB host mode and SuperSpeed, hub peripherals, USB audio, Bluetooth stereo and reconnection, USB Ethernet, and external displays and audio. Qualify external HDR, link modes, and compression with compatible gear. |
| Sensors and power | Check proximity, LED controls, charger and dock suspend/resume, real charge thresholds, thermal behavior, and battery status once its test kernel is available. Measure charger input separately. Qualify POCO NFC tag behavior and infrared where suitable hardware is available. |
| Connectivity and maintenance | Qualify SSH and LAN transfers across networks. Check KDE Connect discovery where offered. Validate optional USB networking alongside CDC ACM. Track MTP and ADB as separate opt-in additions. Qualify signed kernel updates and rollback before offering automatic updates. |

Camera capture, offline charging and hibernation are outside Release 2 coverage. Use the [hardware checklist](extra/README.md) for per-feature evidence. [Legacy hardware table](https://github.com/linuxgamer/uke-fedora/blob/legacy/README.md#hardware-support) · [Upstream hardware table](https://github.com/MCC45TR/uke-linux#hardware-support) · [Video and Flatpak PR](https://github.com/linuxgamer/uke-fedora/pull/23) · [Focus Keyboard PR](https://github.com/linuxgamer/uke-fedora/pull/26)
