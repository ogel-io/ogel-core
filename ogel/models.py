"""Pydantic models for ogel-core."""

from __future__ import annotations

from datetime import date
from enum import Enum
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


class SourceConfig(BaseModel):
    """Source file configuration."""

    delimiter: str = Field(default=";")
    encoding: str = Field(default="utf-8")
    skip_rows: int = Field(default=0, ge=0)
    header_row: int = Field(default=0, ge=0)
    quote_char: str | None = Field(default=None)


class ColumnMapping(BaseModel):
    """Column mapping configuration."""

    source_col: str
    target_col: str
    type: Literal["string", "int", "float", "date", "datetime", "bool"] = "string"
    format: str | None = Field(default=None)
    default: Any | None = Field(default=None)
    required: bool = Field(default=True)

    @field_validator("target_col")
    @classmethod
    def validate_target_col(cls, v: str) -> str:
        if not v or not v.replace("_", "").isalnum():
            msg = "target_col must be a valid identifier"
            raise ValueError(msg)
        return v


class ValidationRule(BaseModel):
    """Validation rule configuration."""

    type: Literal["not_null", "positive", "negative", "regex", "in", "min", "max"]
    value: Any | None = Field(default=None)
    message: str | None = Field(default=None)


class ValidationConfig(BaseModel):
    """Column validation configuration."""

    target_col: str
    rules: list[ValidationRule] = Field(default_factory=list)


class OgelConfig(BaseModel):
    """Main configuration model."""

    name: str
    version: str = Field(default="1.0.0")
    description: str | None = Field(default=None)
    source: SourceConfig = Field(default_factory=SourceConfig)
    mappings: list[ColumnMapping] = Field(default_factory=list)
    validations: list[ValidationConfig] = Field(default_factory=list)
    table_name: str | None = Field(default=None)
    batch_size: int = Field(default=1000, ge=1)


class RowData(BaseModel):
    """Normalized row data."""

    data: dict[str, Any]
    source_row: int
    errors: list[str] = Field(default_factory=list)

    def is_valid(self) -> bool:
        return len(self.errors) == 0


class OperationMode(str, Enum):
    """Operation mode for CLI."""

    LOAD = "load"
    VALIDATE = "validate"
    INIT_DB = "init-db"