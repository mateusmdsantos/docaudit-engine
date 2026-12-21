import argparse
import sys
from pathlib import Path
from .engine import audit, load_rules
from .ingestion import ingest
from .reporting import render


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local deterministic evidence-first document audit")
    parser.add_argument("documents", nargs="+", help="Local document paths (unique basenames)")
    parser.add_argument("--rules", required=True, help="Trusted JSON or YAML rulepack")
    parser.add_argument("--format", choices=["json", "html", "md", "csv"], default="json")
    parser.add_argument("--out", help="New output path; never overwrites existing files")
    args = parser.parse_args(argv)
    try:
        rules = load_rules(args.rules)
        report = audit([ingest(p) for p in args.documents], rules)
        result = render(report, args.format)
        if args.out:
            with Path(args.out).open("x", encoding="utf-8", newline="") as stream:
                stream.write(result)
        else:
            sys.stdout.write(result)
        if not report["coverage"]["complete"] or report["coverage"]["counts"]["inconclusive"]:
            return 2
        return 1 if report["coverage"]["counts"]["fail"] else 0
    except (OSError, ValueError, ImportError) as exc:
        print(f"Audit error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
