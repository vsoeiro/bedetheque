from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class BaseParser(ABC, Generic[T]):
    """Base class for all HTML parsers."""

    @abstractmethod
    def parse(self, html: str) -> T:
        """Parse HTML and return structured data."""
        ...
