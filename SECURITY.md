# Security and privacy — prerelease

The core performs no network requests, telemetry, macro execution, or archive extraction to disk. Inputs are untrusted; rulepacks must be trusted. File size (20 MiB), OOXML entry count/expansion/ratio and evidence count/length checks are implemented. XML uses defusedxml; HTML strips executable elements and reports escape HTML; CSV fields are protected against common spreadsheet formula prefixes. CLI uses exclusive output creation. Source files stay unchanged.

CLI audit processing runs in a separate subprocess with a wall-clock timeout (60 seconds by default), and the caller receives exit code 2 without a report if the deadline is exceeded. Direct Python API use has no automatic deadline. This is not a sandbox: Python regular expressions can have catastrophic backtracking, compressed PDFs and YAML alias workloads can exhaust memory, and CPU/memory are not independently capped. Do not expose this preview as a public upload service. Process untrusted files in a restricted isolated worker with OS-enforced time and memory limits. Reports themselves contain private data. Review links and output before sharing.

Optional `--redact-evidence` removes extracted text and captures from output, not document names, content hashes, locations or rule guidance. It is not a guarantee of anonymization. YAML aliases and duplicate/non-string mapping keys are rejected in 0.1.0a4; nested parsing and resource risks remain.

No CVE clearance claimed. Dependency vulnerability audit for this candidate and independent penetration/security review are pending. Report vulnerabilities privately to the maintainer via GitHub private reporting; do not attach client data.
