"""Bounded local ingestion; no macro execution, network or archive extraction."""
import csv
import io
import json
import re
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from defusedxml import ElementTree as XML
from .model import Document, digest

MAX_FILE = 20 * 1024 * 1024
MAX_EXPANDED = 80 * 1024 * 1024
FORMATS = {".txt", ".md", ".csv", ".json", ".html", ".htm", ".docx", ".xlsx", ".pptx", ".pdf"}


class TextHTML(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[tuple[int, str]] = []
        self.hidden = 0

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in {"script", "style"}:
            self.hidden += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data: str) -> None:
        if not self.hidden and data.strip():
            self.parts.append((self.getpos()[0], data))


def checked_zip(data: bytes) -> zipfile.ZipFile:
    archive = zipfile.ZipFile(io.BytesIO(data))
    infos = archive.infolist()
    try:
        if len(infos) > 5000 or sum(x.file_size for x in infos) > MAX_EXPANDED:
            raise ValueError("Office archive exceeds expansion limit")
        names = [x.filename for x in infos]
        if len(names) != len(set(names)):
            raise ValueError("Duplicate archive entries")
        for x in infos:
            if x.flag_bits & 1 or x.file_size > MAX_FILE or (x.file_size > 1_000_000 and x.file_size > 200 * max(1, x.compress_size)):
                raise ValueError("Encrypted or suspicious archive entry")
            if x.filename.startswith(("/", "\\")) or ".." in x.filename.replace("\\", "/").split("/"):
                raise ValueError("Unsafe archive member path")
        return archive
    except Exception:
        archive.close()
        raise


def local_tag(element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def office(doc: Document, data: bytes) -> None:
    with checked_zip(data) as z:
        names = z.namelist()
        if "[Content_Types].xml" not in names:
            raise ValueError("Not an Office Open XML package")
        if any("/media/" in n or "/embeddings/" in n or "vbaProject" in n for n in names):
            doc.partial("Images, embedded objects and macros not inspected; never executed")
        if doc.format == ".docx":
            if "word/document.xml" not in names:
                raise ValueError("Missing Word body")
            parts = ["word/document.xml"] + sorted(n for n in names if re.fullmatch(r"word/(header|footer)\d+\.xml", n))
            for part in parts:
                root = XML.fromstring(z.read(part))
                for i, p in enumerate((e for e in root.iter() if local_tag(e) == "p"), 1):
                    doc.add(f"{part}:paragraph:{i}", "".join(t.text or "" for t in p.iter() if local_tag(t) == "t"))
            doc.partial("DOCX layout, page mapping, tables as grids, comments and revisions not fully inspected")
        elif doc.format == ".pptx":
            parts = sorted((n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)), key=lambda n: int(re.search(r"(\d+)\.xml", n)[1]))
            if not parts:
                raise ValueError("Missing slides")
            for part in parts:
                root = XML.fromstring(z.read(part))
                for i, p in enumerate((e for e in root.iter() if local_tag(e) == "p"), 1):
                    doc.add(f"{part}:paragraph:{i}", "".join(t.text or "" for t in p.iter() if local_tag(t) == "t"))
            doc.partial("Slide notes, rendering and non-text objects not inspected")
        else:
            parts = sorted(n for n in names if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n))
            if not parts:
                raise ValueError("Missing worksheets")
            strings = []
            if "xl/sharedStrings.xml" in names:
                strings = ["".join(t.text or "" for t in si.iter() if local_tag(t) == "t") for si in XML.fromstring(z.read("xl/sharedStrings.xml"))]
            for part in parts:
                for c in XML.fromstring(z.read(part)).iter():
                    if local_tag(c) != "c":
                        continue
                    children = {local_tag(e): e for e in c}
                    value = children["v"].text or "" if "v" in children else ""
                    if c.get("t") == "s":
                        value = strings[int(value)]
                    elif c.get("t") == "inlineStr":
                        value = "".join(t.text or "" for t in c.iter() if local_tag(t) == "t")
                    loc = f"{part}:cell:{c.get('r', '?')}"
                    doc.add(loc, value, "cell")
                    if "f" in children:
                        doc.add(loc + ":formula", children["f"].text or "", "formula")
            doc.partial("Sheet names, number formats, formula recalculation, objects and layout not fully inspected")


def ingest(path: str | Path, *, name: str | None = None) -> Document:
    p = Path(path)
    doc = Document(name or p.name, format=p.suffix.lower())
    try:
        if p.is_symlink() or not p.is_file():
            raise ValueError("Expected a regular non-symlink file")
        with p.open("rb") as stream:
            data = stream.read(MAX_FILE + 1)
        if len(data) > MAX_FILE:
            raise ValueError("File exceeds size limit")
        doc.sha256 = digest(data)
        if doc.format not in FORMATS:
            raise ValueError("Unsupported format or OCR not available")
        if doc.format in {".docx", ".xlsx", ".pptx"}:
            office(doc, data)
        elif doc.format == ".pdf":
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(data), strict=True)
            if reader.is_encrypted or len(reader.pages) > 1000:
                raise ValueError("Encrypted PDF or page limit exceeded")
            for i, page in enumerate(reader.pages, 1):
                extracted = page.extract_text() or ""
                if not extracted.strip():
                    doc.partial(f"Page {i}: no extractable text (OCR unavailable)")
                for j, line in enumerate(extracted.splitlines(), 1):
                    doc.add(f"page:{i}:line:{j}", line)
            doc.partial("PDF visual layout, images, attachments and OCR not inspected")
        else:
            body = data.decode("utf-8-sig", errors="strict")
            if doc.format == ".csv":
                for i, row in enumerate(csv.reader(io.StringIO(body), strict=True), 1):
                    for j, value in enumerate(row, 1):
                        doc.add(f"row:{i}:column:{j}", value, "cell")
            elif doc.format == ".json":
                def walk(obj, loc: str, depth: int = 0) -> None:
                    if depth > 100:
                        raise ValueError("JSON depth limit")
                    if isinstance(obj, dict):
                        for k, v in obj.items():
                            walk(v, loc + "/" + k.replace("~", "~0").replace("/", "~1"), depth + 1)
                    elif isinstance(obj, list):
                        for i, v in enumerate(obj):
                            walk(v, loc + f"/{i}", depth + 1)
                    else:
                        doc.add(loc or "/", f"{loc or '/'}: {obj}", "json")
                def unique_pairs(pairs):
                    result = {}
                    for key, value in pairs:
                        if key in result:
                            raise ValueError("Duplicate JSON object key")
                        result[key] = value
                    return result
                walk(json.loads(body, object_pairs_hook=unique_pairs), "")
            elif doc.format in {".html", ".htm"}:
                parser = TextHTML()
                parser.feed(body)
                for i, (line, value) in enumerate(parser.parts, 1):
                    doc.add(f"line:{line}:node:{i}", value)
                doc.partial("Scripts, styling, dynamic and remote content not inspected")
            else:
                for i, line in enumerate(body.splitlines(), 1):
                    doc.add(f"line:{i}", line)
        if not doc.evidence:
            doc.partial("No non-empty evidence extracted")
    except Exception as exc:
        doc.status = "error"
        doc.limitations.append(f"{type(exc).__name__}: {exc}")
        doc.evidence.clear()
    return doc
