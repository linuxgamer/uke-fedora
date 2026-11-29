# SPDX-License-Identifier: GPL-3.0-only
"""Build the optional Uke Iris VA-API RPM for Fedora AArch64."""

import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlopen

from compose_console import FEDORA_RELEASE, install_root
from device_helpers import HARDWARE_SOURCE
from source_tree import export_source, source_revision
from stage_senemos import PIN, sha256


BUILD = PIN.parents[1] / "build"
VIDEO = Path("components/uke-video")
DEPENDENCIES = (
    "rpm-build", "redhat-rpm-config", "bash", "jq", "gcc-c++", "meson", "ninja-build",
    "patch", "pkgconf-pkg-config", "libva-devel", "libdrm-devel", "mesa-libEGL-devel",
    "mesa-libgbm-devel", "mesa-libGLES-devel",
)


def build_rpm(work, fedora_release, archive):
    builder = work / "builder"
    install_root(builder, fedora_release, DEPENDENCIES, BUILD / "cache/dnf" / fedora_release)
    hardware = builder / "source"
    export_source(HARDWARE_SOURCE, source_revision(HARDWARE_SOURCE), hardware, work, VIDEO)
    component = hardware / VIDEO
    pin = json.loads((component / "manifests/upstream-pins.json").read_text())["upstream"]
    pinned_archive = component / "references" / f"libva-v4l2-{pin['commit']}.tar.gz"
    if archive is None:
        with urlopen(pin["archive_url"], timeout=30) as response, pinned_archive.open("wb") as file:
            shutil.copyfileobj(response, file)
    else:
        shutil.copyfile(archive, pinned_archive)
    if sha256(pinned_archive) != pin["archive_sha256"]:
        raise ValueError("VA-API source archive does not match the upstream pin")

    with ExitStack() as mounts:
        for name in ("dev", "proc"):
            destination = builder / name
            destination.mkdir(exist_ok=True)
            subprocess.run(["mount", "-o", "bind,ro", f"/{name}", destination], check=True)
            mounts.callback(subprocess.run, ["umount", destination], check=True)
        subprocess.run(["chroot", builder, "/usr/bin/bash", f"/source/{VIDEO}/packaging/source.sh",
                        "/rpmbuild"], check=True)
        srpm, = (builder / "rpmbuild/SRPMS").glob("uke-vaapi-v4l2-*.src.rpm")
        subprocess.run(["chroot", builder, "/usr/bin/env", "PKG_CONFIG=/usr/bin/pkgconf",
                        "/usr/bin/rpmbuild", "--rebuild", "--define", "_topdir /rpmbuild",
                        f"/rpmbuild/SRPMS/{srpm.name}"], check=True)
    rpm, = (builder / "rpmbuild/RPMS/aarch64").glob("uke-vaapi-v4l2-[0-9]*.aarch64.rpm")
    output = BUILD / "out/vaapi" / rpm.name
    output.parent.mkdir(parents=True, exist_ok=True)
    rpm.replace(output)
    print(f"{sha256(output)}  {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-archive", type=Path, help="use a local copy of the pinned upstream tarball")
    parser.add_argument("--fedora-release", default=FEDORA_RELEASE, help="default: %(default)s")
    args = parser.parse_args()
    if sys.platform != "linux" or os.geteuid() != 0:
        parser.error("Run as root on Linux or in a WSL2 Linux distro")
    if not args.fedora_release.isascii() or not args.fedora_release.isdecimal():
        parser.error("Fedora release must be a release number")
    work = BUILD / "work"
    work.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(prefix="vaapi-rpm-", dir=work) as temporary:
            build_rpm(Path(temporary), args.fedora_release, args.source_archive)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"VA-API RPM build failed: {exc}\n")


if __name__ == "__main__":
    main()
