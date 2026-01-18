from bedetheque.http import BedethequeSession
from bedetheque.models import Serie
from bedetheque.parsers import SerieParser

from .base import BaseScraper


class SerieScraper(BaseScraper[Serie]):
    """
    Scraper for series pages on bedetheque.com.

    Fetches and parses series information from the website.
    """

    BASE_URL = "https://www.bedetheque.com"

    def __init__(self, session: BedethequeSession):
        super().__init__(session, SerieParser())

    async def get_by_id(self, id: int) -> Serie:
        """
        Fetch series by ID.

        Ensures the URL includes the `__10000` suffix to get all albums.

        Parameters
        ----------
        id : int
            The unique identifier of the series.

        Returns
        -------
        Serie
            The parsed series data.
        """
        url = f"{self.BASE_URL}/serie-{id}-BD-__10000.html"
        return await self.scrape(url)

    async def get_by_url(self, url: str) -> Serie:
        """
        Fetch series by full URL.

        Ensures the URL includes the `__10000` suffix to get all albums.

        Parameters
        ----------
        url : str
            The full URL of the series page.

        Returns
        -------
        Serie
            The parsed series data.
        """
        if "__10000" not in url:
            if url.endswith(".html"):
                url = url.replace(".html", "__10000.html")
            else:
                url += "__10000"
        return await self.scrape(url)
