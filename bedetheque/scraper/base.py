from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from bedetheque.http import BedethequeSession
from bedetheque.parsers.base import BaseParser

T = TypeVar("T")


class BaseScraper(ABC, Generic[T]):
    """Base scraper that combines HTTP session + Parser."""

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
        """Fetch page and parse it."""
        html = await self._session.fetch_page(url)
        return self._parser.parse(html)

    @abstractmethod
    async def get_by_id(self, id: int) -> T:
        """Fetch entity by its ID."""
        ...
