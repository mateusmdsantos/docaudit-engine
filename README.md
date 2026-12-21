# DocAudit Engine (working name)

**Development preview - 0.1.0a4.** Local, evidence-first document validation across heterogeneous files. It runs without an LLM, API key, telemetry or network access. It is not an assurance opinion, legal compliance certification, or full visual document review.

[CI results](https://github.com/mateusmdsantos/docaudit-engine/actions) · [Documentation](docs/index.md) · [Changelog](CHANGELOG.md) · [Português](README.pt-BR.md)

## Quick start

Python 3.11+; Windows and Linux targeted. Install the [published alpha from PyPI](https://pypi.org/project/docaudit-engine/0.1.0a4/) in a virtual environment:

```sh
pip install docaudit-engine==0.1.0a4
```

**Try the [synthetic occupational-document demo](https://github.com/mateusmdsantos/docaudit-engine/blob/v0.1.0a4/docs/occupational-example.md).** Download or clone the [v0.1.0a4 source](https://github.com/mateusmdsantos/docaudit-engine/tree/v0.1.0a4) for the sample files and run the demo command from that directory. Expected: exit code `1`, two failed checks and one pass, with complete extraction limited to the two synthetic TXT files. No real worker or client data is used.

### Development from source

To run the separate proposal/contract example from a source checkout, install the project in editable mode:

```sh
python -m pip install -e '.[pdf,yaml]'
docaudit sample_documents/proposal.txt sample_documents/contract.txt --rules rulepacks/demo.json --out report.json
```

The synthetic demonstration intentionally returns exit code 1 with three findings and two passes. Exit code 0 means all configured checks passed with complete extraction scope; 1 means violations with complete scope; 2 means incomplete/ambiguous coverage or execution error. The CLI runs the audit in a subprocess with a configurable deadline (`--timeout 60`, from 0.01 to 600 seconds); no report is written on timeout. This is not a memory or security sandbox. Existing output files are never overwritten. Reports may include sensitive source text; store them privately.

```python
from docaudit import audit, ingest
from docaudit.engine import load_rules
report = audit([ingest('sample_documents/proposal.txt'),
                ingest('sample_documents/contract.txt')],
               load_rules('rulepacks/demo.json'))
```

## What is implemented

| Format | Extraction | Limitations |
|---|---|---|
| TXT / Markdown | UTF-8 line evidence | No semantic interpretation |
| CSV | Row/column values | UTF-8, comma delimiter |
| JSON | Leaf values, JSON pointer | Duplicate keys rejected |
| HTML | Visible textual nodes | Partial; no JavaScript, layout or remote resources |
| DOCX | XML paragraphs and header/footer text | Partial; not rendered, table grid and revisions not fully inspected |
| XLSX | Worksheet XML/cells, cached values, formula text | Partial; no formula evaluation, formats or objects |
| PPTX | Slide XML paragraph text | Partial; no notes or rendered slide inspection |
| PDF | Text per page and line using optional pypdf | Partial; no OCR, attachments or visual inspection |
| PNG/JPG, DOC/XLS | Explicit unsupported status | Planned |

Rules: required/forbidden patterns, duplicate captured values, numeric range, equal fields across documents, date ordering. JSON and optional YAML. JSON, HTML (escaped), Markdown and CSV reports. Stable SHA-256 identifiers bind evidence to original document bytes and location. Positive contradictions can be identified in partial documents; incomplete coverage is not represented as a clean audit. Missing or ambiguous evidence is inconclusive where scope is incomplete. Findings are pending human review.

## Architecture

```text
local file -> bounded ingestion + extraction -> Document / Evidence
trusted rulepack ---------------------------> rule engine
Document + Evidence ------------------------> rule engine
                                             -> report + coverage + exit code
```

The normalized evidence API and versioned rulepack schema are the primary extension seams. Semantic adapters, correction, persistent cache, plugin SDK, REST/MCP and UI are roadmap items, not implemented in this preview. See `docs/rules.md`, `SECURITY.md`, `ROADMAP.md`.

Use `--redact-evidence` to replace extracted text and matched values in all report formats; filenames, hashes, locations, rule IDs and operator guidance remain. Reports are not anonymous. See the [synthetic occupational-document example](docs/occupational-example.md).

## Tests and benchmark

```sh
python -m unittest discover -s tests -v
python benchmarks/run.py
```

See `docs/validation.md`. The benchmark measures controlled synthetic exact-field comparisons only; it cannot establish general document auditing accuracy. Contributions should include synthetic regression fixtures, tests and a description of extraction coverage.

## Independent testers welcome

See the [public pilot protocol](docs/pilot.md) and [open call for independent testing](https://github.com/mateusmdsantos/docaudit-engine/issues/1). Please report reproducible results, including failures, using synthetic data only.

## License and status

Licensed under [Apache-2.0](LICENSE). This is an experimental alpha distribution, not a production service. No real client files are included.
