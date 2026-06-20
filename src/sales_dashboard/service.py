"""Validation, calculations, KPIs, and alerts."""

from __future__ import annotations
from typing import Any
from .config import ALERT_RULES, DERIVED_FIELDS, FIELDS, KPI_DEFINITIONS
from .storage import JsonRepository


def _number(value: Any, name: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{name} must be numeric.") from error


def _calculate(operation: str, values: list[float]) -> float:
    if operation == "multiply": return values[0] * values[1]
    if operation == "multiply3": return values[0] * values[1] * values[2]
    if operation == "add": return values[0] + values[1]
    if operation == "subtract": return values[0] - values[1]
    if operation == "subtract_reverse": return values[1] - values[0]
    if operation == "positive_difference": return max(values[0] - values[1], 0)
    if operation == "sum_fields": return sum(values)
    if operation == "ratio": return values[0] / values[1] if values[1] else 0
    if operation == "percent": return values[0] / values[1] * 100 if values[1] else 0
    if operation == "percent_product": return values[0] * values[1] / 100
    if operation == "formula_cash": return values[0] + values[1] - values[2] - values[3]
    if operation == "formula_leave": return values[0] - values[1] - values[2]
    raise ValueError(f"Unsupported calculation: {operation}")


class BusinessService:
    def __init__(self, repository: JsonRepository) -> None:
        self.repository = repository

    def prepare(self, raw: dict[str, Any]) -> dict[str, Any]:
        record: dict[str, Any] = {}
        for name, field_type in FIELDS.items():
            if name not in raw:
                raise ValueError(f"Missing required field: {name}")
            if field_type == "float":
                record[name] = _number(raw[name], name)
            else:
                value = str(raw[name]).strip()
                if not value:
                    raise ValueError(f"{name} cannot be empty.")
                record[name] = value
        for rule in DERIVED_FIELDS:
            values = [_number(record[field], field) for field in rule["fields"]]
            record[rule["name"]] = round(_calculate(rule["op"], values), 2)
        return record

    def add(self, raw: dict[str, Any]) -> dict[str, Any]:
        record = self.prepare(raw)
        records = self.repository.load()
        records.append(record)
        self.repository.save(records)
        return record

    def replace_all(self, raw_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        records = [self.prepare(item) for item in raw_records]
        self.repository.save(records)
        return records

    def records(self) -> list[dict[str, Any]]:
        return self.repository.load()

    def summary(self) -> dict[str, float]:
        records = self.records()
        result: dict[str, float] = {}
        for definition in KPI_DEFINITIONS:
            values = [float(row.get(definition.get("field", ""), 0) or 0) for row in records]
            op = definition["op"]
            if op == "count": value = len(records)
            elif op == "sum": value = sum(values)
            elif op == "avg": value = sum(values) / len(values) if values else 0
            elif op == "max": value = max(values, default=0)
            else: raise ValueError(f"Unsupported KPI: {op}")
            result[definition["label"]] = round(float(value), 2)
        return result

    def alerts(self) -> list[str]:
        messages: list[str] = []
        for index, record in enumerate(self.records(), start=1):
            for rule in ALERT_RULES:
                left = float(record.get(rule["field"], 0) or 0)
                right = float(record.get(rule.get("compare_field"), rule.get("value", 0)) or 0)
                op = rule["op"]
                triggered = (
                    (op == "gt" and left > right)
                    or (op == "lt" and left < right)
                    or (op == "lte" and left <= right)
                    or (op == "lte_field" and left <= right)
                )
                if triggered:
                    messages.append(f"Record {index}: {rule['message']}")
        return messages
