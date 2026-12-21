"""Reproducible synthetic benchmark, not a real-world accuracy estimate."""
import json
import tempfile
import time
import tracemalloc
from pathlib import Path
from docaudit import audit, ingest


def main() -> None:
    tp = fp = fn = tn = uncertain = 0
    count = 200
    tracemalloc.start()
    start = time.perf_counter()
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        a, b = root / "a.txt", root / "b.txt"
        rule = {"id":"total", "type":"equal", "value_type":"number", "left":{"document":"a.txt","pattern":"TOTAL: (?P<value>[0-9.]+)"},"right":{"document":"b.txt","pattern":"TOTAL: (?P<value>[0-9.]+)"}}
        observed = expected = 0
        for i in range(count):
            mismatch = i % 2 == 0
            a.write_text(f"TOTAL: {i}.00\n", encoding="utf-8")
            b.write_text(f"TOTAL: {i + int(mismatch)}.00\n", encoding="utf-8")
            docs = [ingest(a), ingest(b)]
            expected += 2
            observed += sum(len(d.evidence) for d in docs)
            status = audit(docs, [rule])["checks"][0]["status"]
            if status == "inconclusive":
                uncertain += 1
            elif status == "fail":
                tp += mismatch
                fp += not mismatch
            else:
                fn += mismatch
                tn += not mismatch
    elapsed = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    print(json.dumps({"scope":"synthetic exact numeric comparison only", "cases":count,"tp":tp,"fp":fp,"fn":fn,"tn":tn,"inconclusive":uncertain,"precision":precision,"recall":recall,"f1":2*precision*recall/(precision+recall) if precision+recall else 0,"elapsed_seconds":elapsed,"peak_traced_python_bytes":peak,"extraction_coverage":observed/expected,"llm_tokens":0},indent=2))


if __name__ == "__main__":
    main()
