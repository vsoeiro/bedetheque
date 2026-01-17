from bedetheque.http import BedethequeSession
from bedetheque.models import Auteur
from bedetheque.parsers import AuteurParser

from .base import BaseScraper


class AuteurScraper(BaseScraper[Auteur]):
    """Scraper for author pages on bedetheque.com."""

    BASE_URL = "https://www.bedetheque.com"

    def __init__(self, session: BedethequeSession):
        super().__init__(session, AuteurParser())

    async def get_by_id(self, id: int) -> Auteur:
        """Fetch author by ID.
        
        Note: The URL requires a slug which we don't know.
        We use a search/redirect pattern instead.
        """
        # Direct URL pattern (requires knowing the slug)
        # For now, we use a minimal URL that should redirect
        url = f"{self.BASE_URL}/auteur-{id}-BD-.html"
        return await self.scrape(url)

    async def get_by_url(self, url: str) -> Auteur:
        """Fetch author by full URL."""
        return await self.scrape(url)
