"""Internal CLI worker. The parent terminates it after the configured deadline."""
import json
import sys
from .engine import audit, load_rules
from .ingestion import ingest
from .reporting import redact_evidence, render


def main() -> int:
    # This protocol is internal, never a document command channel.
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    try:
        request = json.load(sys.stdin)
        rules = load_rules(request["rules"])
        report = audit([ingest(p) for p in request["documents"]], rules)
        if request.get("redact_evidence"):
            report = redact_evidence(report)
        result = render(report, request["format"])
        sys.stdout.buffer.write(result.encode("utf-8"))
        counts = report["coverage"]["counts"]
        if not report["coverage"]["complete"] or counts["inconclusive"]:
            return 2
        return 1 if counts["fail"] else 0
    except (OSError, ValueError, ImportError, KeyError, TypeError) as exc:
        print(f"Audit worker: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
