#!/usr/bin/env python3
"""Offline, read-only native handoff inspection. Never extracts or runs an installer."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import tarfile

try:
    from .prepare_physical_test import inspect_source_archive, verify_sums
    from .prepare_ui_upgrade import current_package_from_preflight, validate_candidate
    from .review_ui_package import read_package
except ImportError:
    from prepare_physical_test import inspect_source_archive, verify_sums
    from prepare_ui_upgrade import current_package_from_preflight, validate_candidate
    from review_ui_package import read_package


HEX40 = re.compile(r"[0-9a-f]{40}\Z")


def _presence(files: tuple[Path, ...], name: str) -> bool:
    if any(p.is_symlink() for p in files):
        raise ValueError(f"Symlink in {name} refused")
    present = [p.exists() or p.is_symlink() for p in files]
    if any(present) and not all(present):
        raise ValueError(f"Incomplete {name}: expected all of {[p.name for p in files]}")
    return all(present)


def _reject_symlink_directory(path: Path | None, name: str) -> None:
    if path is None:
        return
    if path.is_symlink():
        raise ValueError(f"Symlink {name} directory refused")
    if path.exists() and not path.is_dir():
        raise ValueError(f"{name} path is not a directory")


def _inspect_candidate_triplet(candidate: Path, review: Path, sums: Path,
                               expected_version: str, label: str) -> dict:
    entries = verify_sums(sums, (candidate, review))
    candidate_bytes = read_package(candidate)
    if hashlib.sha256(candidate_bytes).hexdigest() != entries[candidate.name]:
        raise ValueError(f"{label} package changed during offline preflight")
    if review.stat().st_size > 1024 * 1024:
        raise ValueError(f"{label} review JSON exceeds 1 MiB")
    review_bytes = review.read_bytes()
    if hashlib.sha256(review_bytes).hexdigest() != entries[review.name]:
        raise ValueError(f"{label} review changed during offline preflight")
    return validate_candidate(json.loads(review_bytes.decode("utf-8")),
                              candidate_bytes, expected_version)


def preflight(*, incoming: Path, repository_commit: str, expected_version: str,
              expected_current_version: str, current_preflight: Path | None = None,
              host_candidate_dir: Path | None = None,
              local_pins: Path | None = None) -> dict:
    if not HEX40.fullmatch(repository_commit):
        raise ValueError("Expected a 40-character lowercase CI main commit SHA")
    _reject_symlink_directory(incoming, "incoming")
    _reject_symlink_directory(host_candidate_dir, "host candidate")
    pins = local_pins or Path(__file__).resolve().parents[1] / "upstreams.json"
    source = incoming / "device-bridge-build.tar.gz"
    sums = incoming / "SHA256SUMS"
    report: dict = {
        "repository_commit": repository_commit,
        "commit_provenance": "provided_by_operator_not_proven_by_sidecar",
        "gate_b": "not_verified", "device_contact": "none",
        "native_build": "not_verified", "installation": "not_verified",
    }
    if not _presence((source, sums), "source handoff"):
        report.update(state="awaiting_source", next_action="Fetch successful main CI source artifact and inner SHA256SUMS")
        return report
    verify_sums(sums, (source,))
    report["source"] = inspect_source_archive(source, expected_version, local_pins=pins)

    candidate = incoming / f"dev.devicebridge.ui_{expected_version}_iphoneos-arm64.deb"
    review = incoming / "candidate-review.json"
    candidate_sums = incoming / "CANDIDATE_SHA256SUMS"
    if not _presence((candidate, review, candidate_sums), "native candidate handoff"):
        if host_candidate_dir is not None:
            host_candidate = host_candidate_dir / candidate.name
            host_review = host_candidate_dir / "candidate-review.json"
            host_sums = host_candidate_dir / "CANDIDATE_SHA256SUMS"
            if _presence((host_candidate, host_review, host_sums), "host-built candidate"):
                host_summary = _inspect_candidate_triplet(
                    host_candidate, host_review, host_sums, expected_version, "Host-built candidate")
                report["host_candidate"] = {
                    "state": "host_built_and_reviewed_not_owner_candidate",
                    "sha256": host_summary["package_sha256"],
                    "version": host_summary["version"],
                }
        report.update(state="awaiting_owner_candidate", next_action=(
            "A host build is not accepted as the device build. Owner builds package-only on iPhone as mobile; return exact .deb, candidate-review.json and CANDIDATE_SHA256SUMS"))
        return report
    candidate_summary = _inspect_candidate_triplet(
        candidate, review, candidate_sums, expected_version, "Owner candidate")
    report["candidate"] = {"state": "reviewed_offline_not_installed",
                           "sha256": candidate_summary["package_sha256"],
                           "version": candidate_summary["version"]}

    if current_preflight is None or not current_preflight.is_file():
        report.update(state="awaiting_current_preflight", next_action=(
            "Obtain current reviewed package preflight for exact installed version; do not infer live device state"))
        return report
    if current_preflight.is_symlink():
        raise ValueError("Symlink current preflight refused")
    current = current_package_from_preflight(json.loads(current_preflight.read_text(encoding="utf-8")),
                                             expected_current_version)
    if current["version"] == candidate_summary["version"]:
        raise ValueError("Candidate and current versions cannot match")
    report["current_preflight"] = {"state": "parsed_offline_not_live_verified",
                                    "package_sha256": current["package_sha256"],
                                    "version": current["version"]}
    report.update(state="ready_to_prepare_pack", next_action=(
        "Run scripts/prepare_physical_test.py with these exact inputs; no phone action authorized"))
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--incoming", type=Path, default=Path("incoming"))
    parser.add_argument("--repository-commit", required=True)
    parser.add_argument("--expected-version", default="0.1.1")
    parser.add_argument("--expected-current-version", default="0.1.0-2+debug")
    parser.add_argument("--current-preflight", type=Path)
    parser.add_argument("--host-candidate-dir", type=Path,
                        help="Optional separate Mac-built candidate trio; never accepted as owner-built")
    args = parser.parse_args()
    print(json.dumps(preflight(**vars(args)), indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, UnicodeError, json.JSONDecodeError, tarfile.TarError) as error:
        raise SystemExit(f"Native handoff preflight failed closed: {error}")
