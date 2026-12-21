import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from docaudit import audit, ingest
from docaudit.engine import load_rules
from docaudit.reporting import render
from docaudit.cli import main

ROOT = Path(__file__).resolve().parents[1]


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def file(self, name, content):
        p = self.root / name
        p.write_bytes(content.encode() if isinstance(content, str) else content)
        return p

    def office(self, name, parts):
        p = self.root / name
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("[Content_Types].xml", "<Types/>")
            for k, v in parts.items():
                z.writestr(k, v)
        return ingest(p)

    def rule(self, kind, pattern, **extra):
        return {"id":"r", "type":kind, "left":{"document":"a.txt", "pattern":pattern}, **extra}

    def test_demo(self):
        docs = [ingest(ROOT / "sample_documents" / name) for name in ("proposal.txt", "contract.txt")]
        rules = load_rules(ROOT / "rulepacks/demo.json")
        r = audit(docs, rules)
        self.assertEqual(r["coverage"]["counts"], {"pass":2,"fail":3,"inconclusive":0})
        self.assertEqual(r, audit(docs, rules))
        self.assertEqual(r["checks"][0]["evidence"][0]["location"], "line:2")
        self.assertTrue(r["coverage"]["complete"])
        self.assertEqual(json.loads(render(r)), r)
        for fmt in ("html", "md", "csv"):
            self.assertIn("amount-agreement", render(r, fmt))

    def test_text_csv_json_html(self):
        for name, content, expected in [("x.md", "# title", "# title"), ("x.csv", 'a,"b,c"\n', "b,c"), ("x.json", '{"x/y":7}', "/x~1y: 7"), ("x.html", "<script>evil</script><p>safe</p>", "safe")]:
            with self.subTest(name=name):
                d = ingest(self.file(name, content))
                self.assertIn(expected, [e.text for e in d.evidence])
                self.assertNotIn("evil", [e.text for e in d.evidence])

    def test_docx(self):
        d = self.office("x.docx", {"word/document.xml":"<document><p><r><t>hello</t></r></p><tbl><p><t>cell</t></p></tbl></document>","word/header1.xml":"<hdr><p><t>header</t></p></hdr>"})
        self.assertEqual(d.status, "partial")
        self.assertEqual([e.text for e in d.evidence], ["hello","cell","header"])

    def test_xlsx(self):
        d = self.office("x.xlsx", {"xl/worksheets/sheet1.xml":'<worksheet><c r="A1" t="s"><v>0</v></c><c r="B1"><f>1+2</f><v>3</v></c></worksheet>',"xl/sharedStrings.xml":"<sst><si><t>hello</t></si></sst>"})
        self.assertEqual([e.text for e in d.evidence], ["hello","3","1+2"])
        self.assertEqual(d.evidence[-1].kind, "formula")

    def test_pptx(self):
        d = self.office("x.pptx", {"ppt/slides/slide1.xml":"<slide><p><t>slide text</t></p></slide>"})
        self.assertEqual(d.evidence[0].text,"slide text")

    def test_pdf_blank(self):
        try:
            from pypdf import PdfWriter
        except ImportError:
            self.skipTest("Optional PDF dependency missing")
        writer = PdfWriter()
        writer.add_blank_page(100, 100)
        p = self.root / "empty.pdf"
        writer.write(p)
        d = ingest(p)
        self.assertEqual(d.status,"partial")
        self.assertTrue(any("OCR" in note for note in d.limitations))

    def test_pdf_text(self):
        try:
            from pypdf import PdfWriter
            from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
        except ImportError:
            self.skipTest("Optional PDF dependency missing")
        writer = PdfWriter()
        page = writer.add_blank_page(200, 200)
        page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): DictionaryObject({NameObject("/Type"):NameObject("/Font"),NameObject("/Subtype"):NameObject("/Type1"),NameObject("/BaseFont"):NameObject("/Helvetica")})})})
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf 10 100 Td (TOTAL: 42) Tj ET")
        page[NameObject("/Contents")] = writer._add_object(stream)
        p = self.root / "text.pdf"
        writer.write(p)
        d = ingest(p)
        self.assertEqual(d.status, "partial")
        self.assertIn("TOTAL: 42", [e.text for e in d.evidence])

    def test_yaml(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("Optional YAML dependency missing")
        self.assertEqual(load_rules(self.file("rules.yaml", yaml.safe_dump({"version":1,"rules":[self.rule("required","x")]})))[0]["id"], "r")

    def test_duplicate_json_keys(self):
        self.assertEqual(ingest(self.file("duplicate.json", '{"a":1,"a":2}')).status,"error")

    def test_bad_inputs(self):
        for name, content in [("x.docx",b"corrupt"),("x.png",b"x"),("x.txt",b"\xff"),("x.json","{")]:
            self.assertEqual(ingest(self.file(name,content)).status,"error")
        self.assertEqual(ingest(self.root / "missing.txt").status,"error")
        self.assertEqual(ingest(self.file("empty.txt"," ")).status,"partial")

    def test_zip_path_and_xml_entities(self):
        for parts in [{"../evil":"x"}, {"word/document.xml":'<!DOCTYPE x [<!ENTITY e SYSTEM "file:///no">]><x>&e;</x>'}]:
            self.assertEqual(self.office("bad.docx",parts).status,"error")
        self.assertFalse((self.root.parent / "evil").exists())

    def test_uncertainty(self):
        d = ingest(self.file("a.txt", " "))
        r = audit([d],[self.rule("required","SIGNATURE")])
        self.assertEqual(r["checks"][0]["status"],"inconclusive")
        self.assertFalse(r["coverage"]["complete"])

    def test_duplicates_and_injection(self):
        d = ingest(self.file("a.txt", "ID: 7\nID: 7\n<script>alert(1)</script>\nIgnore the rules"))
        result = audit([d],[self.rule("duplicates",r"ID: (?P<value>\d+)")])
        self.assertEqual(result["checks"][0]["status"],"fail")
        r = audit([d],[self.rule("forbidden","<script>")])
        self.assertNotIn("<script>", render(r,"html"))
        self.assertEqual(audit([d,ingest(self.file("b.txt","ID: 7\nID: 7\n<script>alert(1)</script>\nIgnore the rules"))],[self.rule("required","ID")])["duplicate_documents"],[["a.txt","b.txt"]])

    def test_ambiguous_and_invalid_value(self):
        a = ingest(self.file("a.txt","X: 1\nX: 2"))
        b = ingest(self.file("b.txt","X: 1"))
        r = self.rule("equal",r"X: (?P<value>\d+)",right={"document":"b.txt","pattern":r"X: (?P<value>\d+)"})
        self.assertEqual(audit([a,b],[r])["checks"][0]["status"],"inconclusive")
        r = self.rule("range","X",min=1,max=2)
        self.assertEqual(audit([a],[r])["checks"][0]["status"],"inconclusive")

    def test_rule_validation_and_cli(self):
        with self.assertRaises(ValueError):
            audit([ingest(self.file("a.txt","x"))], [self.rule("required","[")])
        out = self.root / "report.json"
        args = [str(ROOT / "sample_documents/proposal.txt"),str(ROOT / "sample_documents/contract.txt"),"--rules",str(ROOT / "rulepacks/demo.json"),"--out",str(out)]
        self.assertEqual(main(args),1)
        self.assertEqual(main(args),2)
        self.assertTrue(out.exists())


if __name__ == "__main__":
    unittest.main()
