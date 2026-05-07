"""DuckDB loader implementation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import duckdb

from ogel.models import ColumnMapping, OgelConfig
from ogel.loaders.base import BaseLoader


class DuckDBLoader(BaseLoader):
    """DuckDB loader implementation."""

    TYPE_MAP: dict[str, str] = {
        "string": "VARCHAR",
        "int": "BIGINT",
        "float": "DOUBLE",
        "date": "DATE",
        "datetime": "TIMESTAMP",
        "bool": "BOOLEAN",
    }

    def create_schema(self, target: str) -> None:
        db_path = self._resolve_path(target)
        table_name = self.config.table_name or "data"

        columns = []
        for mapping in self.config.mappings:
            col_type = self.TYPE_MAP.get(mapping.type, "VARCHAR")
            nullable = "" if mapping.required else "NULL"
            columns.append(f"{mapping.target_col} {col_type} {nullable}".strip())

        cols_sql = ", ".join(columns)
        sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({cols_sql})"

        conn = duckdb.connect(db_path)
        try:
            conn.execute(sql)
        finally:
            conn.close()

    def load_batch(self, target: str, rows: list[dict[str, Any]]) -> int:
        if not rows:
            return 0

        db_path = self._resolve_path(target)
        table_name = self.config.table_name or "data"

        target_cols = [m.target_col for m in self.config.mappings]
        placeholders = ", ".join(["?"] * len(target_cols))
        cols_sql = ", ".join(target_cols)

        sql = f"INSERT INTO {table_name} ({cols_sql}) VALUES ({placeholders})"

        conn = duckdb.connect(db_path)
        try:
            values = [[row.get(col) for col in target_cols] for row in rows]
            conn.executemany(sql, values)
            conn.commit()
        finally:
            conn.close()

        return len(rows)

    def get_column_types(self) -> dict[str, str]:
        return self.TYPE_MAP.copy()

    def _resolve_path(self, target: str) -> Path:
        target = Path(target)
        if not target.is_absolute():
            target = target.resolve()
        if target.suffix != ".duckdb":
            target = target.with_suffix(".duckdb")
        return target