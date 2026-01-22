"""
Base scraper classes and protocols for bedetheque scrapers.

This module defines the base scraper classes and optional protocols
that scrapers can implement based on their capabilities.
"""
from abc import ABC
from typing import Generic, TypeVar, Protocol, runtime_checkable

from bedetheque.http import BedethequeSession
from bedetheque.parsers.base import BaseParser

T = TypeVar("T")
T_co = TypeVar("T_co", covariant=True)


# ============================================================================
# Protocols (Interface Segregation)
# ============================================================================

@runtime_checkable
class SupportsGetById(Protocol[T_co]):
    """Protocol for scrapers that support fetching by numeric ID."""
    async def get_by_id(self, id: int) -> T_co: ...


@runtime_checkable
class SupportsGetByLetter(Protocol[T_co]):
    """Protocol for scrapers that support fetching by letter (A-Z)."""
    async def get_by_letter(self, letter: str) -> list[T_co]: ...


# ============================================================================
# Base Scraper
# ============================================================================

class BaseScraper(ABC, Generic[T]):
    """
    Base scraper that combines HTTP session + Parser.

    Abstract class providing the foundation for entity scrapers
    that fetch and parse HTML from bedetheque.com.

    Subclasses can optionally implement:
    - SupportsGetById: if entities can be fetched by numeric ID
    - SupportsGetByLetter: if entities can be listed by starting letter

    Parameters
    ----------
    session : BedethequeSession
        The HTTP session for making requests.
    parser : BaseParser[T]
        The parser for extracting data from HTML.
    """

    BASE_URL = "https://www.bedetheque.com"

    def __init__(self, session: BedethequeSession, parser: BaseParser[T]):
        self._session = session
        self._parser = parser

    @property
    def session(self) -> BedethequeSession:
        return self._session

    @property
    def parser(self) -> BaseParser[T]:
        return self._parser

    async def scrape(self, url: str) -> T:
        """
        Fetch page and parse it.

        Parameters
        ----------
        url : str
            The full URL to fetch.

        Returns
        -------
        T
            The parsed domain object.
        """
        html = await self._session.fetch_page(url)
        return self._parser.parse(html)
