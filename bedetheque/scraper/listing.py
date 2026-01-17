from typing import List

from bedetheque.http import BedethequeSession
from bedetheque.models import SerieListItem, AuteurListItem
from bedetheque.parsers.listing import SerieListParser, AuteurListParser

from .base import BaseScraper


class SerieListScraper(BaseScraper[List[SerieListItem]]):
    """
    Scraper for retrieving lists of series.
    """

    BASE_URL = "https://www.bedetheque.com"

    def __init__(self, session: BedethequeSession):
        super().__init__(session, SerieListParser())

    async def get_by_id(self, id: int) -> List[SerieListItem]:
        raise NotImplementedError("Listing scrapers do not support get_by_id")


    async def get_by_letter(self, letter: str) -> List[SerieListItem]:
        """
        Fetch all series starting with a specific letter.

        Parameters
        ----------
        letter : str
            The letter to filter series by (A-Z, 0-9).

        Returns
        -------
        List[SerieListItem]
            List of series matching the letter.
        """
        # Ensure letter is uppercase, handle 0-9 if needed (usually '0' or specific number)
        # Bedetheque uses 'bandes_dessinees_{LETTRE}.html'
        letter = letter.upper()
        url = f"{self.BASE_URL}/bandes_dessinees_{letter}.html"
        return await self.scrape(url)


class AuteurListScraper(BaseScraper[List[AuteurListItem]]):
    """
    Scraper for retrieving lists of authors.
    """

    BASE_URL = "https://www.bedetheque.com"

    def __init__(self, session: BedethequeSession):
        super().__init__(session, AuteurListParser())

    async def get_by_id(self, id: int) -> List[AuteurListItem]:
        raise NotImplementedError("Listing scrapers do not support get_by_id")


    async def get_by_letter(self, letter: str) -> List[AuteurListItem]:
        """
        Fetch all authors starting with a specific letter.

        Parameters
        ----------
        letter : str
            The letter to filter authors by (A-Z).

        Returns
        -------
        List[AuteurListItem]
            List of authors matching the letter.
        """
        letter = letter.upper()
        url = f"{self.BASE_URL}/liste_auteurs_BD_{letter}.html"
        return await self.scrape(url)
