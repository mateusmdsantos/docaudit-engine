# Security and privacy — prerelease

The core performs no network requests, telemetry, macro execution, or archive extraction to disk. Inputs are untrusted; rulepacks must be trusted. File size (20 MiB), OOXML entry count/expansion/ratio and evidence count/length checks are implemented. XML uses defusedxml; HTML strips executable elements and reports escape HTML; CSV fields are protected against common spreadsheet formula prefixes. CLI uses exclusive output creation. Source files stay unchanged.

Known security limitations: Python regular expressions can have catastrophic backtracking on malicious input; the operator must use simple reviewed patterns. PDF parser decompression and parser CPU/memory are not fully sandboxed; 20 MiB compressed inputs can expand significantly. YAML alias workload and large reports are not fully resource isolated. Do not expose this preview as a public upload service. Process untrusted files in a restricted isolated worker with time and memory limits until isolation is implemented. Reports themselves contain private data. Review links and output before sharing.

No CVE clearance claimed. Dependency vulnerability audit and independent penetration/security review are pending. Report vulnerabilities privately to the maintainer via GitHub private reporting once a repository has been published; do not attach client data.
