#!/usr/bin/env python3
"""Create a read-only report of the installed Device Bridge UI and matching .deb."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess

try:
    from .review_ui_package import (
        DEFAULT_ARCHITECTURE,
        EXPECTED_PAYLOAD,
        MAX_MEMBER_SIZE,
        MAX_TOTAL_PAYLOAD_SIZE,
        PACKAGE,
        read_package,
        review_package_bytes,
    )
except ImportError:  # Direct execution on iPhone has scripts/ on sys.path.
    from review_ui_package import (
        DEFAULT_ARCHITECTURE,
        EXPECTED_PAYLOAD,
        MAX_MEMBER_SIZE,
        MAX_TOTAL_PAYLOAD_SIZE,
        PACKAGE,
        read_package,
        review_package_bytes,
    )


DPKG_QUERY = "/var/jb/usr/bin/dpkg-query"
SAFE_ENV = {
    "PATH": "/var/jb/usr/bin:/var/jb/usr/sbin:/usr/bin:/bin:/usr/sbin:/sbin",
    "HOME": "/var/mobile",
    "LANG": "C",
}
ALLOWED_STATUS = {"install ok installed", "install ok triggers-awaited"}
QUERY_FORMAT = r"${Status}\t${Version}\t${Architecture}"
DIRECTORY_FLAGS = (
    os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
)
FILE_FLAGS = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)


def installed_package_state(*, dpkg_query: str = DPKG_QUERY,
                            run_process=subprocess.run) -> tuple[str, str]:
    try:
        result = run_process(
            [dpkg_query, "-W", f"-f={QUERY_FORMAT}", PACKAGE],
            capture_output=True,
            text=True,
            timeout=10,
            env=SAFE_ENV,
            stdin=subprocess.DEVNULL,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise ValueError("Could not query installed package state") from error
    if result.returncode != 0:
        raise ValueError("Device Bridge UI package is not installed/queryable")
    fields = result.stdout.rstrip("\r\n").split("\t")
    if len(fields) != 3 or fields[0] not in ALLOWED_STATUS:
        raise ValueError("Package manager does not report the UI package installed")
    status, version, architecture = fields
    if not version or architecture != DEFAULT_ARCHITECTURE:
        raise ValueError("Installed package version or architecture is invalid")
    return version, architecture


def _layout(system_root, uid):
    """Validate the three rootless aliases without traversing any symlinks."""
    def link(parent, name):
        fd = os.open(system_root, DIRECTORY_FLAGS)
        try:
            for part in parent:
                child = os.open(part, DIRECTORY_FLAGS, dir_fd=fd)
                os.close(fd)
                fd = child
            info = os.stat(name, dir_fd=fd, follow_symlinks=False)
            if not stat.S_ISLNK(info.st_mode) or info.st_uid != uid:
                raise ValueError("Unexpected rootless alias type or owner")
            return os.readlink(name, dir_fd=fd)
        finally:
            os.close(fd)

    if not (system_root / "var").is_symlink():
        return None
    if not getattr(os, "O_NOFOLLOW", 0):
        raise ValueError("Cannot verify rootless layout without O_NOFOLLOW")
    if link([], "var") != "private/var":
        raise ValueError("Unexpected var alias")
    base = link(["private", "var"], "jb")
    if not re.fullmatch(r"/private/preboot/[A-Fa-f0-9]{96}/dopamine-[A-Za-z0-9]{6}/procursus/?", base):
        raise ValueError("Unexpected bootstrap alias")
    parts = base.strip("/").split("/")
    if link(parts + ["Library", "MobileSubstrate"], "DynamicLibraries") != "/var/jb/usr/lib/TweakInject":
        raise ValueError("Unexpected DynamicLibraries alias")
    return parts


def installed_payload(*, system_root: Path, expected_payload: dict,
                      required_uid: int = 0) -> list[dict]:
    if set(expected_payload) != EXPECTED_PAYLOAD:
        raise ValueError("Reviewed package does not contain the exact UI payload")
    layout = _layout(system_root, required_uid)
    output = []
    total_size = 0
    for relative in sorted(EXPECTED_PAYLOAD):
        expected = expected_payload[relative]
        components = relative.split("/")
        if layout is not None:
            tail = components[2:]
            if tail[:3] == ["Library", "MobileSubstrate", "DynamicLibraries"]:
                tail = ["usr", "lib", "TweakInject"] + tail[3:]
            components = layout + tail
        directory = os.open(system_root, DIRECTORY_FLAGS)
        try:
            for component in components[:-1]:
                child = os.open(component, DIRECTORY_FLAGS, dir_fd=directory)
                os.close(directory)
                directory = child
            descriptor = os.open(components[-1], FILE_FLAGS, dir_fd=directory)
        finally:
            os.close(directory)
        with os.fdopen(descriptor, "rb") as stream:
            info = os.fstat(stream.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != required_uid or
                    info.st_mode & 0o022 or info.st_size > MAX_MEMBER_SIZE):
                raise ValueError(f"Installed UI file has unsafe type, owner, mode or size: {relative}")
            total_size += info.st_size
            if total_size > MAX_TOTAL_PAYLOAD_SIZE:
                raise ValueError("Installed UI payload exceeds the reviewed size limit")
            content = stream.read(MAX_MEMBER_SIZE + 1)
        digest = hashlib.sha256(content).hexdigest()
        if len(content) != info.st_size or info.st_size != expected["size"] or digest != expected["sha256"]:
            raise ValueError(f"Installed UI file differs from the reviewed package: {relative}")
        output.append({
            "path": relative,
            "mode": oct(stat.S_IMODE(info.st_mode)),
            "size": info.st_size,
            "sha256": digest,
        })
    if _layout(system_root, required_uid) != layout:
        raise ValueError("Bootstrap changed during verification")
    return output


def capture_preflight(package_path: Path, *, system_root: Path = Path("/"),
                      dpkg_query: str = DPKG_QUERY,
                      run_process=subprocess.run, required_uid: int = 0) -> dict:
    version, architecture = installed_package_state(dpkg_query=dpkg_query, run_process=run_process)
    package_bytes = read_package(package_path)
    review = review_package_bytes(
        package_bytes,
        expected_version=version,
        expected_architecture=architecture,
    )
    files = installed_payload(
        system_root=system_root,
        expected_payload=review["payload"],
        required_uid=required_uid,
    )
    control = (
        f"Package: {PACKAGE}\n"
        f"Version: {version}\n"
        f"Architecture: {architecture}\n"
    )
    return {
        "installed": True,
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "observation": "owner_local_read_only_package_and_file_check",
        "packages": [{
            "file": package_path.name,
            "sha256": review["package_sha256"],
            "size": review["package_size"],
            "files": files,
            "maintainer_scripts": review["maintainer_scripts"],
            "control": control,
        }],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", required=True, type=Path,
                        help="owner-retained .deb matching the installed package")
    args = parser.parse_args()
    print(json.dumps(capture_preflight(args.package), indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (OSError, UnicodeError, ValueError) as error:
        raise SystemExit(f"Current package preflight failed closed: {error}")
