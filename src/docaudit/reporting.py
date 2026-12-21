import csv
import html
import io
import json


def redact_evidence(report: dict) -> dict:
    """Remove extracted text and captures, not metadata or operator guidance."""
    return {**report, "evidence_text_redacted": True,
            "documents": [{**d, "evidence": [{**e, "text": "[redacted]"} for e in d["evidence"]]} for d in report["documents"]],
            "checks": [{**c, "evidence": [{**e, "text": "[redacted]", "value": "[redacted]"} for e in c["evidence"]]} for c in report["checks"]]}


def render(report: dict, format: str = "json") -> str:
    if format == "json":
        return json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    checks = report["checks"]
    if format == "csv":
        out = io.StringIO(newline="")
        writer = csv.writer(out)
        writer.writerow(["rule", "status", "severity", "description", "evidence", "suggestion", "coverage_complete", "document_limitations", "evidence_text_redacted"])
        for c in checks:
            row = [c["rule_id"], c["status"], c["severity"], c["description"], json.dumps(c["evidence"], ensure_ascii=False), str(c["suggestion"]), str(report["coverage"]["complete"]), json.dumps({d["name"]: d["limitations"] for d in report["documents"]}, ensure_ascii=False)]
            row.append(str(report.get("evidence_text_redacted", False)))
            writer.writerow(["'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v for v in row])
        return out.getvalue()
    text = "# DocAudit report\n\n" + f"Coverage complete: {report['coverage']['complete']}\n\n" + json.dumps(report["coverage"]["counts"]) + "\n\n"
    if report.get("evidence_text_redacted"):
        text += "Extracted evidence text and captures redacted; metadata retained.\n\n"
    for d in report["documents"]:
        text += f"Document {d['name']}: {d['status']}; " + "; ".join(d["limitations"]) + "\n"
    for c in checks:
        text += f"\n## {c['rule_id']} — {c['status']} ({c['severity']})\n\n{c['description']}\n\n{c['suggestion']}\n"
        for e in c["evidence"]:
            text += f"\n{e['document']} / {e['location']} / {e['evidence_id']}: {e['text']}\n"
    if format == "html":
        return '<!doctype html><html lang="en"><meta charset="utf-8"><title>DocAudit report</title><body><pre style="white-space:pre-wrap">' + html.escape(text) + "</pre></body></html>"
    if format == "md":
        # Neutralize raw HTML in untrusted source text.
        # Indented code avoids Markdown links, remote images and raw HTML.
        return "# DocAudit report\n\n" + "\n".join("    " + line for line in text.splitlines()) + "\n"
    raise ValueError("Unsupported report format")
