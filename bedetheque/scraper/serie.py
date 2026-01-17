from bedetheque.http import BedethequeSession
from bedetheque.models import Serie
from bedetheque.parsers import SerieParser

from .base import BaseScraper


class SerieScraper(BaseScraper[Serie]):
    """Scraper for series pages on bedetheque.com."""

    BASE_URL = "https://www.bedetheque.com"

    def __init__(self, session: BedethequeSession):
        super().__init__(session, SerieParser())

    async def get_by_id(self, id: int) -> Serie:
        """Fetch series by ID.
        
        Note: The URL requires a slug which we don't know.
        We use a minimal URL pattern.
        """
        url = f"{self.BASE_URL}/serie-{id}-BD-.html"
        return await self.scrape(url)

    async def get_by_url(self, url: str) -> Serie:
        """Fetch series by full URL."""
        return await self.scrape(url)
