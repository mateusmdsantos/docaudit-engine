# Changelog

## 0.1.0a3 — deadline and rulepack validation
- CLI runs each audit in a separate process with a configurable wall-clock deadline and writes no report on timeout.
- Added `--version`; tightened malformed rule types, duplicate JSON keys and YAML parse handling.
- Added regression tests and a reproducible public pilot protocol; isolation is not a memory sandbox.

## 0.1.0a2 — licensed alpha candidate
- Adopt Apache-2.0 and declare package license metadata.
- Rebuild and retest the alpha distribution; scope and security restrictions remain unchanged.

## 0.1.0a1 — development preview
- Local ingestion, normalized evidence, six deterministic rules, CLI, four report formats, synthetic tests and benchmark.
- Partial and unsupported extraction explicitly reported.
- Not publicly released.
