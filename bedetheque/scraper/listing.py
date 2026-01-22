"""
Listing scrapers for bedetheque series and author lists.
"""
from typing import List
from bedetheque.http import BedethequeSession
from bedetheque.models.revue import Revue, RevueIssue
from bedetheque.schemas import RevueListItem, SerieListItem, AuteurListItem
from bedetheque.parsers.revue import RevueParser, RevueIssueParser, RevueListParser
from bedetheque.parsers.listing import SerieListParser, AuteurListParser

from .base import BaseScraper, SupportsGetByLetter


class SerieListScraper(BaseScraper[List[SerieListItem]], SupportsGetByLetter[SerieListItem]):
    """
    Scraper for retrieving lists of series.
    
    Implements SupportsGetByLetter to fetch series alphabetically.
    Does NOT support get_by_id (listing scrapers work by letter).
    """

    def __init__(self, session: BedethequeSession):
        super().__init__(session, SerieListParser())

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
        letter = letter.upper()
        url = f"{self.BASE_URL}/bandes_dessinees_{letter}.html"
        return await self.scrape(url)


class AuteurListScraper(BaseScraper[List[AuteurListItem]], SupportsGetByLetter[AuteurListItem]):
    """
    Scraper for retrieving lists of authors.
    
    Implements SupportsGetByLetter to fetch authors alphabetically.
    Does NOT support get_by_id (listing scrapers work by letter).
    """

    def __init__(self, session: BedethequeSession):
        super().__init__(session, AuteurListParser())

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
