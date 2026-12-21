# Discovery and positioning — 2026-12-21

Sources examined:
- https://docling-project.github.io/docling//_generated/examples/extraction/ — structured document extraction; potential extraction adapter, not a component copied here.
- https://github.com/dongsheng123132/doc-consistency — deterministic local document consistency checks, overlapping offline checks but narrower source types.
- https://github.com/Aaryan-Sharma-5/Proofline — deterministic reconciliation of accounts-payable document evidence, demonstrates prior art for reproducible decisions.
- https://github.com/tomvsaji/agentic-doc-reviewer-workflow — OCR and cross-document review in an AI-oriented workflow.
- https://github.com/raghavendrashivam474/DocAudit — overlapping name and software documentation quality focus. Name conflict risk: working name only; exact PyPI namespace and owner-specific GitHub availability not verified by search absence.

Positioning hypothesis: local-first evidence contract + operator-managed deterministic rulepacks + machine-readable partial coverage across heterogeneous document types. These are useful together but not proven unique. Target initial adopters: technical documentation reviewers and engineering/commercial teams reconciling fields. Validate with voluntary pilot users, not invented testimonials. Integrate optional Docling extraction only after API/dependency/license analysis.

Dependency license preliminarily checked from local metadata: defusedxml PSFL, PyYAML MIT, openpyxl MIT (not used in core); pypdf license metadata field empty, verify upstream license and transitive licenses before release. Apache-2.0 selected with owner authorization for the alpha distribution.
