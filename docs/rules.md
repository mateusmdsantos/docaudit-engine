# Rulepack contract v1

A JSON object with `version: 1` and `rules` array. YAML uses the same structure and an optional safe loader; duplicate/non-string mapping keys and aliases are rejected. Rules are trusted operator configuration, never extracted from document instructions.

- `id`: unique nonempty string; `type`: required, forbidden, equal, range, date_order, duplicates.
- `left`, and `right` for equal/date_order: `{ "document": "file.txt", "pattern": "TOTAL: (?P<value>[0-9.]+)" }`. Document basenames must be unique. Python regular expressions run independently over each evidence item; named group `value` captures field values, otherwise entire match is used. No fuzzy joins.
- `value_type`: text (case-sensitive, trimmed), number (decimal dot, no thousands separators), date (ISO date). `date_order` enforces left <= right. `range` requires numeric `min` and `max` (inclusive). `duplicates` compares all captures from one selector.
- `severity`: info/low/medium/high/critical; `suggestion`: operator-provided guidance.
- Cross-field comparisons require exactly one distinct parsed value on each side. Multiple differing values, unavailable extraction and parse errors require review. A positive pattern occurrence supports a required check, but does not certify other document content.

See `rulepacks/demo.json`. Add new domain rulepacks without modifying core; explicitly document whose criteria they implement and which evidence is required. No built-in legal rules are claimed.
