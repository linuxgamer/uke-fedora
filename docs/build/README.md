# Build the images

Use a Fedora Linux build host or a Fedora distro under WSL2. In WSL2, put the checkout on the Linux filesystem so the builder can preserve Linux metadata and use hard links for staging. Use Python 3.12 or newer and build as root.

```sh
sudo dnf5 install git-core python3 dnf5 rpm rpm-build systemd systemd-udev e2fsprogs libselinux android-tools
git submodule update --init --recursive --depth 1
```

On x86_64, also install `qemu-user-static-aarch64` for RPM scriptlets and the chroot check. Check that `/proc/sys/fs/binfmt_misc/qemu-aarch64` exists and reports `enabled`.

If DNF times out fetching Fedora mirror lists on WSL2, try adding `ip_resolve=4` under `[main]` in the distro's `/etc/dnf/dnf.conf`. This resolved the timeouts on the Fedora 45 test instance.

Download the pinned Senemos core RPM and `console-firmware-iris.zip` from the [Tools release](https://github.com/linuxgamer/uke-fedora/releases/tag/tools). Verify the downloads against its `SHA256SUMS` and place both files under `build/inputs/local/` in a checkout of the source revision linked in Release 2.

```sh
sudo python3 build/build.py \
  --profile kde \
  --senemos-rpm build/inputs/local/senemos-uke-linux-kernel-mainline-core-7.3.5-47.fc46.aarch64.rpm \
  --firmware-zip build/inputs/local/console-firmware-iris.zip
```

- [Build inputs](INPUTS.md)
- [Build cache and disk use](CACHE.md)

Use `--profile phosh-gnome` for the other Release 2 image. The builder prints the output folder for each profile. A fresh build downloads Fedora packages and pinned source submodules. Mirror updates can change the Fedora package versions in a new build.

## Build just the root filesystem

On GitHub, open **Actions → Build Fedora rootfs → Run workflow** and choose a desktop profile and Fedora release. The workflow downloads the pinned Tools release inputs and publishes `userdata.img`, `manifest.json` and `SHA256SUMS` as a run artifact for seven days. Fedora 45 is the release target.

Locally, add `--rootfs-only` to the build command to generate the same files under `build/out/rootfs/<profile>/`. This skips wrapping the boot image. Use a matching Senemos slot-A boot image for tablet testing.

## Build the desktop-defaults RPM separately

The image builder builds and installs `uke-desktop-defaults` into every Fedora profile. To produce the binary RPM and its matching source RPM separately, run this on a Fedora build host.

```sh
python3 build/build_desktop_rpm.py
```

The RPMs and their printed SHA-256 hashes are under `build/out/desktop-rpm/`. To adopt the defaults on an existing image, copy the noarch RPM to the tablet and run `sudo dnf install ./uke-desktop-defaults-*.noarch.rpm`. Files shipped under `/etc` keep their existing paths. RPM preserves local edits and may leave the vendor copy next to them as an `.rpmnew` file.

## Build the optional Iris VA-API package

Initialize the same submodules and use the same Fedora build host as for the images.

```sh
sudo python3 build/build_vaapi.py
```

The builder uses the pinned upstream source and RPM spec in the hardware-support submodule. It writes the Fedora AArch64 RPM to `build/out/vaapi/` and prints its SHA-256. Use `--source-archive` with a local copy of the pinned tarball when building without access to the upstream download.

Copy the RPM to the tablet and install it with `sudo dnf install ./uke-vaapi-v4l2-*.aarch64.rpm`. Use an image built with the optional Iris firmware. Install `libva-utils` to check automatic driver selection with `vainfo --display drm --device /dev/dri/renderD128`. The RPM is installed separately from the image and can be removed with `sudo dnf remove uke-vaapi-v4l2`.
