"""Synthetic checks for propagation of the iteration runner's acceptance gate."""
import hashlib
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/marketplace-cover-qa/run_batch.py'
spec = importlib.util.spec_from_file_location('batch_acceptance', SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class BatchAcceptance(unittest.TestCase):
    def run_case(self, *, returncode=0, state='PASS_AUTOMATED', mismatch=False, stale=False, manual=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog = {'target': 1, 'products': [{'id': 'item', 'category': 'sample', 'art': 'sample'}]}
            config = {'generator_cmd': ['stub'], 'checker_cmd': ['stub'], 'file_extension': '.txt',
                      'requires_human_review': manual, 'max_attempts_per_product': 1}
            stale_dir = root / 'attempts/item/run_001'
            if stale:
                stale_dir.mkdir(parents=True)
                (stale_dir / 'summary.json').write_text('{"state":"PASS_AUTOMATED"}')

            def simulate(args, **kwargs):
                slot = Path(json.loads(Path(args[-1]).read_text())['work_dir'])
                self.assertFalse(any(slot.iterdir()))
                artifact = slot / 'candidate_v01.txt'
                artifact.write_bytes(b'synthetic candidate')
                qa = {key: True for key in mod.GATES}
                qa.update({'failures': [], 'manual_review_required': False,
                           'artifact_sha256': 'stale' if mismatch else hashlib.sha256(artifact.read_bytes()).hexdigest(),
                           'visual_evidence': ['synthetic evidence one', 'synthetic evidence two', 'synthetic evidence three']})
                (slot / 'qa_v01.json').write_text(json.dumps(qa))
                (slot / 'summary.json').write_text(json.dumps({'state': state, 'artifact': str(artifact), 'attempts': 1}))
                return subprocess.CompletedProcess(args, returncode, '', '')

            with patch.object(mod, 'Image', None), patch.object(mod.subprocess, 'run', side_effect=simulate):
                result = mod.run(catalog, config, root)
            if stale:
                self.assertEqual((stale_dir / 'summary.json').read_text(), '{"state":"PASS_AUTOMATED"}')
            return result['accepted'], result['records']['item']['status']

    def test_fresh_valid_pass(self):
        self.assertEqual(self.run_case(), (1, 'ACCEPTED'))

    def test_failed_process_cannot_publish_even_with_pass_summary(self):
        self.assertEqual(self.run_case(returncode=2), (0, 'NEEDS_REVIEW'))

    def test_manual_review_blocks(self):
        self.assertEqual(self.run_case(returncode=2, state='NEEDS_REVIEW', manual=True), (0, 'NEEDS_REVIEW'))

    def test_qa_hash_mismatch_rejected(self):
        self.assertEqual(self.run_case(mismatch=True), (0, 'REJECTED'))

    def test_crash_directory_not_reused(self):
        self.assertEqual(self.run_case(stale=True), (1, 'ACCEPTED'))

    def test_missing_explicit_manual_flag_blocks(self):
        qa = {key: True for key in mod.GATES}
        qa.update({'failures': [], 'visual_evidence': ['synthetic evidence one'] * 3})
        self.assertFalse(mod.independent_pass(qa))


if __name__ == '__main__':
    unittest.main()
