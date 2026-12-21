import argparse
import json
import math
import subprocess
import sys
from pathlib import Path
from . import __version__


def worker_request(request: dict, timeout: float) -> subprocess.CompletedProcess:
    """Bound CLI wall-clock processing in a separate process, not a sandbox."""
    return subprocess.run(
        [sys.executable, "-m", "docaudit._worker"],
        input=json.dumps(request), capture_output=True, text=True,
        encoding="utf-8", timeout=timeout, check=False,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local deterministic evidence-first document audit")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("documents", nargs="+", help="Local document paths (unique basenames)")
    parser.add_argument("--rules", required=True, help="Trusted JSON or YAML rulepack")
    parser.add_argument("--format", choices=["json", "html", "md", "csv"], default="json")
    parser.add_argument("--out", help="New output path; never overwrites existing files")
    parser.add_argument("--redact-evidence", action="store_true", help="Omit extracted text and captured values; metadata remains sensitive")
    parser.add_argument("--timeout", type=float, default=60.0, help="Maximum audit worker time in seconds (0.01–600; default 60)")
    args = parser.parse_args(argv)
    try:
        if not math.isfinite(args.timeout) or not 0.01 <= args.timeout <= 600:
            raise ValueError("Timeout must be between 0.01 and 600 seconds")
        if args.out and Path(args.out).exists():
            raise FileExistsError(f"Output already exists: {args.out}")
        proc = worker_request({"documents": args.documents, "rules": args.rules, "format": args.format, "redact_evidence": args.redact_evidence}, args.timeout)
        if proc.returncode not in (0, 1, 2) or not proc.stdout:
            detail = proc.stderr.strip().splitlines()
            raise ValueError(detail[-1][:500] if detail else "Audit worker failed without a report")
        result = proc.stdout
        if args.out:
            with Path(args.out).open("x", encoding="utf-8", newline="") as stream:
                stream.write(result)
        else:
            sys.stdout.write(result)
        return proc.returncode
    except subprocess.TimeoutExpired:
        print("Audit error: worker timed out; no complete report was produced", file=sys.stderr)
        return 2
    except (OSError, ValueError, ImportError) as exc:
        print(f"Audit error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
