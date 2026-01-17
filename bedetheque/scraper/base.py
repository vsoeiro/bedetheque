from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from bedetheque.http import BedethequeSession
from bedetheque.parsers.base import BaseParser

T = TypeVar("T")


class BaseScraper(ABC, Generic[T]):
    """
    Base scraper that combines HTTP session + Parser.

    Abstract class providing the foundation for entity scrapers
    that fetch and parse HTML from bedetheque.com.

    Parameters
    ----------
    session : BedethequeSession
        The HTTP session for making requests.
    parser : BaseParser[T]
        The parser for extracting data from HTML.
    """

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

    @abstractmethod
    async def get_by_id(self, id: int) -> T:
        """
        Fetch entity by its ID.

        Parameters
        ----------
        id : int
            The unique identifier of the entity.

        Returns
        -------
        T
            The parsed domain object.
        """
        ...
