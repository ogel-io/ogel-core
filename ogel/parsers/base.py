"""Abstract parser interface."""

from abc import ABC, abstractmethod
from typing import Any, Iterator

from ogel.models import OgelConfig


class BaseParser(ABC):
    """Abstract parser interface."""

    def __init__(self, config: OgelConfig):
        self.config = config

    @abstractmethod
    def parse(self, source: str) -> Iterator[dict[str, Any]]:
        """Parse source and yield rows as dictionaries."""
        ...

    @abstractmethod
    def get_headers(self, source: str) -> list[str]:
        """Get headers from source file."""
        ...