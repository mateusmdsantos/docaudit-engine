import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from docaudit.cli import main, worker_request
from docaudit.engine import load_rules, validate

ROOT = Path(__file__).resolve().parents[1]


class CLIIsolationTests(unittest.TestCase):
    def args(self, out):
        return [str(ROOT / "sample_documents/proposal.txt"), str(ROOT / "sample_documents/contract.txt"), "--rules", str(ROOT / "rulepacks/demo.json"), "--out", str(out)]

    def test_worker_real_report(self):
        result = worker_request({"documents": [str(ROOT / "sample_documents/proposal.txt"), str(ROOT / "sample_documents/contract.txt")], "rules": str(ROOT / "rulepacks/demo.json"), "format": "json"}, 30)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["coverage"]["counts"]["fail"], 3)

    def test_timeout_no_output(self):
        with tempfile.TemporaryDirectory() as t:
            target = Path(t) / "report.json"
            with patch("docaudit.cli.worker_request", side_effect=subprocess.TimeoutExpired("worker", 0.01)), contextlib.redirect_stderr(io.StringIO()) as stderr:
                self.assertEqual(main(self.args(target)), 2)
                self.assertIn("timed out", stderr.getvalue())
            self.assertFalse(target.exists())

    def test_real_subprocess_deadline(self):
        with patch("docaudit.cli.sys.executable", sys.executable), patch("docaudit.cli.subprocess.run", wraps=subprocess.run) as execute:
            with self.assertRaises(subprocess.TimeoutExpired):
                worker_request({"documents": [], "rules": "missing", "format": "json"}, 0.000001)
            self.assertEqual(execute.call_count, 1)

    def test_bad_timeout_and_worker_failure(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "report.json"
            for value in ("nan", "inf", "0", "601"):
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(main(self.args(p) + ["--timeout", value]), 2)
                self.assertFalse(p.exists())
            with patch("docaudit.cli.worker_request", return_value=subprocess.CompletedProcess([], 3, "", "worker failure")), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(self.args(p)), 2)
            self.assertFalse(p.exists())

    def test_malformed_rules(self):
        base = {"id": "r", "type": "required", "left": {"document": "a.txt", "pattern": "x"}}
        for field, value in [("type", []), ("severity", {}), ("value_type", []), ("suggestion", 123)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate([{**base, field: value}])
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "rules.json"
            p.write_text('{"version":1,"version":1,"rules":[]}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_rules(p)
            p.write_text(json.dumps({"version": True, "rules": [base]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_rules(p)


if __name__ == "__main__":
    unittest.main()
