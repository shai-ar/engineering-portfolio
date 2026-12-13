import unittest
from lab.load_harness import run

class LoadTests(unittest.TestCase):
    def test_concurrent(self):
        r = run(40, 4)
        self.assertEqual((r['accepted'], r['duplicates'], r['entries']), (40,40,80))
        self.assertEqual(r['balances'], [-40,40])
        self.assertLessEqual(r['p50_ms'], r['p95_ms'])
        self.assertLessEqual(r['p95_ms'], r['p99_ms'])
        self.assertGreater(r['operations_per_second'], 0)
    def test_bounds(self):
        for args in [(0,1),(10001,1),(1,17),(True,1)]:
            with self.assertRaises(ValueError):
                run(*args)

    def test_cli(self):
        import io
        import json
        from contextlib import redirect_stdout, redirect_stderr
        from lab.load_harness import main
        output = io.StringIO()
        with redirect_stdout(output):
            main(['--count', '12', '--workers', '2'])
        result = json.loads(output.getvalue())
        self.assertEqual((result['count'], result['workers'], result['accepted']), (12, 2, 12))
        for key in ('python', 'sqlite', 'platform'):
            self.assertTrue(result[key])
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
            main(['--workers', '17'])
        self.assertEqual(exc.exception.code, 2)
