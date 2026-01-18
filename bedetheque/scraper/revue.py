import asyncio
import logging
from bs4 import BeautifulSoup

from typing import List
from bedetheque.http import BedethequeSession
from bedetheque.models.revue import Revue, RevueNumero, RevueListItem
from bedetheque.parsers.revue import RevueParser, RevueNumeroParser, RevueListParser
from bedetheque.db.database import Database
from bedetheque.db.repositories.revue import RevueRepository, RevueNumeroRepository
from .base import BaseScraper

logger = logging.getLogger(__name__)


class RevueScraper(BaseScraper[Revue]):
    """
    Scraper for Bedetheque revues.
    
    Coordinates parsing and scraping of revues and their individual issues,
    handling pagination.
    """

    def __init__(self, session: BedethequeSession, db: Database):
        super().__init__(session, RevueParser())
        self.db = db
        self.numero_parser = RevueNumeroParser()
        self.revue_repo = RevueRepository(db)
        self.numero_repo = RevueNumeroRepository(db)
        self.list_parser = RevueListParser()

    async def get_by_id(self, id: int) -> Revue:
        """Fetch revue by its ID (not supported for revues)."""
        raise NotImplementedError("Revue scraper does not support get_by_id, use scrape(url) or get_by_url(url)")

    async def list_by_letter(self, letter: str) -> List[RevueListItem]:
        """
        Fetch all revues starting with a specific letter.

        Parameters
        ----------
        letter : str
            The letter to filter revues by (A-Z, 0-9).

        Returns
        -------
        List[RevueListItem]
            List of revues matching the letter.
        """
        letter = letter.upper()
        url = f"https://www.bedetheque.com/liste_revues_{letter}.html"
        html = await self._session.fetch_page(url)
        return self.list_parser.parse(html)

    async def scrape(self, url: str) -> Revue:
        """
        Scrape a revue and all its issues.

        Parameters
        ----------
        url : str
            The URL of the revue page.

        Returns
        -------
        Revue
            The scraped revue data.
        """
        logger.info(f"Scraping revue: {url}")
        
        # 1. Scrape first page
        html = await self._session.fetch_page(url)
        revue = self._parser.parse(html)
        revue.url = url
        
        # Extract slug from URL (e.g., revue-Metal-Hurlant)
        slug = url.split("/")[-1].replace(".html", "").split("__")[0]
        
        # 2. Extract issues from first page
        soup = BeautifulSoup(html, "lxml")
        numeros = self._extract_numeros_from_soup(soup, slug)
        
        # 3. Handle pagination
        # Pattern: __1.html, __2.html, etc.
        # We can find the pagination links or just check if they exist until we hit a 404 or empty page
        page = 1
        while True:
            # Check if there's a next page link in the DOM
            # (Based on research: div.pagination a)
            pagination = soup.select_one("div.pagination")
            if not pagination:
                break
                
            next_page_link = pagination.find("a", string=str(page + 1))
            if not next_page_link:
                break
            
            page += 1
            # Build URL: base_name__index.html
            # Example: revue-Ames-Vaillantes.html -> revue-Ames-Vaillantes__1.html
            next_url = url.replace(".html", f"__{page-1}.html")
            
            logger.info(f"Scraping revue page {page}: {next_url}")
            try:
                next_html = await self._session.fetch_page(next_url)
                soup = BeautifulSoup(next_html, "lxml")
                next_numeros = self._extract_numeros_from_soup(soup, slug)
                if not next_numeros:
                    break
                numeros.extend(next_numeros)
            except Exception as e:
                logger.error(f"Error scraping page {page}: {e}")
                break

        # 4. Save to database
        self.revue_repo.save(revue)
        for numero in numeros:
            self.numero_repo.save(numero)
            
        return revue

    def _extract_numeros_from_soup(self, soup: BeautifulSoup, revue_slug: str) -> list[RevueNumero]:
        """
        Extract all issue blocks from a parsed HTML page.
        """
        numeros = []
        # Issues have a div.revue-main
        elements = soup.select("div.revue-main")
        for element in elements:
            try:
                # The ID is usually in an anchor inside the parent LI or before the div
                # but parse_element's _extract_id handles finding it in the element or nearby
                numero = self.numero_parser.parse_element(element, revue_slug)
                numeros.append(numero)
            except Exception as e:
                logger.error(f"Error parsing revue issue: {e}")
        return numeros
