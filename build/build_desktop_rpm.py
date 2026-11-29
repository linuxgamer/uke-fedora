# SPDX-License-Identifier: GPL-3.0-only
"""Build the Uke desktop-defaults RPM from the shared desktop files."""

import argparse
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

from compose_console import FEDORA_RELEASE
from package_console import OVERLAY, PROJECT, overlay_files
from stage_senemos import sha256


DESKTOP_SOURCE = OVERLAY / "desktop"
SPEC = DESKTOP_SOURCE / "uke-desktop-defaults.spec"
LICENSE = PROJECT / "LICENSE"
BUILD = PROJECT / "build"


def desktop_payload():
    return [path for path in overlay_files(DESKTOP_SOURCE)
            if not path.is_relative_to(DESKTOP_SOURCE / "usr/local")]


def build_desktop_rpm(work, fedora_release, *, with_source=False):
    topdir = work / "rpmbuild"
    sources = topdir / "SOURCES"
    sources.mkdir(parents=True)
    with tarfile.open(sources / "uke-desktop-defaults.tar.gz", "w:gz") as archive:
        archive.add(LICENSE, arcname="LICENSE")
        for path in desktop_payload():
            archive.add(path, arcname=path.relative_to(DESKTOP_SOURCE).as_posix())
    subprocess.run(
        ["rpmbuild", "-ba" if with_source else "-bb", "--define", f"_topdir {topdir}",
         "--define", f"dist .fc{fedora_release}", SPEC],
        check=True,
    )
    binary, = (topdir / "RPMS/noarch").glob("uke-desktop-defaults-*.noarch.rpm")
    return (binary, *sorted((topdir / "SRPMS").glob("uke-desktop-defaults-*.src.rpm")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fedora-release", default=FEDORA_RELEASE, help="default: %(default)s")
    args = parser.parse_args()
    if not args.fedora_release.isascii() or not args.fedora_release.isdecimal():
        parser.error("Fedora release must be a release number")
    work = BUILD / "work"
    work.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(prefix="desktop-rpm-", dir=work) as temporary:
            packages = build_desktop_rpm(Path(temporary), args.fedora_release, with_source=True)
            output = BUILD / "out/desktop-rpm"
            output.mkdir(parents=True, exist_ok=True)
            for package in packages:
                target = output / package.name
                shutil.move(package, target)
                print(f"{sha256(target)}  {target}")
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Desktop-defaults RPM build failed: {exc}\n")


if __name__ == "__main__":
    main()
