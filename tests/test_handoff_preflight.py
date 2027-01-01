"""Offline handoff contract tests; no device, installer, or network interaction."""
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

from scripts.handoff_preflight import preflight
from scripts.prepare_device_bundle import _write_deterministic_archive, _write_manifest
from scripts.review_ui_package import review_package_bytes
from test_prepare_physical_test import candidate_package, current_preflight


VERSION = "0.1.1"
COMMIT = "4e2e06923d266243030bc2e22de7cb027c2cf36b"
CURRENT_VERSION = "0.1.0-2+debug"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class HandoffPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.incoming = self.root / "incoming"
        self.incoming.mkdir()
        self.pins = self.root / "upstreams.json"
        self.pins.write_text('{"ios-mcp": "pinned"}')
        self.source_root = self.root / "device-bridge-build"
        self.source_root.mkdir()
        source_files = {
            "CANDIDATE_VERSION": f"{VERSION}\n",
            "upstreams.json": self.pins.read_text(),
            "executor/control": f"Package: dev.devicebridge.ui\nVersion: {VERSION}\n",
            "build-check.sh": "#!/bin/sh\nexit 0\n",
            "package-candidate.sh": "#!/bin/sh\nexit 0\n",
            "tools/review_ui_package.py": "# synthetic reviewer\n",
            "fixture/main.m": "// synthetic fixture\n",
            "fixture/control": "Package: dev.devicebridge.fixture\n",
        }
        for name, content in source_files.items():
            destination = self.source_root / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content)

    def run_preflight(self, **overrides):
        args = dict(incoming=self.incoming, repository_commit=COMMIT,
                    expected_version=VERSION, expected_current_version=CURRENT_VERSION,
                    local_pins=self.pins)
        args.update(overrides)
        return preflight(**args)

    def write_source(self, update_manifest=True):
        if update_manifest:
            _write_manifest(self.source_root)
        source = self.incoming / "device-bridge-build.tar.gz"
        if source.exists():
            source.unlink()
        _write_deterministic_archive(self.source_root, source)
        self.write_outer_sums()
        return source

    def write_outer_sums(self):
        source = self.incoming / "device-bridge-build.tar.gz"
        (self.incoming / "SHA256SUMS").write_text(f"{sha256(source)}  {source.name}\n")

    def write_candidate(self):
        candidate = self.incoming / f"dev.devicebridge.ui_{VERSION}_iphoneos-arm64.deb"
        candidate.write_bytes(candidate_package(VERSION))
        review = self.incoming / "candidate-review.json"
        review.write_text(json.dumps(review_package_bytes(candidate.read_bytes(), expected_version=VERSION)))
        self.write_candidate_sums()
        return candidate, review

    def write_candidate_sums(self):
        candidate = self.incoming / f"dev.devicebridge.ui_{VERSION}_iphoneos-arm64.deb"
        review = self.incoming / "candidate-review.json"
        (self.incoming / "CANDIDATE_SHA256SUMS").write_text(
            f"{sha256(candidate)}  {candidate.name}\n"
            f"{sha256(review)}  {review.name}\n"
        )

    def write_separate_candidate(self, directory):
        directory.mkdir()
        candidate = directory / f"dev.devicebridge.ui_{VERSION}_iphoneos-arm64.deb"
        candidate.write_bytes(candidate_package(VERSION))
        review = directory / "candidate-review.json"
        review.write_text(json.dumps(review_package_bytes(candidate.read_bytes(), expected_version=VERSION)))
        sums = directory / "CANDIDATE_SHA256SUMS"
        sums.write_text(f"{sha256(candidate)}  {candidate.name}\n{sha256(review)}  {review.name}\n")
        return candidate, review, sums

    def write_malicious_tar(self, *, name, symlink=False):
        archive_path = self.incoming / "device-bridge-build.tar.gz"
        with tarfile.open(archive_path, mode="w:gz") as archive:
            member = tarfile.TarInfo(name)
            member.mtime = 0
            member.uid = 0
            member.gid = 0
            member.mode = 0o644
            if symlink:
                member.type = tarfile.SYMTYPE
                member.linkname = "/outside"
                archive.addfile(member)
            else:
                blob = b"malicious"
                member.size = len(blob)
                archive.addfile(member, io.BytesIO(blob))
        self.write_outer_sums()

    def test_requires_canonical_ci_commit(self):
        with self.assertRaisesRegex(ValueError, "40-character"):
            self.run_preflight(repository_commit="abc")

    def test_missing_source_is_reported_without_writing(self):
        self.assertEqual(self.run_preflight()["state"], "awaiting_source")
        self.assertEqual(list(self.incoming.iterdir()), [])

    def test_verified_source_is_still_awaiting_owner_candidate(self):
        self.write_source()
        result = self.run_preflight()
        self.assertEqual(result["state"], "awaiting_owner_candidate")
        self.assertEqual(result["source"]["state"], "verified_offline")
        self.assertEqual(result["source"]["source_files"], 8)
        self.assertEqual(result["gate_b"], "not_verified")
        self.assertEqual(result["device_contact"], "none")

    def test_separate_host_candidate_is_reported_but_never_promoted(self):
        self.write_source()
        host_dir = self.root / "host-build"
        self.write_separate_candidate(host_dir)
        result = self.run_preflight(host_candidate_dir=host_dir)
        self.assertEqual(result["state"], "awaiting_owner_candidate")
        self.assertEqual(result["host_candidate"]["state"],
                         "host_built_and_reviewed_not_owner_candidate")
        self.assertEqual(result["native_build"], "not_verified")
        self.assertEqual(result["gate_b"], "not_verified")
        self.assertEqual(result["device_contact"], "none")

    def test_separate_host_candidate_tampering_fails_closed(self):
        self.write_source()
        host_dir = self.root / "host-build"
        candidate, _, _ = self.write_separate_candidate(host_dir)
        candidate.write_bytes(candidate.read_bytes() + b"tampered")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            self.run_preflight(host_candidate_dir=host_dir)

    def test_rejects_symlinked_host_candidate_directory(self):
        self.write_source()
        host_dir = self.root / "host-build"
        self.write_separate_candidate(host_dir)
        redirected = self.root / "redirected-host-build"
        redirected.symlink_to(host_dir, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "Symlink host candidate directory"):
            self.run_preflight(host_candidate_dir=redirected)

    def test_rejects_symlinked_incoming_directory(self):
        self.write_source()
        redirected = self.root / "redirected-incoming"
        redirected.symlink_to(self.incoming, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "Symlink incoming directory"):
            self.run_preflight(incoming=redirected)

    def test_rejects_wrong_outer_digest(self):
        self.write_source()
        (self.incoming / "SHA256SUMS").write_text(f"{'0' * 64}  device-bridge-build.tar.gz\n")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            self.run_preflight()

    def test_rejects_inner_digest_mismatch_even_if_outer_is_rehashed(self):
        self.write_source()
        (self.source_root / "executor/control").write_text(f"Version: {VERSION}\n# tampered\n")
        self.write_source(update_manifest=False)
        with self.assertRaisesRegex(ValueError, "Inner source SHA-256 mismatch"):
            self.run_preflight()

    def test_rejects_archive_path_traversal(self):
        self.write_malicious_tar(name="device-bridge-build/../outside")
        with self.assertRaisesRegex(ValueError, "Unsafe or noncanonical"):
            self.run_preflight()

    def test_rejects_archive_symlink(self):
        self.write_malicious_tar(name="device-bridge-build/fixture/main.m", symlink=True)
        with self.assertRaisesRegex(ValueError, "Non-regular"):
            self.run_preflight()

    def test_rejects_symlinked_source_sidecar(self):
        self.write_source()
        target = self.incoming / "SHA256SUMS"
        target.rename(self.root / "saved-sums")
        target.symlink_to(self.root / "saved-sums")
        with self.assertRaisesRegex(ValueError, "Symlink"):
            self.run_preflight()

    def test_rejects_partial_candidate(self):
        self.write_source()
        self.write_candidate()[1].unlink()
        with self.assertRaisesRegex(ValueError, "Incomplete native candidate"):
            self.run_preflight()

    def test_rejects_tampered_candidate(self):
        self.write_source()
        candidate, _ = self.write_candidate()
        candidate.write_bytes(candidate.read_bytes() + b"tampered")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            self.run_preflight()

    def test_candidate_without_current_preflight_is_not_ready_to_install(self):
        self.write_source()
        self.write_candidate()
        result = self.run_preflight()
        self.assertEqual(result["state"], "awaiting_current_preflight")
        self.assertEqual(result["candidate"]["state"], "reviewed_offline_not_installed")
        self.assertEqual(result["installation"], "not_verified")

    def test_ready_to_prepare_pack_does_not_claim_hardware_success(self):
        self.write_source()
        self.write_candidate()
        current = self.root / "preflight.json"
        current.write_text(json.dumps(current_preflight()))
        result = self.run_preflight(current_preflight=current)
        self.assertEqual(result["state"], "ready_to_prepare_pack")
        self.assertEqual(result["current_preflight"]["state"], "parsed_offline_not_live_verified")
        self.assertEqual(result["gate_b"], "not_verified")
        self.assertEqual(result["native_build"], "not_verified")

    def test_rejects_historical_package_inventory_that_says_not_installed(self):
        self.write_source()
        self.write_candidate()
        current = self.root / "preflight.json"
        report = current_preflight()
        report["installed"] = False
        current.write_text(json.dumps(report))
        with self.assertRaisesRegex(ValueError, "explicitly confirm the package is installed"):
            self.run_preflight(current_preflight=current)

    def test_rejects_stale_review_even_after_sidecar_rehash(self):
        self.write_source()
        _, review = self.write_candidate()
        summary = json.loads(review.read_text())
        summary["package_sha256"] = "f" * 64
        review.write_text(json.dumps(summary))
        self.write_candidate_sums()
        with self.assertRaisesRegex(ValueError, "review|Review|digest|SHA-256|package_sha256"):
            self.run_preflight()


if __name__ == "__main__":
    unittest.main()
