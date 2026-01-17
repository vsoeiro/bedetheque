from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class BaseParser(ABC, Generic[T]):
    """
    Base class for all HTML parsers.

    Abstract class defining the interface for parsing HTML content
    into structured domain objects.
    """

    @abstractmethod
    def parse(self, html: str) -> T:
        """
        Parse HTML and return structured data.

        Parameters
        ----------
        html : str
            The raw HTML content to parse.

        Returns
        -------
        T
            The parsed domain object.
        """
        ...
