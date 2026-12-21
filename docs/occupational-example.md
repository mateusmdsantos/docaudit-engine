# Synthetic occupational-document reconciliation

Demonstrates an engineering workflow: reconcile a fictional occupational risk inventory with a fictional medical-monitoring summary. This is not a legal rule set or a medical recommendation. All values are invented; no real employers or workers are represented.

```sh
docaudit examples/occupational/inventory.txt examples/occupational/monitoring.txt --rules examples/occupational/rules.json --out occupational-report.json --redact-evidence
```

Expected: exit code 1, two failures and one pass, complete extraction for the two synthetic TXT files only. The checks compare group codes, noise values and review markers, not the adequacy of exposure assessments or medical surveillance. `--redact-evidence` removes extracted text and captures but retains names, hashes, rule IDs and guidance. Review outputs before sharing; this is not anonymization.
