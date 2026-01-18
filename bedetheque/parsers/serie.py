import re
from bs4 import BeautifulSoup

from bedetheque.models import Serie

from .base import BaseParser


class SerieParser(BaseParser[Serie]):
    """
    Parser for series pages on bedetheque.com.

    Extracts series information from HTML content including
    title, genre, status, tags, and cover image.
    """

    def parse(self, html: str) -> Serie:
        """
        Parse series HTML page and return Serie model.

        Parameters
        ----------
        html : str
            The raw HTML content of the series page.

        Returns
        -------
        Serie
            The parsed series data.
        """
        soup = BeautifulSoup(html, "lxml")

        identifiant = self._extract_id(soup)
        titre = self._extract_titre(soup)
        genre = self._extract_field(soup, "Genre")
        origine = self._extract_field(soup, "Origine")
        langue = self._extract_field(soup, "Langue")
        statut = self._extract_statut(soup)
        tags = self._extract_tags(soup)
        resume = self._extract_resume(soup)
        couverture = self._extract_couverture(soup)
        url = self._extract_url(soup)

        # Extract albums
        from .album import AlbumParser
        album_parser = AlbumParser()
        albums = []
        album_list_ul = soup.select_one("ul.liste-albums")
        
        if album_list_ul:
            album_elements = album_list_ul.find_all("li", recursive=False)
            for el in album_elements:
                try:
                    albums.append(album_parser.parse_element(el, identifiant))
                except Exception:
                    # Skip albums that fail to parse
                    continue

        return Serie(
            identifiant=identifiant,
            titre=titre,
            genre=genre or "Inconnu",
            origine=origine or "Inconnu",
            langue=langue or "Français",
            statut=statut or "Inconnu",
            tags=tags,
            resume=resume or "",
            albums=albums,
            couverture=couverture,
            url=url,
        )

    def _extract_id(self, soup: BeautifulSoup) -> int:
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
        # Try title tag first (more reliable)
        title = soup.find("title")
        if title:
            # Format: "Asgard - BD, informations, cotes"
            text = title.get_text()
            return text.split(" - ")[0].strip()

        # Try og:title
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            text = og_title["content"].strip()
            return text.split(" - ")[0].strip()

        # Try h1
        h1 = soup.find("h1")
        if h1:
            return h1.get_text(strip=True)

        raise ValueError("Could not extract series title from page")

    def _extract_field(self, soup: BeautifulSoup, field_name: str) -> str | None:
        # Look for field in list items or definition lists
        for li in soup.find_all("li"):
            text = li.get_text()
            if text.startswith(f"{field_name} :") or text.startswith(f"{field_name}:"):
                return text.split(":", 1)[1].strip()

        # Try span/label patterns
        label = soup.find(string=re.compile(f"^{field_name}\\s*:", re.IGNORECASE))
        if label:
            parent = label.parent
            if parent:
                return parent.get_text().split(":", 1)[1].strip()

        return None

    def _extract_statut(self, soup: BeautifulSoup) -> str | None:
        # Look for "Série finie" or "En cours"
        text = soup.get_text()
        if "Série finie" in text:
            return "Série finie"
        if "En cours" in text:
            return "En cours"
        
        # Try Parution field
        return self._extract_field(soup, "Parution")

    def _extract_tags(self, soup: BeautifulSoup) -> list[str]:
        tags = []
        
        # Look for keyword links
        for link in soup.find_all("a"):
            href = link.get("href", "")
            if "RechMotCle=" in href:
                tag = link.get_text(strip=True)
                if tag and tag not in tags:
                    tags.append(tag)

        return tags

    def _extract_resume(self, soup: BeautifulSoup) -> str | None:
        # Try og:description
        og_desc = soup.find("meta", property="og:description")
        if og_desc and og_desc.get("content"):
            return og_desc["content"].strip()

        # Try meta description
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc and meta_desc.get("content"):
            return meta_desc["content"].strip()

        return None

    def _extract_couverture(self, soup: BeautifulSoup) -> str | None:
        # Try og:image
        og_img = soup.find("meta", property="og:image")
        if og_img and og_img.get("content"):
            return og_img["content"]

        # Try main cover image
        cover = soup.select_one(".couv img, .cover img, img[alt*='couverture']")
        if cover and cover.get("src"):
            return cover["src"]

        return None

    def _extract_url(self, soup: BeautifulSoup) -> str | None:
        canonical = soup.find("link", rel="canonical")
        if canonical and canonical.get("href"):
            return canonical["href"]

        og_url = soup.find("meta", property="og:url")
        if og_url and og_url.get("content"):
            return og_url["content"]

        return None
