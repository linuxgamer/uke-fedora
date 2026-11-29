# Desktop and console defaults

Every image includes the port's Plasma, GNOME and Phosh settings and Noto Color Emoji. The desktop packages, default boot target, login manager and first-run setup still depend on the image profile. Each desktop reads its own settings, and existing user overrides take precedence. Reboot after installing a desktop to activate any input helpers started by udev.

### Plasma rotation

New Plasma and Plasma Mobile sessions enable automatic rotation for the built-in `DSI-1` panel. The default uses KWin's output configuration format from the upstream Uke integration and applies rotation regardless of KWin's tablet-mode status. An existing user display configuration takes precedence. [Upstream Uke display defaults](https://github.com/MCC45TR/uke-linux-hardware-support/blob/0a27cd293fc6ce5758aab631be83c3bfe16277ff/components/uke-desktop-integration/packaging/kwinoutputconfig.json)

### Desktop defaults

Plasma and Plasma Mobile share the same KWin, PowerDevil, and Screen Locking defaults. The built-in `DSI-1` panel uses 250% scaling. The power button and lid closure request display blanking, inactivity requests suspend, and automatic locking defaults to **Never** with lock after waking from sleep off. Users can change these defaults in System Settings. [KWin output configuration](https://github.com/KDE/kwin/blob/v6.8.3/src/outputconfigurationstore.cpp) | [PowerDevil settings](https://github.com/KDE/powerdevil/blob/v6.8.3/PowerDevilProfileSettings.kcfg) | [Screen Locking page](https://github.com/KDE/kscreenlocker/blob/v6.8.3/kcm/ui/main.qml)

Both Plasma profiles include Discover with Fedora's PackageKit backend for RPM software. The combined image labels the touch-oriented app **Plasma Mobile Settings** and keeps **System Settings** for the full KDE settings interface. [Fedora Discover package](https://packages.fedoraproject.org/pkgs/plasma-discover/plasma-discover/) | [Fedora PackageKit backend](https://packages.fedoraproject.org/pkgs/plasma-discover/plasma-discover-packagekit/)

GNOME and Phosh + GNOME include **Software** with Fedora's DNF5 backend for browsing and updating RPM apps. [Fedora GNOME Software package](https://packages.fedoraproject.org/pkgs/gnome-software/gnome-software/)

GNOME and Phosh use Fedora's GSettings schemas to enable idle suspend on battery and AC, allow automatic rotation, and disable idle locking. Automatic brightness defaults to off. When enabled in GNOME 51, Uke Automatic Brightness preserves the full slider range and uses the ambient target at the midpoint. Noto Sans Mono is the default terminal font. Both desktops request 3200×2136 at 144 Hz on `DSI-1` and use about 267% scaling, the closest supported scale to 250% at this resolution. GNOME enables its built-in on-screen keyboard. In a signed-in GNOME session the power key toggles the display and the cover blanks and restores the built-in display on an undocked tablet. Idle suspend and the system-menu suspend action remain available. Phosh uses the Stevia keyboard provider and locks the session before system suspend. On the tested tablet, Phosh's display settings fell back to 60 Hz when asked to restore 144 Hz. [GNOME on-screen keyboard](https://github.com/GNOME/gnome-shell/blob/51.1/js/ui/keyboard.js) | [Mutter supported scales](https://github.com/GNOME/mutter/blob/51.1/src/backends/meta-monitor.c) | [Phosh suspend and screen locking](https://github.com/PhoshMobi/phosh/blob/v0.57.0/src/screen-saver-manager.c)

The base udev rule lets libinput infer touch mode from actual input devices because the hall tablet-mode switch can report laptop mode on a bare tablet. GNOME exposes Auto Rotate in Quick Settings and Displays when Mutter manages the panel orientation. The magnetic cover uses a separate lid input. [Mutter touch-mode selection](https://github.com/GNOME/mutter/blob/51.1/src/backends/native/meta-seat-impl.c)

### Phosh workarounds

#### An app disappears from the overview

If an app window stays open after its card disappears from the Phosh overview, set the window button layout explicitly. Run this in the Phosh terminal as your regular user. This sets the window layout for your account in both Phosh and GNOME.

```sh
gsettings set org.gnome.desktop.wm.preferences button-layout 'appmenu:close'
```

#### The keyboard opens as soon as you launch Settings

This workaround is optional. It makes the keyboard open manually in GNOME Settings, including when you tap the search field. Leave **Enable On Screen Keyboard** on in Phosh Mobile Settings. When you want to type in GNOME Settings, press and hold the center of the bar at the bottom of the screen.

The commands below add GNOME Settings to Stevia’s stock exception list alongside Calculator. If you’ve customized the list, copy your existing app IDs from the first command into the list in the second command. [Stevia keyboard settings](https://github.com/PhoshMobi/stevia/blob/v0.57.0/data/mobi.phosh.osk.gschema.xml)

```sh
gsettings get mobi.phosh.osk ignore-activation
gsettings set mobi.phosh.osk ignore-activation "['org.gnome.Calculator', 'org.gnome.Settings']"
```

### Plasma graphics

Senemos exposes Adreno rendering and display scanout as separate DRM devices. The compositor launcher lists the Adreno render node first and the display controller second for Plasma Login and signed-in Plasma sessions. The launcher checks the device nodes and respects an explicit KWin device selection. The Plasma Login greeter delegates lid handling only while its compositor runs. The display input helper uses KScreen for Plasma and Plasma Login and Mutter for the signed-in GNOME session. Its GNOME service takes over the lid switch for the duration of the session. [KWin render-device selection](https://github.com/KDE/kwin/blob/v6.8.3/src/compositor.cpp)

### Native hardware video

The pinned Senemos package includes the Qualcomm Iris driver. When the firmware ZIP includes the pinned VPU blob, the rootfs supplies it at `/usr/lib/firmware/qcom/uke/vpu30_2v.mbn`. Check the kernel journal for `qcom-iris`, then validate native V4L2 decode and encode with real workloads. Applications that use VA-API also need the [optional Iris VA-API package](../build/README.md#build-the-optional-iris-va-api-package). [Upstream video test matrix](https://github.com/MCC45TR/uke-linux-hardware-support/blob/0a27cd293fc6ce5758aab631be83c3bfe16277ff/components/uke-video/docs/TEST-MATRIX.md)

### TTY framebuffer keyboard

The builder reads the [BuffyBox submodule](../../rootfs/tty/buffybox) at `d0f52495f7f3afa8839eef4b19f43f4ca1243107` and its nested LVGL submodule at `85aa60d18b3d5e5588d7b247abf90198f07c8a63`. It builds the framebuffer backend with Fedora build dependencies and caches the resulting keyboard. These revisions come from the fork's keyboard recipe. [Fork source lock](https://github.com/linuxgamer/uke-linux-hardware-support/blob/847a00492f91285d84dfe2ab5c85d6260b53aee9/uke-console-input/source-lock.json)

To use the local `buffybox-3.6.0-with-lvgl.tar.xz` source bundle, pass its path with `--tty-keyboard-source`. The accepted archive SHA-256 is `e33d332ae6638652b95417dbf570fbe681d984593d2af22e127c06f3d7262327`.

The TTY service uses the Senemos NT36532 touch device, `/dev/fb0` and `uinput`. Senemos 7.3.5-47 enables `CONFIG_FB`, `CONFIG_FB_DEVICE`, and `CONFIG_DRM_FBDEV_EMULATION`. On the Xiaomi Pad 7 the running kernel exposes `/dev/fb0` through MSM DRM. Keep a USB keyboard available for the first tablet test.

To switch a TTY installation to graphical boot, install the desktop and display manager, create a regular account, enable the display manager, and set the default boot target to `graphical.target`. After reboot, the display manager stops the framebuffer keyboard before starting. A text boot still starts Buffyboard when the display manager is inactive.
