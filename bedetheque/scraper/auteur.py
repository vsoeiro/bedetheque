from bedetheque.http import BedethequeSession
from bedetheque.models import Auteur
from bedetheque.parsers import AuteurParser

from .base import BaseScraper


class AuteurScraper(BaseScraper[Auteur]):
    """
    Scraper for author pages on bedetheque.com.

    Fetches and parses author information from the website.
    """

    BASE_URL = "https://www.bedetheque.com"

    def __init__(self, session: BedethequeSession):
        super().__init__(session, AuteurParser())

    async def get_by_id(self, id: int) -> Auteur:
        """
        Fetch author by ID.

        Parameters
        ----------
        id : int
            The unique identifier of the author.

        Returns
        -------
        Auteur
            The parsed author data.

        Notes
        -----
        The URL requires a slug which we don't know.
        We use a minimal URL pattern that should redirect.
        """
        url = f"{self.BASE_URL}/auteur-{id}-BD-.html"
        return await self.scrape(url)

    async def get_by_url(self, url: str) -> Auteur:
        """
        Fetch author by full URL.

        Parameters
        ----------
        url : str
            The full URL of the author page.

        Returns
        -------
        Auteur
            The parsed author data.
        """
        return await self.scrape(url)
