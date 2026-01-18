import logging
import re
from bs4 import BeautifulSoup

from bedetheque.http import BedethequeSession
from bedetheque.models.serie import Serie
from bedetheque.parsers.serie import SerieParser
from bedetheque.db.repositories.serie import SerieRepository

from .base import BaseScraper

logger = logging.getLogger(__name__)

class SerieScraper(BaseScraper[Serie]):
    """
    Scraper for series pages on bedetheque.com.
    """

    BASE_URL = "https://www.bedetheque.com"

    def __init__(self, session: BedethequeSession, repo: SerieRepository | None = None):
        super().__init__(session, SerieParser())
        self._repo = repo

    async def get_by_id(self, id: int) -> Serie:
        """
        Fetch series by ID.
        """
        url = f"{self.BASE_URL}/serie-{id}-BD-.html"
        return await self.get_by_url(url)

    async def get_by_url(self, url: str) -> Serie:
        """
        Scrape a series and its albums, including paginated albums.
        """
        logger.info(f"Scraping series from URL: {url}")
        
        # 1. Scrape main page
        html = await self._session.fetch_page(url)
        serie = self._parser.parse(html)
        serie.url = url
        
        # 2. Handle paginated albums if necessary (__10000 suffix)
        if self._has_more_albums(html):
            base_url = url.split(".html")[0]
            paginated_url = f"{base_url}__10000.html"
            logger.info(f"Fetching additional albums from: {paginated_url}")
            
            try:
                paginated_html = await self._session.fetch_page(paginated_url)
                # Re-parse but update the albums list
                full_serie = self._parser.parse(paginated_html)
                serie.albums_list = full_serie.albums_list
            except Exception as e:
                logger.error(f"Error fetching paginated albums: {e}")

        # 3. Save to repository if provided
        if self._repo:
            await self._repo.save(serie)

        return serie

    def _has_more_albums(self, html: str) -> bool:
        """
        Check if the series has more than 50 albums (triggers pagination).
        """
        return "__10000.html" in html or "Voir tout" in html
