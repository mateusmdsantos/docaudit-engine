# Changelog

## 0.1.0a4 - report data minimization and stricter YAML
- Added opt-in evidence text and capture redaction in all report formats without changing the audit outcome or evidence IDs; metadata remains potentially sensitive.
- Reject duplicate/non-string YAML mapping keys and aliases in rulepacks.
- Added a synthetic occupational-document reconciliation example, documentation index and package project links.
- Added regression tests and CI coverage artifact configuration.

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
