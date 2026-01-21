import logging
import re
from bs4 import BeautifulSoup

from typing import List
from bedetheque.http import BedethequeSession
from bedetheque.models.revue import Revue, RevueIssue, RevueListItem
from bedetheque.parsers.revue import RevueParser, RevueIssueParser, RevueListParser
from bedetheque.db.repositories.revue import RevueRepository, RevueIssueRepository
from .base import BaseScraper

logger = logging.getLogger(__name__)


class RevueScraper(BaseScraper[Revue]):
    """
    Scraper for Bedetheque revues.
    """

    def __init__(self, session: BedethequeSession, repo: RevueRepository | None = None, issue_repo: RevueIssueRepository | None = None):
        super().__init__(session, RevueParser())
        self._repo = repo
        self._issue_repo = issue_repo
        self.issue_parser = RevueIssueParser()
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
            The letter to filter revues by (A-Z).

        Returns
        -------
        List[RevueListItem]
            List of revue items matching the letter.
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
            The full URL to the revue page.

        Returns
        -------
        Revue
            The fetched revue with all issues.
        """
        
        # 1. Scrape first page
        html = await self._session.fetch_page(url)
        revue = self._parser.parse(html)
        revue.url = url
        
        # 2. Extract revue ID from URL or page content
        soup = BeautifulSoup(html, "lxml")
        revue_id = self._extract_revue_id(url, soup)
        revue.id = revue_id
        
        # 3. Extract issues from first page
        issues, all_images_map = self._extract_issues_from_soup(soup, revue_id)
        
        # 4. Handle pagination
        page = 1
        while True:
            pagination = soup.select_one("div.pagination")
            if not pagination:
                break
                
            next_page_link = pagination.find("a", string=str(page + 1))
            if not next_page_link:
                break
            
            page += 1
            next_url = url.replace(".html", f"__{page-1}.html")
            
            logger.info(f"Scraping revue page {page}: {next_url}")
            try:
                next_html = await self._session.fetch_page(next_url)
                soup = BeautifulSoup(next_html, "lxml")
                next_issues, next_images_map = self._extract_issues_from_soup(soup, revue_id)
                if not next_issues:
                    break
                issues.extend(next_issues)
                all_images_map.update(next_images_map)
            except Exception as e:
                logger.error(f"Error scraping page {page}: {e}")
                break

        # 5. Save to repository if provided
        if self._repo:
            revue.issues = issues
            await self._repo.save(revue)
            
            # Save supplementary images
            if all_images_map:
                # Use provided issue_repo or create one from repo's session
                issue_repo = self._issue_repo
                if issue_repo is None:
                    issue_repo = RevueIssueRepository(self._repo._session)
                
                for issue_id, images in all_images_map.items():
                    try:
                        await issue_repo.save_images(issue_id, images)
                    except Exception as e:
                        logger.error(f"Error saving images for issue {issue_id}: {e}")
        elif self._issue_repo:
            # Fallback if only issue_repo is provided
            for issue in issues:
                await self._issue_repo.save(issue)
                if issue.identifiant in all_images_map:
                    try:
                        await self._issue_repo.save_images(issue.identifiant, all_images_map[issue.identifiant])
                    except Exception as e:
                        logger.error(f"Error saving images for issue {issue.identifiant}: {e}")
            
        return revue

    def _extract_issues_from_soup(self, soup: BeautifulSoup, revue_id: str) -> tuple[list[RevueIssue], dict[int, list[str]]]:
        """
        Extract all issue blocks from a parsed HTML page.

        Parameters
        ----------
        soup : BeautifulSoup
            The parsed HTML page.
        revue_id : str
            The revue ID (slug) for association.

        Returns
        -------
        tuple[list[RevueIssue], dict[int, list[str]]]
            Tuple of (list of parsed issues, dict mapping issue ID to image URLs).
        """
        issues = []
        images_map = {}  # issue_id -> list of image urls
        elements = soup.select("div.revue-main")
        for element in elements:
            try:
                issue = self.issue_parser.parse_element(element, revue_id)
                issues.append(issue)
                
                # Extract images for this issue
                images = self.issue_parser._extract_images_supplementaires(element)
                if images:
                    images_map[issue.identifiant] = images
            except Exception as e:
                logger.error(f"Error parsing revue issue: {e}")
        return issues, images_map

    def _extract_revue_id(self, url: str, soup: BeautifulSoup) -> str:
        """
        Extract the revue ID (slug) from URL.
        
        The ID is the URL slug between the domain and .html extension,
        e.g., 'revue-En-Direct-du-Baxter' from
        'https://www.bedetheque.com/revue-En-Direct-du-Baxter.html'.

        Parameters
        ----------
        url : str
            The revue page URL.
        soup : BeautifulSoup
            The parsed HTML page (unused, kept for compatibility).

        Returns
        -------
        str
            The revue slug ID.

        Raises
        ------
        ValueError
            If no slug can be extracted.
        """
        # Extract slug from URL: /revue-Name-Here.html -> revue-Name-Here
        # Handle pagination suffix like __2.html
        match = re.search(r"bedetheque\.com/(.+?)(?:__\d+)?\.html", url)
        if match:
            return match.group(1)
        
        raise ValueError(f"Could not extract revue slug from URL: {url}")

