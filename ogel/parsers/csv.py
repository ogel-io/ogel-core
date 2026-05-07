"""CSV parser implementation."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any, Iterator

from ogel.models import OgelConfig
from ogel.parsers.base import BaseParser


class CsvParser(BaseParser):
    """CSV parser with flexible configuration."""

    def parse(self, source: str | Path) -> Iterator[dict[str, Any]]:
        source = Path(source)
        encoding = self.config.source.encoding
        delimiter = self.config.source.delimiter
        skip_rows = self.config.source.skip_rows
        header_row = self.config.source.header_row
        quote_char = self.config.source.quote_char

        with open(source, encoding=encoding, newline="") as f:
            reader = csv.DictReader(
                f, delimiter=delimiter, quotechar=quote_char or '"'
            )
            for row_num, row in enumerate(reader, start=1):
                if row_num <= skip_rows:
                    continue
                yield dict(row)

    def get_headers(self, source: str | Path) -> list[str]:
        source = Path(source)
        encoding = self.config.source.encoding
        delimiter = self.config.source.delimiter
        header_row = self.config.source.header_row
        quote_char = self.config.source.quote_char

        with open(source, encoding=encoding, newline="") as f:
            reader = csv.DictReader(
                f, delimiter=delimiter, quotechar=quote_char or '"'
            )
            return reader.fieldnames or []