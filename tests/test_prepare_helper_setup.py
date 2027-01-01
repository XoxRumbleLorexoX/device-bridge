"""Host-only regression tests for fresh, hash-bound helper setup handoffs."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/prepare_helper_setup.py'
spec = importlib.util.spec_from_file_location('prepare_helper_setup', SCRIPT)
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


class PrepareHelperSetupTests(unittest.TestCase):
    def test_fresh_generated_candidate_matches_all_current_inputs(self):
        with tempfile.TemporaryDirectory() as temporary:
            candidate = Path(temporary) / 'owner-helper-setup-v3.py'
            p.prepare(candidate)
            report = p.review(candidate)
            self.assertEqual(report['state'], 'verified_against_current_host_source_not_installed')
            self.assertFalse(report['device_installed'])
            self.assertFalse(report['device_tested'])
            self.assertEqual(report['candidate_sha256'], hashlib.sha256(candidate.read_bytes()).hexdigest())
            for name, relative in p.FILES.items():
                self.assertEqual(report['embedded_source_sha256'][name], hashlib.sha256((p.ROOT / relative).read_bytes()).hexdigest())
            self.assertIn(b'PAYLOAD = {', candidate.read_bytes())

    def test_source_edit_invalidates_prepared_candidate(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for relative in (*p.FILES.values(), 'scripts/owner_helper_setup.py'):
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p.ROOT / relative, target)
            candidate = root / 'stale.py'
            with patch.object(p, 'ROOT', root):
                p.prepare(candidate)
                self.assertIsInstance(p.review(candidate), dict)
                helper = root / 'device/helper.py'
                helper.write_bytes(helper.read_bytes() + b'\n# future patch\n')
                with self.assertRaisesRegex(ValueError, 'does not match current'):
                    p.review(candidate)

    def test_modified_candidate_rejected_even_if_still_valid_python(self):
        with tempfile.TemporaryDirectory() as temporary:
            candidate = Path(temporary) / 'changed.py'
            p.prepare(candidate)
            candidate.write_bytes(candidate.read_bytes() + b'\n# tampered\n')
            with self.assertRaisesRegex(ValueError, 'does not match current'):
                p.review(candidate)

    def test_candidate_symlink_nonregular_and_oversized_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            candidate = root / 'fresh.py'
            p.prepare(candidate)
            alias = root / 'alias.py'
            alias.symlink_to(candidate)
            with self.assertRaises(OSError):
                p.review(alias)
            with self.assertRaises(ValueError):
                p.review(root)
            oversized = root / 'oversized.py'
            with oversized.open('wb') as stream:
                stream.truncate(p.MAX_CANDIDATE_BYTES + 1)
            with self.assertRaisesRegex(ValueError, 'size limit'):
                p.review(oversized)

    def test_output_and_report_never_overwrite_existing_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            candidate = Path(temporary) / 'candidate.py'
            p.prepare(candidate)
            with self.assertRaises(FileExistsError):
                p.prepare(candidate)
            report = Path(temporary) / 'review.json'
            command = [sys.executable, str(SCRIPT), '--review', str(candidate), '--report', str(report)]
            first = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(json.loads(report.read_text())['candidate_sha256'], p.sha256(candidate.read_bytes()))
            second = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertNotEqual(second.returncode, 0)
            self.assertIn('File exists', second.stderr)

    def test_bad_template_marker_rejected_explicitly(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for relative in (*p.FILES.values(), 'scripts/owner_helper_setup.py'):
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p.ROOT / relative, target)
            template = root / 'scripts/owner_helper_setup.py'
            template.write_text(template.read_text().replace('PAYLOAD = {}', 'PAYLOAD = {"unexpected": 1}'))
            with patch.object(p, 'ROOT', root):
                with self.assertRaisesRegex(ValueError, 'exactly once'):
                    p.render()


if __name__ == '__main__':
    unittest.main()
