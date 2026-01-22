"""
Base classes and protocols for HTML parsers.

This module defines the abstract base class and protocols for parsing
HTML content into structured domain objects.
"""
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Protocol, runtime_checkable

from bs4 import Tag

T = TypeVar("T")
T_co = TypeVar("T_co", covariant=True)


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


@runtime_checkable
class SupportsParseElement(Protocol[T_co]):
    """
    Protocol for parsers that can parse BeautifulSoup elements.

    Use this when a parser needs to parse HTML fragments (Tags)
    instead of complete HTML documents. This is common for nested
    entities like albums within a series page.
    """

    def parse_element(self, element: Tag, parent_id: int | str) -> T_co:
        """
        Parse a BeautifulSoup Tag and return structured data.

        Parameters
        ----------
        element : Tag
            The BeautifulSoup Tag to parse.
        parent_id : int or str
            The identifier of the parent entity.

        Returns
        -------
        T_co
            The parsed domain object.
        """
        ...
