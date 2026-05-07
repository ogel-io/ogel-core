"""Transformation pipeline orchestration."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterator

from ogel.config import load_config
from ogel.engine.normalize import Normalizer
from ogel.engine.validate import Validator
from ogel.errors import NormalizeError, OgelError, ValidationError
from ogel.loaders.duckdb import DuckDBLoader
from ogel.models import OgelConfig, RowData
from ogel.parsers.csv import CsvParser


class Pipeline:
    """Orchestrates the parse → normalize → validate → load pipeline."""

    def __init__(self, config: OgelConfig):
        self.config = config
        self.parser = CsvParser(config)
        self.normalizer = Normalizer(config)
        self.validator = Validator(config)
        self.loader = DuckDBLoader(config)

    def validate_source(self, source: str | Path) -> tuple[int, int, list[str]]:
        """Validate source file without loading. Returns (valid, invalid, errors)."""
        errors = []
        valid_rows = 0
        invalid_rows = 0

        for row in self.parser.parse(source):
            try:
                normalized = self.normalizer.normalize_row(row)
                validation_errors = self.validator.validate_row(normalized)
                if validation_errors:
                    invalid_rows += 1
                    errors.extend(validation_errors)
                else:
                    valid_rows += 1
            except OgelError as e:
                invalid_rows += 1
                errors.append(str(e))

        return valid_rows, invalid_rows, errors

    def load(
        self, source: str | Path, target: str, batch_size: int | None = None
    ) -> tuple[int, int]:
        """Load source to target. Returns (loaded, errors_count)."""
        batch_size = batch_size or self.config.batch_size
        error_count = 0
        loaded_count = 0
        batch: list[dict[str, Any]] = []

        for row in self.parser.parse(source):
            try:
                normalized = self.normalizer.normalize_row(row)
                validation_errors = self.validator.validate_row(normalized)
                if validation_errors:
                    error_count += 1
                    continue

                batch.append(normalized)
                if len(batch) >= batch_size:
                    loaded_count += self.loader.load_batch(target, batch)
                    batch = []

            except OgelError:
                error_count += 1
                continue

        if batch:
            loaded_count += self.loader.load_batch(target, batch)

        return loaded_count, error_count

    def init_db(self, target: str) -> None:
        """Initialize database with schema from config."""
        self.loader.create_schema(target)


def run_pipeline(
    config_path: str | Path,
    source: str | Path | None = None,
    target: str | None = None,
    mode: str = "load",
) -> dict:
    """Run the pipeline with given config."""
    config = load_config(config_path)
    pipeline = Pipeline(config)

    match mode:
        case "load":
            if not source or not target:
                msg = "source and target required for load mode"
                raise ValueError(msg)
            pipeline.init_db(target)
            loaded, errors = pipeline.load(source, target)
            return {"loaded": loaded, "errors": errors}
        case "validate":
            if not source:
                msg = "source required for validate mode"
                raise ValueError(msg)
            valid, invalid, errors = pipeline.validate_source(source)
            return {"valid": valid, "invalid": invalid, "errors": errors}
        case "init-db":
            if not target:
                msg = "target required for init-db mode"
                raise ValueError(msg)
            pipeline.init_db(target)
            return {"initialized": True}
        case _:
            msg = f"Unknown mode: {mode}"
            raise ValueError(msg)