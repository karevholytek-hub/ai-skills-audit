import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RUNNER = Path(__file__).resolve().parents[1] / 'skills/prompt-iteration-engine/run_loop.py'

class IterationTests(unittest.TestCase):
    def run_case(self, *, response=None, manual=False, stale=False, mutate=False, generate=True, overrides=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / 'work'
            if stale:
                work.mkdir()
                (work / 'candidate_v01.txt').write_text('old')
            generator = root / 'gen.py'
            generator.write_text('import sys\nfrom pathlib import Path\n' + ('Path(sys.argv[1]).write_text("new")\n' if generate else 'pass\n'))
            checker = root / 'check.py'
            data = {'hard_gates_passed': True, 'manual_review_required': False, 'score': 99, 'failures': []}
            if response is not None:
                data.update(response)
            checker.write_text('import sys\nfrom pathlib import Path\n' + ('Path(sys.argv[1]).write_text("modified")\n' if mutate else '') + 'print(' + repr(json.dumps(data)) + ')\n')
            config = {'initial_prompt':'synthetic', 'work_dir':str(work), 'file_extension':'.txt', 'max_attempts':1,
                      'requires_human_review':manual, 'generator_cmd':[sys.executable, str(generator), '{output}'],
                      'checker_cmd':[sys.executable, str(checker), '{output}']}
            config.update(overrides or {})
            cfg = root / 'config.json'; cfg.write_text(json.dumps(config))
            p = subprocess.run([sys.executable, str(RUNNER), '--config', str(cfg)], capture_output=True, text=True, timeout=15)
            self.assertTrue(p.stdout, p.stderr)
            return p.returncode, json.loads(p.stdout)['state']

    def test_valid(self): self.assertEqual(self.run_case(), (0, 'PASS_AUTOMATED'))
    def test_human_review_blocks(self): self.assertEqual(self.run_case(manual=True), (2, 'NEEDS_REVIEW'))
    def test_checker_review_blocks(self): self.assertEqual(self.run_case(response={'manual_review_required':True}), (2, 'NEEDS_REVIEW'))
    def test_uncertain_blocks(self): self.assertEqual(self.run_case(response={'qa_uncertain':True}), (2, 'NEEDS_REVIEW'))
    def test_stale_candidate(self): self.assertEqual(self.run_case(stale=True, generate=False), (2, 'CONFIG_ERROR'))
    def test_missing_output(self): self.assertEqual(self.run_case(generate=False), (2, 'TOOL_ERROR'))
    def test_bad_flag(self): self.assertEqual(self.run_case(response={'manual_review_required':0}), (2, 'QA_ERROR'))
    def test_bad_config_flag(self): self.assertEqual(self.run_case(overrides={'requires_human_review':'false'}), (2, 'CONFIG_ERROR'))
    def test_wrong_hash(self): self.assertEqual(self.run_case(response={'artifact_sha256':'wrong'}), (2, 'QA_ERROR'))
    def test_mutated_candidate(self): self.assertEqual(self.run_case(mutate=True), (2, 'QA_ERROR'))
    def test_nan(self): self.assertEqual(self.run_case(response={'score':float('nan')}), (2, 'QA_ERROR'))
    def test_bad_failures(self): self.assertEqual(self.run_case(response={'failures':{}}), (2, 'QA_ERROR'))
    def test_negative_gate(self): self.assertEqual(self.run_case(response={'hard_gates_passed':False}), (2, 'LIMIT_REACHED'))

if __name__ == '__main__': unittest.main()
