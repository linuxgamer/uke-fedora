# Build dependency inventory

The builder produces a Fedora 45 AArch64 root filesystem for `userdata` and a Senemos boot image for `boot_a`. The [build guide](README.md) gives the host setup and commands.

| Stage | Inputs | Verification |
| --- | --- | --- |
| Senemos staging | The pinned `7.3.5-47.fc46.aarch64` core RPM from the Tools release | The RPM hash, original boot payload, embedded kernel and every installed module are checked against the pinned package and its manifests. |
| Slot-A boot | The staged Senemos kernel and the recorded boot header and AVB fields from Global OS3.0.304.0.WOZMIXM | The wrapper checks the CoreSight command-line change, boot identity, Android boot layout and AVB hash footer. |
| Fedora root | Fedora 45 AArch64 RPMs, the selected profile, shared desktop configuration and compiled device helpers | DNF composes the target root. The builder checks the target architecture, RPM scriptlets and SELinux policy. |
| Device firmware | The pinned ZIP and per-device calibration read at runtime from `persist` | Pinned ZIP entries are checked by size and SHA-256. Per-device calibration and addresses stay on the tablet. |
| Image assembly | ext4 tooling, SELinux labels and the Android sparse format | The builder checks the `UKE_LINUX` filesystem label, ext4 consistency and the sparse image’s decoded content. |

## Kernel origin and scope

The Senemos core RPM comes from MCC45TR’s Fedora Rawhide build. It contains the matching kernel, module tree, audio data and the upstream `userdata` boot reference. The original archive was checked against COPR metadata and its published signing key. The core RPM is a build input. Fedora 45 DNF uses its stock repositories for the installed userspace. [Senemos source revision](https://github.com/MCC45TR/senemos-uke-kernel-mainline/commit/38c2f657506822a73a5bc6e7626e08d6c16ecaec) · [Upstream signing fingerprint](https://github.com/MCC45TR/uke-linux/releases/tag/fedora-rawhide-uke-senemos-021126-r4)

The rewrite reuses the slot-A recipe from the previous port and the pinned Senemos payload’s `userdata` selector. Release 1 used Fedora 44 and a separate Senemos `7.2.11-34` kernel and initramfs build. The upstream slot-B and super-partition layouts require different installation procedures. [Release 1](https://github.com/linuxgamer/uke-fedora/releases/tag/r1) · [Slot-A recipe](https://github.com/linuxgamer/uke-fedora-builder/blob/6acd2db2a4c1677c45e7046e228bf416d46bf35e/build-fedora44-boot-a.sh)
