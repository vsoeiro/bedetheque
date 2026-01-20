import re
from typing import List, Tuple, Dict
from dataclasses import dataclass
from bs4 import BeautifulSoup

from bedetheque.models.serie import Serie, Album
from bedetheque.models.auteur import Auteur

from .base import BaseParser


@dataclass
class ParsedSerieData:
    """
    Container for parsed series data before database persistence.

    Attributes
    ----------
    serie : Serie
        The parsed series entity.
    tag_names : List[str]
        Raw tag strings to be converted to Tag objects.
    albums : List[Tuple[Album, Dict[str, List[Auteur]], List[str], List[int]]]
        List of tuples containing (album, authors_by_role, info_names, composant_ids).
    """

    serie: Serie
    tag_names: List[str]
    albums: List[Tuple[Album, Dict[str, List[Auteur]], List[str], List[int]]]


class SerieParser(BaseParser[ParsedSerieData]):
    """
    Parser for series pages on bedetheque.com.

    Extracts series information from HTML content including
    title, genre, status, tags, and cover image.
    
    Returns ParsedSerieData containing the Serie entity and associated data
    that needs to be persisted separately (tags, albums with authors).
    """

    def parse(self, html: str) -> ParsedSerieData:
        """
        Parse series HTML page and return parsed data.

        Parameters
        ----------
        html : str
            The raw HTML content of the series page.

        Returns
        -------
        ParsedSerieData
            Container with Serie, raw tag names, and albums with authors.
        """
        soup = BeautifulSoup(html, "lxml")

        identifiant = self._extract_id(soup)
        titre = self._extract_titre(soup)
        genre = self._extract_field(soup, "Genre")
        origine = self._extract_field(soup, "Origine")
        langue = self._extract_field(soup, "Langue")
        statut = self._extract_statut(soup)
        tag_names = self._extract_tags(soup)  # Keep as strings
        resume = self._extract_resume(soup)
        couverture = self._extract_couverture(soup)
        url = self._extract_url(soup)

        # Parse albums with their authors
        from .album import AlbumParser
        album_parser = AlbumParser()
        albums_data = []
        album_list_ul = soup.select_one("ul.liste-albums")
        
        if album_list_ul:
            album_elements = album_list_ul.find_all("li", recursive=False)
            for el in album_elements:
                try:
                    album, auteurs_by_role, info_names, composants_ids = album_parser.parse_element(el, identifiant)
                    albums_data.append((album, auteurs_by_role, info_names, composants_ids))
                except Exception:
                    continue

        # Create Serie without albums (will be added via relationship after save)
        serie = Serie(
            identifiant=identifiant,
            titre=titre,
            genre=genre or "Inconnu",
            origine=origine or "Inconnu",
            langue=langue or "Français",
            statut=statut or "Inconnu",
            resume=resume or "",
            couverture=couverture,
            url=url,
        )

        return ParsedSerieData(
            serie=serie,
            tag_names=tag_names,
            albums=albums_data,
        )

    def _extract_id(self, soup: BeautifulSoup) -> int:
        """Extract series ID from page meta tags.

        Returns
        -------
        int
            The series unique identifier.

        Raises
        ------
        ValueError
            If the series ID cannot be extracted.
        """
        og_url = soup.find("meta", property="og:url")
        if og_url and og_url.get("content"):
            match = re.search(r"serie-(\d+)-", og_url["content"])
            if match:
                return int(match.group(1))

        canonical = soup.find("link", rel="canonical")
        if canonical and canonical.get("href"):
            match = re.search(r"serie-(\d+)-", canonical["href"])
            if match:
                return int(match.group(1))

        raise ValueError("Could not extract series ID from page")

    def _extract_titre(self, soup: BeautifulSoup) -> str:
        """Extract series title from page.

        Returns
        -------
        str
            The series title.

        Raises
        ------
        ValueError
            If the title cannot be extracted.
        """
        title = soup.find("title")
        if title:
            text = title.get_text()
            return text.split(" - ")[0].strip()

        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            text = og_title["content"].strip()
            return text.split(" - ")[0].strip()

        h1 = soup.find("h1")
        if h1:
            return h1.get_text(strip=True)

        raise ValueError("Could not extract series title from page")

    def _extract_field(self, soup: BeautifulSoup, field_name: str) -> str | None:
        """Extract a named field value from the page.

        Parameters
        ----------
        field_name : str
            The field label to search for (e.g., "Genre", "Origine").

        Returns
        -------
        str or None
            The field value if found, None otherwise.
        """
        for li in soup.find_all("li"):
            text = li.get_text()
            if text.startswith(f"{field_name} :") or text.startswith(f"{field_name}:"):
                return text.split(":", 1)[1].strip()

        label = soup.find(string=re.compile(f"^{field_name}\\s*:", re.IGNORECASE))
        if label:
            parent = label.parent
            if parent:
                return parent.get_text().split(":", 1)[1].strip()

        return None

    def _extract_statut(self, soup: BeautifulSoup) -> str | None:
        """Extract series publication status.

        Returns
        -------
        str or None
            The publication status if found, None otherwise.
        """
        text = soup.get_text()
        if "Série finie" in text:
            return "Série finie"
        if "En cours" in text:
            return "En cours"

        return self._extract_field(soup, "Parution")

    def _extract_tags(self, soup: BeautifulSoup) -> List[str]:
        """Extract tag names from series page links.

        Returns
        -------
        List[str]
            List of tag names found on the page.
        """
        tags = []
        for link in soup.find_all("a"):
            href = link.get("href", "")
            if "RechMotCle=" in href:
                tag = link.get_text(strip=True)
                if tag and tag not in tags:
                    tags.append(tag)
        return tags

    def _extract_resume(self, soup: BeautifulSoup) -> str | None:
        """Extract series summary/synopsis.

        Returns
        -------
        str or None
            The series summary if found, None otherwise.
        """
        og_desc = soup.find("meta", property="og:description")
        if og_desc and og_desc.get("content"):
            return og_desc["content"].strip()

        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc and meta_desc.get("content"):
            return meta_desc["content"].strip()

        return None

    def _extract_couverture(self, soup: BeautifulSoup) -> str | None:
        """Extract series cover image URL.

        Returns
        -------
        str or None
            The cover image URL if found, None otherwise.
        """
        og_img = soup.find("meta", property="og:image")
        if og_img and og_img.get("content"):
            return og_img["content"]

        cover = soup.select_one(".couv img, .cover img, img[alt*='couverture']")
        if cover and cover.get("src"):
            return cover["src"]

        return None

    def _extract_url(self, soup: BeautifulSoup) -> str | None:
        """Extract canonical URL for the series page.

        Returns
        -------
        str or None
            The canonical URL if found, None otherwise.
        """
        canonical = soup.find("link", rel="canonical")
        if canonical and canonical.get("href"):
            return canonical["href"]

        og_url = soup.find("meta", property="og:url")
        if og_url and og_url.get("content"):
            return og_url["content"]

        return None
