"""
Scraper for author pages on bedetheque.com.
"""
from bedetheque.http import BedethequeSession
from bedetheque.models import Auteur
from bedetheque.parsers import AuteurParser
from bedetheque.db.repositories.auteur import AuteurRepository

from .base import BaseScraper, SupportsGetById


class AuteurScraper(BaseScraper[Auteur], SupportsGetById[Auteur]):
    """
    Scraper for author pages on bedetheque.com.
    """

    BASE_URL = "https://www.bedetheque.com"

    def __init__(self, session: BedethequeSession, repo: AuteurRepository | None = None):
        super().__init__(session, AuteurParser())
        self._repo = repo

    async def get_by_id(self, id: int) -> Auteur:
        """
        Fetch author by ID and save if repository is provided.

        Parameters
        ----------
        id : int
            The unique identifier of the author.

        Returns
        -------
        Auteur
            The fetched and optionally persisted author.
        """
        url = f"{self.BASE_URL}/auteur-{id}-BD-.html"
        auteur = await self.scrape(url)
        if self._repo:
            await self._repo.save(auteur)
        return auteur

    async def get_by_url(self, url: str) -> Auteur:
        """
        Fetch author by full URL and save if repository is provided.

        Parameters
        ----------
        url : str
            The full URL to the author's page.

        Returns
        -------
        Auteur
            The fetched and optionally persisted author.
        """
        auteur = await self.scrape(url)
        if self._repo:
            await self._repo.save(auteur)
        return auteur
