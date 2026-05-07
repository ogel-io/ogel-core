"""Value normalization/transformation."""

from __future__ import annotations

from datetime import datetime, date
from typing import Any
import re

from dateutil import parser

from ogel.errors import NormalizeError
from ogel.models import ColumnMapping, OgelConfig


class Normalizer:
    """Normalizes values based on column mappings."""

    def __init__(self, config: OgelConfig):
        self.config = config
        self._mapping_by_source: dict[str, ColumnMapping] = {
            m.source_col: m for m in config.mappings
        }

    def normalize_row(self, row: dict[str, Any]) -> dict[str, Any]:
        """Normalize a row according to mappings."""
        result = {}
        for mapping in self.config.mappings:
            source_col = mapping.source_col
            target_col = mapping.target_col
            value = row.get(source_col)

            value = self._apply_default(mapping, value)
            value = self._normalize_value(value, mapping)

            result[target_col] = value

        return result

    def _apply_default(self, mapping: ColumnMapping, value: Any) -> Any:
        """Apply default value if value is empty/None."""
        if (value is None or value == "" or str(value).strip() == "") and mapping.default is not None:
            return mapping.default
        return value

    def _normalize_value(self, value: Any, mapping: ColumnMapping) -> Any:
        """Normalize value based on type."""
        if value is None or value == "" or str(value).strip() == "":
            return None

        try:
            match mapping.type:
                case "string":
                    return str(value).strip()
                case "int":
                    return int(float(str(value)))
                case "float":
                    return float(str(value).replace(",", "."))
                case "bool":
                    return self._normalize_bool(value)
                case "date":
                    return self._normalize_date(value, mapping.format)
                case "datetime":
                    return self._normalize_datetime(value, mapping.format)
                case _:
                    return str(value)
        except (ValueError, TypeError) as e:
            raise NormalizeError(
                f"Failed to normalize {mapping.source_col}: "
                f"{value!r} to {mapping.type}: {e}"
            )

    def _normalize_bool(self, value: Any) -> bool:
        """Normalize to bool."""
        if isinstance(value, bool):
            return value
        lower = str(value).lower().strip()
        if lower in ("1", "yes", "true", "ja", "y", "on"):
            return True
        if lower in ("0", "no", "false", "nein", "n", "off", ""):
            return False
        return bool(value)

    def _normalize_date(self, value: Any, fmt: str | None) -> date | None:
        """Normalize to date."""
        if value is None:
            return None

        if isinstance(value, (date, datetime)):
            if isinstance(value, datetime):
                return value.date()
            return value

        if fmt:
            return datetime.strptime(str(value), fmt).date()

        return parser.parse(str(value)).date()

    def _normalize_datetime(
        self, value: Any, fmt: str | None
    ) -> datetime | None:
        """Normalize to datetime."""
        if value is None:
            return None

        if isinstance(value, datetime):
            return value

        if fmt:
            return datetime.strptime(str(value), fmt)

        return parser.parse(str(value))