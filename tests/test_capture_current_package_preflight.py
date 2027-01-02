import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from scripts.capture_current_package_preflight import capture_preflight
from scripts.prepare_ui_upgrade import current_package_from_preflight
from scripts.review_ui_package import EXPECTED_PAYLOAD, review_package_bytes
from test_prepare_ui_upgrade import NEW_VERSION, candidate_package


PAYLOAD_BYTES = {
    "var/jb/Library/MobileSubstrate/DynamicLibraries/DeviceBridgeUI.dylib": b"new-dylib",
    "var/jb/Library/MobileSubstrate/DynamicLibraries/DeviceBridgeUI.plist": b"new-plist",
    "var/jb/usr/share/doc/device-bridge/DEVICE_BRIDGE_LICENSE": b"bridge-license",
    "var/jb/usr/share/doc/device-bridge/LICENSE": b"upstream-license",
    "var/jb/usr/share/doc/device-bridge/NOTICE": b"upstream-notice",
    "var/jb/usr/share/doc/device-bridge/THIRD_PARTY_NOTICES.md": b"third-party",
}


class CaptureCurrentPackagePreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.package = self.root / "current.deb"
        self.package.write_bytes(candidate_package())
        self.system_root = self.root / "system"
        self.system_root.mkdir()
        for relative, content in PAYLOAD_BYTES.items():
            path = self.system_root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            path.chmod(0o644)
        self.review = review_package_bytes(self.package.read_bytes(), expected_version=NEW_VERSION)

    def query_result(self, *, status="install ok installed", version=NEW_VERSION,
                     architecture="iphoneos-arm64", returncode=0):
        return subprocess.CompletedProcess(
            ["/fake/dpkg-query"], returncode,
            stdout=f"{status}\t{version}\t{architecture}", stderr="",
        )

    def fake_query(self, result):
        def run_process(args, **kwargs):
            self.assertEqual(args, ["/fake/dpkg-query", "-W",
                                    "-f=${Status}\\t${Version}\\t${Architecture}",
                                    "dev.devicebridge.ui"])
            self.assertEqual(kwargs["timeout"], 10)
            return result
        return run_process

    def capture(self, result=None):
        return capture_preflight(
            self.package,
            system_root=self.system_root,
            dpkg_query="/fake/dpkg-query",
            run_process=self.fake_query(result or self.query_result()),
            required_uid=os.getuid(),
        )

    def test_matches_live_package_manager_and_all_six_installed_files(self):
        report = self.capture()
        self.assertIs(report["installed"], True)
        self.assertEqual(report["observation"], "owner_local_read_only_package_and_file_check")
        self.assertEqual(len(report["packages"][0]["files"]), len(EXPECTED_PAYLOAD))
        self.assertEqual(report["packages"][0]["sha256"], self.review["package_sha256"])
        current = current_package_from_preflight(report, NEW_VERSION)
        self.assertEqual(current["version"], NEW_VERSION)
        self.assertEqual(set(current["payload"]), EXPECTED_PAYLOAD)

    def rootless(self):
        base = "private/preboot/" + "A" * 96 + "/dopamine-Ab12Cd/procursus"
        bootstrap = self.system_root / base
        bootstrap.parent.mkdir(parents=True)
        (self.system_root / "var/jb").rename(bootstrap)
        (self.system_root / "private/var").mkdir()
        (self.system_root / "var").rmdir()
        (self.system_root / "var").symlink_to("private/var")
        (self.system_root / "private/var/jb").symlink_to("/" + base + "/")
        alias = bootstrap / "Library/MobileSubstrate/DynamicLibraries"
        (bootstrap / "usr/lib").mkdir()
        alias.rename(bootstrap / "usr/lib/TweakInject")
        alias.symlink_to("/var/jb/usr/lib/TweakInject")
        return bootstrap

    def test_rootless_preserves_package_paths(self):
        self.rootless()
        self.test_matches_live_package_manager_and_all_six_installed_files()

    def test_refuses_redirected_injection_directory(self):
        alias = self.rootless() / "Library/MobileSubstrate/DynamicLibraries"
        alias.unlink()
        alias.symlink_to("/var/jb/usr/lib/Other")
        with self.assertRaisesRegex(ValueError, "DynamicLibraries"):
            self.capture()

    def test_refuses_redirected_bootstrap(self):
        self.rootless()
        alias = self.system_root / "private/var/jb"
        alias.unlink()
        alias.symlink_to("/private/preboot/../../tmp/procursus")
        with self.assertRaisesRegex(ValueError, "bootstrap"):
            self.capture()

    def test_refuses_nested_link_after_alias_mapping(self):
        folder = self.rootless() / "usr/lib/TweakInject"
        folder.rename(folder.with_name("other"))
        folder.symlink_to("other")
        with self.assertRaises(OSError):
            self.capture()

    def test_refuses_unexpected_var(self):
        self.rootless()
        alias = self.system_root / "var"
        alias.unlink()
        alias.symlink_to("private/var/../var")
        with self.assertRaisesRegex(ValueError, "var alias"):
            self.capture()

    def test_refuses_not_installed_package_manager_status(self):
        with self.assertRaisesRegex(ValueError, "does not report the UI package installed"):
            self.capture(self.query_result(status="deinstall ok config-files"))

    def test_refuses_package_query_failure(self):
        with self.assertRaisesRegex(ValueError, "not installed/queryable"):
            self.capture(self.query_result(returncode=1))

    def test_refuses_version_or_architecture_mismatch(self):
        with self.assertRaisesRegex(ValueError, "version"):
            self.capture(self.query_result(version="0.9.0"))
        with self.assertRaisesRegex(ValueError, "architecture is invalid"):
            self.capture(self.query_result(architecture="iphoneos-armv7"))

    def test_refuses_mismatched_or_missing_installed_file(self):
        installed = self.system_root / "var/jb/Library/MobileSubstrate/DynamicLibraries/DeviceBridgeUI.dylib"
        installed.write_bytes(b"different")
        with self.assertRaisesRegex(ValueError, "differs from the reviewed package"):
            self.capture()
        installed.unlink()
        with self.assertRaises(FileNotFoundError):
            self.capture()

    def test_refuses_symlinked_installed_file(self):
        installed = self.system_root / "var/jb/Library/MobileSubstrate/DynamicLibraries/DeviceBridgeUI.dylib"
        target = self.root / "outside.dylib"
        target.write_bytes(PAYLOAD_BYTES["var/jb/Library/MobileSubstrate/DynamicLibraries/DeviceBridgeUI.dylib"])
        installed.unlink()
        installed.symlink_to(target)
        with self.assertRaises(OSError):
            self.capture()

    def test_refuses_symlinked_parent_directory(self):
        library = self.system_root / "var/jb/Library"
        external_library = self.root / "external-Library"
        external_library.mkdir()
        expected = "var/jb/Library/MobileSubstrate/DynamicLibraries/DeviceBridgeUI.dylib"
        external_file = external_library / "MobileSubstrate/DynamicLibraries/DeviceBridgeUI.dylib"
        external_file.parent.mkdir(parents=True)
        external_file.write_bytes(PAYLOAD_BYTES[expected])
        library.rename(library.with_name("Library-original"))
        library.symlink_to(external_library, target_is_directory=True)
        with self.assertRaises(OSError):
            self.capture()


if __name__ == "__main__":
    unittest.main()
