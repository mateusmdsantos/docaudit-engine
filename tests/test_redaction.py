import json
import tempfile
import unittest
from pathlib import Path

from docaudit import audit, ingest
from docaudit.cli import main
from docaudit.engine import load_rules
from docaudit.reporting import redact_evidence, render


class RedactionTests(unittest.TestCase):
    def test_text_removed_without_changing_outcome(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            doc = root / 'a.txt'
            doc.write_text('FIELD: SYNTHETIC_SECRET_42', encoding='utf-8')
            rule = {'id': 'required', 'type': 'required', 'left': {'document': 'a.txt', 'pattern': 'FIELD: (?P<value>.+)'}}
            rules = root / 'rules.json'
            rules.write_text(json.dumps({'version': 1, 'rules': [rule]}), encoding='utf-8')
            report = audit([ingest(doc)], [rule])
            redacted = redact_evidence(report)
            self.assertEqual(report['coverage'], redacted['coverage'])
            self.assertEqual(report['checks'][0]['id'], redacted['checks'][0]['id'])
            self.assertIn('SYNTHETIC_SECRET_42', render(report))
            for fmt in ('json', 'html', 'md', 'csv'):
                with self.subTest(format=fmt):
                    self.assertNotIn('SYNTHETIC_SECRET_42', render(redacted, fmt))
                    self.assertIn('redacted', render(redacted, fmt))
            out = root / 'out.json'
            self.assertEqual(main([str(doc), '--rules', str(rules), '--out', str(out), '--redact-evidence']), 0)
            self.assertEqual(json.loads(out.read_text(encoding='utf-8')), redacted)

    def test_strict_yaml(self):
        try:
            import yaml
        except ImportError:
            self.skipTest('Optional YAML dependency missing')
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'rules.yaml'
            good = 'version: 1\nrules:\n- id: r\n  type: required\n  left: {document: a.txt, pattern: x}\n'
            path.write_text(good, encoding='utf-8')
            self.assertEqual(load_rules(path)[0]['id'], 'r')
            for bad in (good.replace('id: r', 'id: r\n  id: s'), good.replace('left: {', 'left: &x {') + 'alias: *x\n', good.replace('version: 1', 'version: 1\nversion: 1'), good.replace('version: 1', 'version: 1\n2: value')):
                path.write_text(bad, encoding='utf-8')
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    load_rules(path)
