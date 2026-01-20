import logging

from bedetheque.http import BedethequeSession
from bedetheque.models.serie import Serie
from bedetheque.parsers.serie import SerieParser, ParsedSerieData
from bedetheque.db.repositories.serie import SerieRepository

from .base import BaseScraper

logger = logging.getLogger(__name__)


class SerieScraper(BaseScraper[ParsedSerieData]):
    """
    Scraper for series pages on bedetheque.com.
    
    Scrapes series with all albums and their authors, persisting to database.
    """

    BASE_URL = "https://www.bedetheque.com"

    def __init__(self, session: BedethequeSession, repo: SerieRepository | None = None):
        super().__init__(session, SerieParser())
        self._repo = repo

    async def get_by_id(self, id: int) -> Serie:
        """
        Fetch series by ID.

        Parameters
        ----------
        id : int
            The unique identifier of the series.

        Returns
        -------
        Serie
            The fetched and optionally persisted series.
        """
        url = f"{self.BASE_URL}/serie-{id}-BD-.html"
        return await self.get_by_url(url)

    async def get_by_url(self, url: str) -> Serie:
        """
        Scrape a series and its albums, including paginated albums.

        Parameters
        ----------
        url : str
            The full URL to the series page.

        Returns
        -------
        Serie
            The fetched and optionally persisted series with all albums.
        """
        logger.info(f"Scraping series from URL: {url}")
        
        # 1. Scrape main page
        html = await self._session.fetch_page(url)
        parsed_data = self._parser.parse(html)
        parsed_data.serie.url = url
        
        # 2. Handle paginated albums if necessary (__10000 suffix)
        if self._has_more_albums(html):
            base_url = url.split(".html")[0]
            paginated_url = f"{base_url}__10000.html"
            logger.info(f"Fetching additional albums from: {paginated_url}")
            
            try:
                paginated_html = await self._session.fetch_page(paginated_url)
                full_parsed = self._parser.parse(paginated_html)
                parsed_data.albums = full_parsed.albums
            except Exception as e:
                logger.error(f"Error fetching paginated albums: {e}")

        # 3. Save to repository if provided
        if self._repo:
            serie = await self._repo.save_with_albums(parsed_data)
            logger.info(f"Saved serie '{serie.titre}' with {len(parsed_data.albums)} albums")
            return serie

        return parsed_data.serie

    def _has_more_albums(self, html: str) -> bool:
        """
        Check if the series has more than 50 albums (triggers pagination).

        Parameters
        ----------
        html : str
            The HTML content of the series page.

        Returns
        -------
        bool
            True if pagination is needed, False otherwise.
        """
        return "__10000.html" in html or "Voir tout" in html
