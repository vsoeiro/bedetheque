"""Parsers for listing pages on bedetheque.com."""
import re
from typing import List

from bs4 import BeautifulSoup

from bedetheque.schemas import SerieListItem, AuteurListItem
from bedetheque.parsers.base import BaseParser


class SerieListParser(BaseParser[List[SerieListItem]]):
    """
    Parser for series listing pages (e.g., bandes_dessinees_A.html).
    """

    def parse(self, html: str) -> List[SerieListItem]:
        """
        Parse series listing HTML and return a list of series items.

        Parameters
        ----------
        html : str
            The raw HTML content of the listing page.

        Returns
        -------
        List[SerieListItem]
            A list of series with their ID, title, and URL.
        """
        soup = BeautifulSoup(html, "lxml")
        series = []

        # Find the main list container. The structure usually involves a specific class or ID.
        # Based on typical bedetheque pages, look for the list of links.
        # Often inside <ul class="nav-liste"> or similar, but let's look for specific link patterns.
        # Links look like: https://www.bedetheque.com/serie-ID-BD-Title.html

        for link in soup.find_all("a"):
            href = link.get("href", "")
            if "/serie-" in href and "-BD-" in href:
                try:
                    # Extract ID and Title
                    # Format: .../serie-{id}-BD-{slug}.html
                    match = re.search(r"serie-(\d+)-BD-", href)
                    if match:
                        identifiant = int(match.group(1))
                        titre = link.get_text(strip=True)

                        # Skip empty titles or navigation links that match the pattern but aren't items
                        if not titre:
                            continue

                        # Apply URL modification: add __10000 before .html
                        if href.endswith(".html") and "__10000" not in href:
                            url = href.replace(".html", "__10000.html")
                        else:
                            url = href

                        item = SerieListItem(
                            identifiant=identifiant,
                            titre=titre,
                            url=url
                        )
                        series.append(item)
                except (ValueError, IndexError):
                    continue

        return series


class AuteurListParser(BaseParser[List[AuteurListItem]]):
    """
    Parser for author listing pages (e.g., liste_auteurs_BD_A.html).
    """

    def parse(self, html: str) -> List[AuteurListItem]:
        """
        Parse author listing HTML and return a list of author items.

        Parameters
        ----------
        html : str
            The raw HTML content of the listing page.

        Returns
        -------
        List[AuteurListItem]
            A list of authors with their ID, name, and URL.
        """
        soup = BeautifulSoup(html, "lxml")
        auteurs = []

        # Links look like: https://www.bedetheque.com/auteur-ID-BD-Name.html
        for link in soup.find_all("a"):
            href = link.get("href", "")
            if "/auteur-" in href and "-BD-" in href:
                try:
                    match = re.search(r"auteur-(\d+)-BD-", href)
                    if match:
                        identifiant = int(match.group(1))
                        nom = link.get_text(strip=True)

                        if not nom:
                            continue

                        item = AuteurListItem(
                            identifiant=identifiant,
                            nom=nom,
                            url=href
                        )
                        auteurs.append(item)
                except (ValueError, IndexError):
                    continue

        return auteurs
