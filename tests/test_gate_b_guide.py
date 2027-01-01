import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from gate_b_guide import inspect_pack, GUIDANCE
from physical_test_evidence import new_record, REQUIRED_STEPS


class GuideTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.record = new_record()
        digest = hashlib.sha256(b"fixture").hexdigest()
        (self.root / "owner-ui-upgrade.py").write_bytes(b"fixture")
        manifest = dict(state="physical_test_prepared_not_deployed", repository_commit="a"*40,
                        source_bundle=dict(sha256="b"*64), candidate=dict(sha256="c"*64),
                        upgrade=dict(installer_sha256=digest))
        (self.root / "physical-test-manifest.json").write_text(json.dumps(manifest))
        self.record["source"].update(repository_commit="a"*40, source_bundle_sha256="b"*64,
                                     candidate_deb_sha256="c"*64, upgrade_installer_sha256=digest)

    def check(self):
        path = self.root / "gate-b-evidence.json"
        data = json.dumps(self.record)
        path.write_text(data)
        result = inspect_pack(self.root)
        self.assertEqual(path.read_text(), data)
        return result

    def test_progress(self):
        self.assertEqual(set(GUIDANCE), set(REQUIRED_STEPS))
        self.assertEqual(self.check()[0], 2)
        self.record["device"] = dict.fromkeys(self.record["device"], "synthetic")
        self.record["safety"]["owner_present"] = True
        for name in REQUIRED_STEPS:
            self.assertTrue(self.check()[1].startswith(name))
            self.record["steps"][name].update(outcome="pass", evidence=["synthetic"])
        self.assertEqual(self.check()[0], 0)

    def test_tamper(self):
        (self.root / "owner-ui-upgrade.py").write_bytes(b"changed")
        self.assertRaises(ValueError, self.check)

    def test_source(self):
        self.record["source"]["repository_commit"] = "f"*40
        self.assertRaises(ValueError, self.check)

    def test_stop(self):
        for state in ("fail", "blocked"):
            self.record["steps"]["target_tap"]["outcome"] = state
            self.assertIn("Hold at target_tap", self.check()[1])

    def test_unsafe(self):
        self.record["safety"]["uncertain_mutation_replayed"] = True
        self.assertRaises(ValueError, self.check)

    def test_empty_proof(self):
        self.record["steps"]["target_tap"]["outcome"] = "pass"
        self.assertRaises(ValueError, self.check)
