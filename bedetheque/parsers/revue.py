"""Parsers for revue pages on bedetheque.com."""
import re
from typing import List
from bs4 import BeautifulSoup, Tag

from bedetheque.schemas import RevueSchema, RevueIssueSchema, RevueListItem
from bedetheque.utils import extract_labeled_fields

from .base import BaseParser, SupportsParseElement


class RevueParser(BaseParser[RevueSchema]):
    """Parser for Revue metadata and list of issues."""

    def parse(self, html: str) -> RevueSchema:
        """Parse raw HTML of a revue page.

        Parameters
        ----------
        html : str
            The raw HTML content of the revue page.

        Returns
        -------
        RevueSchema
            The parsed revue data.
        """
        soup = BeautifulSoup(html, "lxml")

        title_tag = soup.find("title")
        titre = title_tag.get_text(strip=True) if title_tag else ""

        infos = self._extract_first_issue_infos(soup)

        return RevueSchema(
            titre=titre,
            editeur=infos.get("Editeur"),
            periodicite=infos.get("Périodicité"),
        )

    def _extract_first_issue_infos(self, soup: BeautifulSoup) -> dict[str, str]:
        """Extract info fields from the first issue on the page.

        Returns
        -------
        dict[str, str]
            Dictionary of field names to values.
        """
        first_issue = soup.select_one("ul.infos")
        if first_issue:
            return extract_labeled_fields(first_issue, "li")
        return {}


class RevueListParser(BaseParser[List[RevueListItem]]):
    """Parser for revue listing pages."""

    def parse(self, html: str) -> List[RevueListItem]:
        """Parse revue listing HTML.

        Parameters
        ----------
        html : str
            The raw HTML content of the listing page.

        Returns
        -------
        List[RevueListItem]
            List of revue items found on the page.
        """
        soup = BeautifulSoup(html, "lxml")
        revues = []

        for link in soup.find_all("a"):
            href = link.get("href", "")
            if "/revue-" in href:
                parent = link.parent
                text = parent.get_text() if parent else link.get_text()

                match = re.search(r"(\d+) num.ros?", text, re.I)
                nb_issues = int(match.group(1)) if match else 0

                revues.append(RevueListItem(
                    titre=link.get_text(strip=True),
                    url=href if href.startswith("http") else f"https://www.bedetheque.com{href}",
                    nb_issues=nb_issues
                ))

        return revues


class RevueIssueParser(BaseParser[RevueIssueSchema], SupportsParseElement[RevueIssueSchema]):
    """Parser for individual revue issues."""

    def parse(self, html: str) -> RevueIssueSchema:
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main") or soup.body
        return self.parse_element(element, "")

    def parse_element(self, element: Tag, parent_id: int | str) -> RevueIssueSchema:
        """Parse a BeautifulSoup Tag representing a revue issue.

        Parameters
        ----------
        element : Tag
            The BeautifulSoup Tag of the issue (div.revue-main).
        parent_id : int or str
            The ID (slug) of the parent revue.

        Returns
        -------
        RevueIssueSchema
            The parsed revue issue data.
        """
        revue_id = str(parent_id)
        identifiant = self._extract_id(element)
        titre, numero = self._extract_titre_numero(element)
        infos = extract_labeled_fields(element)

        cree_le = infos.get("Créée le") or infos.get("Créé le")
        sommaire = self._extract_sommaire(element)
        images = self._extract_images_supplementaires(element)

        nb_pages_str = infos.get("Nb Pages")
        nb_pages = int(nb_pages_str) if nb_pages_str and nb_pages_str.isdigit() else None

        return RevueIssueSchema(
            identifiant=identifiant,
            revue_id=revue_id,
            titre=titre,
            numero=numero,
            parution=infos.get("Parution"),
            editeur=infos.get("Editeur"),
            periodicite=infos.get("Périodicité"),
            nb_pages=nb_pages,
            reliure=infos.get("Reliure"),
            prix=infos.get("Prix"),
            estimation=infos.get("Estimation"),
            cree_le=cree_le,
            sommaire=sommaire,
            couverture=self._extract_couverture(element),
            images_supplementaires=images,
        )

    def _extract_id(self, element: Tag) -> int:
        """Extract issue ID from the element.

        Returns
        -------
        int
            The issue's unique identifier.

        Raises
        ------
        ValueError
            If the issue ID cannot be extracted.
        """
        anchor = element.find("a", attrs={"name": True})
        if not anchor and element.parent:
            anchor = element.parent.find("a", attrs={"name": True}, recursive=False)

        if anchor:
            return int(anchor["name"])

        identifiant_label = element.find("label", string=re.compile("Identifiant", re.I))
        if identifiant_label:
            text = identifiant_label.next_sibling
            if text:
                match = re.search(r"(\d+)", text.get_text())
                if match:
                    return int(match.group(1))

        raise ValueError("Could not extract revue issue ID")

    def _extract_titre_numero(self, element: Tag) -> tuple[str, str | None]:
        """Extract title and number from issue element.

        Returns
        -------
        tuple[str, str | None]
            Tuple of (title, number). Number may be None.
        """
        titre_link = element.select_one("h3")
        if not titre_link:
            return "Sans titre", None

        full_text = titre_link.get_text(strip=True)

        match = re.match(r"#?([^.]+)\.\s*(.*)", full_text)
        if match:
            return match.group(2).strip(), match.group(1).strip()

        return full_text, None

    def _extract_sommaire(self, element: Tag) -> str | None:
        """Extract sommaire (table of contents) from issue element.

        Parameters
        ----------
        element : Tag
            The BeautifulSoup Tag of the issue.

        Returns
        -------
        str or None
            The sommaire text if found, None otherwise.
        """
        autres = element.select_one("div.autres")
        if autres:
            for p in autres.find_all("p"):
                em = p.find("em")
                if em:
                    label_text = em.get_text(strip=True)
                    if "Sommaire" in label_text:
                        full_text = p.get_text(strip=True)
                        sommaire = full_text.replace(label_text, "").strip()
                        return sommaire if sommaire else None

        return None

    def _extract_couverture(self, element: Tag) -> str | None:
        """Extract cover image URL from issue element.

        Returns
        -------
        str or None
            The cover image URL if found, None otherwise.
        """
        parent = element.parent if element.name == "div" and "revue-main" in element.get("class", []) else element
        img_link = parent.select_one("div.couv a.browse-couvertures") or parent.select_one("div.couv a")
        if img_link and img_link.get("href"):
            return img_link.get("href")

        img = parent.select_one("div.couv img")
        if img:
            return img.get("src")
        return None

    def _extract_images_supplementaires(self, element: Tag) -> list[str]:
        """Extract additional image URLs from the verso section.

        Parameters
        ----------
        element : Tag
            The BeautifulSoup Tag of the issue.

        Returns
        -------
        list[str]
            List of additional image URLs.
        """
        images = []

        for sibling in element.previous_siblings:
            if hasattr(sibling, 'get') and sibling.get('class'):
                classes = sibling.get('class', [])
                if 'revue-verso' in classes:
                    links = sibling.select("a")
                    for link in links:
                        href = link.get("href")
                        if href:
                            images.append(href)
                    break

        return images
