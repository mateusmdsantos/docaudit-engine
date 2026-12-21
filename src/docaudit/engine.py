"""Deterministic rule engine. Rulepacks are trusted configuration, not documents."""
import json
import re
from dataclasses import asdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any
from .model import Document, digest

KINDS = {"required", "forbidden", "equal", "range", "date_order", "duplicates"}
SEVERITIES = {"info", "low", "medium", "high", "critical"}


def load_rules(path: str | Path) -> list[dict[str, Any]]:
    p = Path(path)
    with p.open("rb") as stream:
        raw = stream.read(256_001)
    if len(raw) > 256_000:
        raise ValueError("Rulepack exceeds size limit")
    if p.suffix.lower() in {".yaml", ".yml"}:
        import yaml
        class StrictLoader(yaml.SafeLoader):
            def compose_node(self, parent, index):
                if self.check_event(yaml.AliasEvent):
                    raise ValueError("YAML aliases are not supported in rulepacks")
                return super().compose_node(parent, index)

            def construct_mapping(self, node, deep=False):
                result = {}
                for key_node, value_node in node.value:
                    key = self.construct_object(key_node, deep=deep)
                    if not isinstance(key, str) or key in result:
                        raise ValueError("Duplicate or non-string YAML rulepack key")
                    result[key] = self.construct_object(value_node, deep=deep)
                return result

        try:
            obj = yaml.load(raw, Loader=StrictLoader)
        except yaml.YAMLError as exc:
            raise ValueError("Invalid YAML rulepack") from exc
    else:
        def unique(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError(f"Duplicate JSON rulepack key: {key}")
                result[key] = value
            return result
        obj = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(obj, dict) or type(obj.get("version")) is not int or obj.get("version") != 1:
        raise ValueError("Expected version 1 rulepack")
    return validate(obj.get("rules"))


def validate(rules: Any) -> list[dict[str, Any]]:
    if not isinstance(rules, list) or not 1 <= len(rules) <= 500:
        raise ValueError("Expected 1–500 rules")
    seen = set()
    for rule in rules:
        if not isinstance(rule, dict) or not isinstance(rule.get("id"), str) or not rule["id"] or rule["id"] in seen:
            raise ValueError("Rules require unique non-empty IDs")
        seen.add(rule["id"])
        kind = rule.get("type")
        severity = rule.get("severity", "medium")
        if not isinstance(kind, str) or kind not in KINDS or not isinstance(severity, str) or severity not in SEVERITIES:
            raise ValueError(f"Invalid type/severity: {rule['id']}")
        for key in ("left", "right") if kind in {"equal", "date_order"} else ("left",):
            selector = rule.get(key)
            if not isinstance(selector, dict) or not isinstance(selector.get("document"), str) or not isinstance(selector.get("pattern"), str):
                raise ValueError(f"Missing selector: {rule['id']}:{key}")
            if not selector["pattern"] or len(selector["pattern"]) > 500:
                raise ValueError("Pattern must contain 1–500 characters")
            try:
                re.compile(selector["pattern"])
            except re.error as exc:
                raise ValueError("Invalid selector regex") from exc
        value_type = rule.get("value_type", "text")
        if not isinstance(value_type, str) or value_type not in {"text", "number", "date"}:
            raise ValueError("Invalid value_type")
        if "suggestion" in rule and not isinstance(rule["suggestion"], str):
            raise ValueError("Suggestion must be text")
        if kind == "range":
            try:
                low, high = Decimal(str(rule["min"])), Decimal(str(rule["max"]))
                if not low.is_finite() or not high.is_finite() or low > high:
                    raise ValueError("Invalid range")
            except (KeyError, InvalidOperation) as exc:
                raise ValueError("Invalid range") from exc
    return rules


def select(documents: dict[str, Document], selector: dict) -> tuple[list[dict], bool]:
    doc = documents.get(selector["document"])
    if not doc or doc.status == "error":
        return [], False
    pattern = re.compile(selector["pattern"])
    matches = []
    for item in doc.evidence:
        for match in pattern.finditer(item.text):
            value = match.groupdict().get("value") if "value" in match.groupdict() else match.group(0)
            if value is None:
                continue
            matches.append({"evidence_id": item.id, "document": item.document, "location": item.location, "text": item.text, "value": value, "span": list(match.span())})
            if len(matches) >= 1000:
                return matches, False
    return matches, doc.status == "ok"


def typed(value: str, kind: str) -> Any:
    if kind == "number":
        result = Decimal(value.strip())
        if not result.is_finite():
            raise ValueError("Nonfinite number")
        return result
    if kind == "date":
        return date.fromisoformat(value.strip())
    return value.strip()


def evaluate(rule: dict, documents: dict[str, Document]) -> dict:
    left, complete_l = select(documents, rule["left"])
    kind = rule["type"]
    right, complete_r = select(documents, rule["right"]) if kind in {"equal", "date_order"} else ([], True)
    complete = complete_l and complete_r
    status = "inconclusive"
    reason = "Insufficient or ambiguous evidence"
    try:
        if kind == "required":
            status = "pass" if left else "fail" if complete else "inconclusive"
            reason = "Required pattern found" if left else "Required pattern not observed"
        elif kind == "forbidden":
            status = "fail" if left else "pass" if complete else "inconclusive"
            reason = "Forbidden pattern observed" if left else "Forbidden pattern not observed"
        elif kind == "duplicates":
            values = [typed(x["value"], rule.get("value_type", "text")) for x in left]
            status = "fail" if len(values) != len(set(values)) else "pass" if complete and values else "inconclusive"
            reason = "Duplicate captured values" if status == "fail" else "No duplicate observed"
        elif kind == "range" and left:
            values = [typed(x["value"], "number") for x in left]
            bad = any(not Decimal(str(rule["min"])) <= v <= Decimal(str(rule["max"])) for v in values)
            status = "fail" if bad else "pass" if complete else "inconclusive"
            reason = "Value outside bounds" if bad else "Observed values within bounds"
        elif kind in {"equal", "date_order"} and left and right:
            value_type = "date" if kind == "date_order" else rule.get("value_type", "text")
            lv = {typed(x["value"], value_type) for x in left}
            rv = {typed(x["value"], value_type) for x in right}
            if len(lv) == len(rv) == 1:
                a, b = next(iter(lv)), next(iter(rv))
                same = a == b if kind == "equal" else a <= b
                status = "pass" if same and complete else "fail" if not same else "inconclusive"
                reason = "Comparison satisfied" if same else "Captured values violate comparison"
    except (ValueError, InvalidOperation):
        reason = "Captured value cannot be parsed as requested"
    refs = left + right
    return {"id": digest(json.dumps([rule, refs], ensure_ascii=False, sort_keys=True).encode()), "rule_id": rule["id"], "status": status, "severity": rule.get("severity", "medium"), "description": reason, "suggestion": rule.get("suggestion", "Review source evidence and rule scope."), "method": "deterministic", "review": "pending" if status != "pass" else "not_required", "scope_complete": complete, "evidence": refs}


def audit(documents: list[Document], rules: list[dict[str, Any]]) -> dict:
    rules = validate(rules)
    mapping = {d.name: d for d in documents}
    if not documents or len(mapping) != len(documents):
        raise ValueError("Document names must be unique")
    checks = [evaluate(rule, mapping) for rule in rules]
    counts = {s: sum(x["status"] == s for x in checks) for s in ("pass", "fail", "inconclusive")}
    hashes: dict[str, list[str]] = {}
    for d in documents:
        if d.sha256:
            hashes.setdefault(d.sha256, []).append(d.name)
    from . import __version__
    return {"schema_version": 1, "engine_version": __version__, "rulepack_sha256": digest(json.dumps(rules, sort_keys=True).encode()), "coverage": {"complete": all(d.status == "ok" for d in documents) and all(x["scope_complete"] for x in checks), "documents": len(documents), "checks": len(checks), "counts": counts}, "documents": [asdict(d) for d in documents], "duplicate_documents": [v for v in hashes.values() if len(v) > 1], "checks": checks}
