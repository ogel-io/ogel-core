"""Abstract loader interface."""

from abc import ABC, abstractmethod
from typing import Any

from ogel.models import OgelConfig


class BaseLoader(ABC):
    """Abstract loader interface."""

    def __init__(self, config: OgelConfig):
        self.config = config

    @abstractmethod
    def create_schema(self, target: str) -> None:
        """Create schema in target."""
        ...

    @abstractmethod
    def load_batch(self, target: str, rows: list[dict[str, Any]]) -> int:
        """Load batch of rows into target. Returns number of loaded rows."""
        ...

    @abstractmethod
    def get_column_types(self) -> dict[str, str]:
        """Get DuckDB column type mapping."""
        ...