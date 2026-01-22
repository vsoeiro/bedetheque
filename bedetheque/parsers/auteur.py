"""
Parser for author pages on bedetheque.com.
"""
import re
from bs4 import BeautifulSoup

from bedetheque.models import Auteur
from bedetheque.utils import extract_id_from_url, extract_canonical_url

from .base import BaseParser


class AuteurParser(BaseParser[Auteur]):
    """
    Parser for author pages on bedetheque.com.

    Extracts author information from HTML content including
    name, biography, birth info, and photo URL.
    """

    def parse(self, html: str) -> Auteur:
        """
        Parse author HTML page and return Auteur model.

        Parameters
        ----------
        html : str
            The raw HTML content of the author page.

        Returns
        -------
        Auteur
            The parsed author data.
        """
        soup = BeautifulSoup(html, "lxml")

        # Extract ID from canonical URL
        url = extract_canonical_url(soup)
        if url:
            identifiant = extract_id_from_url(url, "auteur")
        else:
            raise ValueError("Could not extract author ID from page")

        # Extract name from title or header
        nom, prenom = self._extract_name(soup)

        # Extract biography
        biographie = self._extract_biographie(soup)

        # Extract birth year and nationality
        naissance, nationalite = self._extract_birth_info(soup)

        # Extract photo URL
        photo = self._extract_photo(soup)

        return Auteur(
            identifiant=identifiant,
            nom=nom,
            prenom=prenom,
            naissance=naissance,
            nationalite=nationalite,
            biographie=biographie,
            photo=photo,
            url=url,
        )

    def _extract_name(self, soup: BeautifulSoup) -> tuple[str, str | None]:
        """Extract author name from page title or header.

        Returns
        -------
        tuple[str, str | None]
            Tuple of (last_name, first_name). First name may be None.

        Raises
        ------
        ValueError
            If the author name cannot be extracted from the page.
        """
        # Try h1 or title with format "Nom, Prenom"
        title = soup.find("title")
        if title:
            text = title.get_text()
            # Format: "Dorison, Xavier - Bibliographie, BD, photo, biographie"
            match = re.match(r"([^,]+),\s*([^-]+)", text)
            if match:
                return match.group(1).strip(), match.group(2).strip()

        # Fallback: try header
        header = soup.select_one("h1, .auteur-nom")
        if header:
            text = header.get_text()
            if "," in text:
                parts = text.split(",", 1)
                return parts[0].strip(), parts[1].strip()
            return text.strip(), None

        raise ValueError("Could not extract author name from page")

    def _extract_biographie(self, soup: BeautifulSoup) -> str | None:
        """Extract author biography text from the page.

        Returns
        -------
        str or None
            The biography text if found, None otherwise.
        """
        # Look for biography section
        bio_section = soup.select_one(".biographie, [class*='bio']")
        if bio_section:
            return bio_section.get_text(strip=True)

        # Try to find text after "Sa biographie" header
        for header in soup.find_all(["h2", "h3", "h4"]):
            if "biographie" in header.get_text().lower():
                next_elem = header.find_next_sibling()
                if next_elem:
                    return next_elem.get_text(strip=True)

        return None

    def _extract_birth_info(self, soup: BeautifulSoup) -> tuple[str | None, str | None]:
        """Extract birth year and nationality from biography text.

        Returns
        -------
        tuple[str | None, str | None]
            Tuple of (birth_year, nationality). Either or both may be None.
        """
        bio = self._extract_biographie(soup) or ""

        naissance = None
        nationalite = None

        # Match "né(e) en YYYY"
        year_match = re.search(r"n[ée]\s+en\s+(\d{4})", bio, re.IGNORECASE)
        if year_match:
            naissance = year_match.group(1)

        # Match "à Ville" or nationality indicators
        place_match = re.search(r"à\s+([A-Z][a-zéèêëàâäùûüôö]+)", bio)
        if place_match:
            nationalite = place_match.group(1)

        return naissance, nationalite

    def _extract_photo(self, soup: BeautifulSoup) -> str | None:
        """Extract author photo URL from the page.

        Returns
        -------
        str or None
            The photo URL if found, None otherwise.
        """
        photo = soup.select_one(".auteur-photo img, .photo-auteur img, img[alt*='photo']")
        if photo and photo.get("src"):
            return photo["src"]
        return None
