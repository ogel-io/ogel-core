"""Row and field validation."""

from __future__ import annotations

import re
from typing import Any

from ogel.models import OgelConfig, ValidationConfig, ValidationRule


class Validator:
    """Validates normalized rows according to validation rules."""

    def __init__(self, config: OgelConfig):
        self.config = config
        self._validation_by_col: dict[str, ValidationConfig] = {
            v.target_col: v for v in config.validations
        }

    def validate_row(self, row: dict[str, Any]) -> list[str]:
        """Validate a row. Returns list of error messages."""
        errors = []
        for target_col, validation in self._validation_by_col.items():
            value = row.get(target_col)
            for rule in validation.rules:
                error = self._apply_rule(target_col, value, rule)
                if error:
                    errors.append(error)
        return errors

    def _apply_rule(
        self, target_col: str, value: Any, rule: ValidationRule
    ) -> str | None:
        """Apply a single validation rule. Returns error message or None."""
        match rule.type:
            case "not_null":
                if value is None or value == "" or str(value).strip() == "":
                    return rule.message or f"{target_col} must not be null"
            case "positive":
                try:
                    num = float(str(value).replace(",", "."))
                    if num <= 0:
                        return rule.message or f"{target_col} must be positive"
                except (ValueError, TypeError):
                    pass
            case "negative":
                try:
                    num = float(str(value).replace(",", "."))
                    if num >= 0:
                        return rule.message or f"{target_col} must be negative"
                except (ValueError, TypeError):
                    pass
            case "regex":
                if rule.value and not re.match(rule.value, str(value) or ""):
                    return rule.message or f"{target_col} does not match pattern"
            case "in":
                if rule.value and value not in rule.value:
                    return rule.message or f"{target_col} must be one of {rule.value}"
            case "min":
                try:
                    num = float(str(value).replace(",", "."))
                    rule_val = float(rule.value)
                    if num < rule_val:
                        return rule.message or f"{target_col} must be >= {rule_val}"
                except (ValueError, TypeError):
                    pass
            case "max":
                try:
                    num = float(str(value).replace(",", "."))
                    rule_val = float(rule.value)
                    if num > rule_val:
                        return rule.message or f"{target_col} must be <= {rule_val}"
                except (ValueError, TypeError):
                    pass
        return None