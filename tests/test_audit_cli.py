"""pipeline/audit.py command line: the report path is optional and a missing input gives a usage line.
Run: python3 tests/test_audit_cli.py   (needs the chess package from requirements.txt)"""
import json, pathlib, subprocess, sys, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
PUZZLES = str(ROOT / 'app' / 'puzzles.json')

def run(*args):
    return subprocess.run([sys.executable, 'audit.py', *args], cwd=ROOT / 'pipeline', capture_output=True, text=True, timeout=600)

class AuditCli(unittest.TestCase):
    def test_no_arguments_prints_usage(self):
        r = run()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('Usage: python3 audit.py', r.stderr)
        self.assertNotIn('Traceback', r.stderr)

    def test_report_path_is_optional(self):  # crashed with IndexError before
        r = run(PUZZLES)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn('Traceback', r.stderr)
        self.assertIn('problems: none', r.stdout)
        self.assertIn('with issues: 0', r.stdout)
        self.assertIn('report not saved', r.stdout)

    def test_report_is_written_when_a_path_is_given(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d) / 'audit.json'
            r = run(PUZZLES, str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            rows = json.loads(out.read_text())
            self.assertEqual(len(rows), len(json.load(open(PUZZLES))['cats']))
            self.assertTrue(all(row['issues'] == [] for row in rows))

if __name__ == '__main__':
    unittest.main()
