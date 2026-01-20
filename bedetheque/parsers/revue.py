import re
from typing import List
from bs4 import BeautifulSoup, Tag
from bedetheque.models.revue import Revue, RevueNumero, RevueListItem
from .base import BaseParser


class RevueParser(BaseParser[Revue]):
    """
    Parser for Revue metadata and list of issues.
    """

    def parse(self, html: str) -> Revue:
        """Parse raw HTML of a revue page.

        Parameters
        ----------
        html : str
            The raw HTML content of the revue page.

        Returns
        -------
        Revue
            The parsed revue entity.
        """
        soup = BeautifulSoup(html, "lxml")
        
        # Extract title from title tag or header
        title_tag = soup.find("title")
        titre = title_tag.get_text(strip=True) if title_tag else ""
        
        # Try to find number of issues in the page text if not in a specific tag
        nb_numeros = 0
        match_nb = re.search(r"(\d+) numéros?", soup.get_text(), re.I)
        if match_nb:
            nb_numeros = int(match_nb.group(1))
            
        infos = self._extract_first_issue_infos(soup)
        
        return Revue(
            titre=titre,
            editeur=infos.get("Editeur"),
            periodicite=infos.get("Périodicité"),
            url="",
        )

    def _extract_first_issue_infos(self, soup: BeautifulSoup) -> dict[str, str]:
        """Extract info fields from the first issue on the page.

        Returns
        -------
        dict[str, str]
            Dictionary of field names to values.
        """
        infos = {}
        first_issue = soup.select_one("ul.infos")
        if first_issue:
            for li in first_issue.select("li"):
                label = li.find("label")
                if label:
                    key = label.get_text(strip=True).replace(" :", "").replace(":", "")
                    value = li.get_text(strip=True).replace(label.get_text(strip=True), "").strip()
                    infos[key] = value
        return infos


class RevueListParser(BaseParser[List[RevueListItem]]):
    """
    Parser for revue listing pages (e.g., liste_revues_A.html).
    """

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

        # Find all revue links in the list
        for link in soup.find_all("a"):
            href = link.get("href", "")
            if "/revue-" in href:
                parent = link.parent
                text = parent.get_text() if parent else link.get_text()
                
                match = re.search(r"(\d+) num.ros?", text, re.I)
                nb_numeros = int(match.group(1)) if match else 0
                
                revues.append(RevueListItem(
                    titre=link.get_text(strip=True),
                    url=href if href.startswith("http") else f"https://www.bedetheque.com{href}",
                    nb_numeros=nb_numeros
                ))
        
        return revues


class RevueNumeroParser(BaseParser[RevueNumero]):
    """
    Parser for individual revue issues.
    """

    def parse(self, html: str) -> RevueNumero:
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main") or soup.body
        return self.parse_element(element, "")

    def parse_element(self, element: Tag, identifiant_revue: str) -> RevueNumero:
        """Parse a BeautifulSoup Tag representing a revue issue.

        Parameters
        ----------
        element : Tag
            The BeautifulSoup Tag of the issue.
        identifiant_revue : str
            The URL of the parent revue.

        Returns
        -------
        RevueNumero
            The parsed revue issue entity.
        """
        identifiant = self._extract_id(element)
        titre, numero = self._extract_titre_numero(element)
        infos = self._extract_infos_dict(element)
        
        # Extract dates
        cree_le = infos.get("Créée le") or infos.get("Créé le")
        modifie_le = infos.get("Modifiée le") or infos.get("Modifié le")

        return RevueNumero(
            identifiant=identifiant,
            identifiant_revue=identifiant_revue,
            titre=titre,
            numero=numero,
            parution=infos.get("Parution"),
            editeur=infos.get("Editeur"),
            periodicite=infos.get("Périodicité"),
            nb_pages=int(infos.get("Nb Pages")) if infos.get("Nb Pages") and infos.get("Nb Pages").isdigit() else None,
            reliure=infos.get("Reliure"),
            prix=infos.get("Prix"),
            estimation=infos.get("Estimation"),
            cree_le=cree_le,
            modifie_le=modifie_le,
            sommaire=infos.get("Sommaire"),
            couverture=self._extract_couverture(element),
            images_supplementaires=self._extract_images_supplementaires(element)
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
        # Format usually "#4804. Numéro 4 année 1948"
        titre_link = element.select_one("h3")
        if not titre_link:
            return "Sans titre", None

        full_text = titre_link.get_text(strip=True)
        match = re.match(r"#?(\d+)\s*\.\s*(.*)", full_text)
        if match:
            return match.group(2).strip(), match.group(1).strip()

        return full_text, None

    def _extract_infos_dict(self, element: Tag) -> dict[str, str]:
        """Extract key-value pairs from the infos list.

        Returns
        -------
        dict[str, str]
            Dictionary of field names to values.
        """
        infos = {}
        info_list = element.select("ul.infos li")
        for li in info_list:
            label = li.find("label")
            if label:
                key = label.get_text(strip=True).replace(" :", "").replace(":", "")
                value = li.get_text(strip=True).replace(label.get_text(strip=True), "").strip()
                infos[key] = value
        return infos

    def _extract_dates(self, raw_date: str | None) -> tuple[str | None, str | None]:
        """Parse creation and modification dates from raw string.

        Returns
        -------
        tuple[str | None, str | None]
            Tuple of (created_date, modified_date).
        """
        if not raw_date:
            return None, None

        cree_le, modifie_le = raw_date, None
        if "(modifié le " in raw_date:
            parts = raw_date.split("(modifié le ")
            cree_le = parts[0].strip()
            modifie_le = parts[1].replace(")", "").strip()

        return cree_le, modifie_le

    def _extract_couverture(self, element: Tag) -> str | None:
        """Extract cover image URL from issue element.

        Returns
        -------
        str or None
            The cover image URL if found, None otherwise.
        """
        # Cover is usually in revue-side or album-main's siblings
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

        Returns
        -------
        list[str]
            List of additional image URLs.
        """
        images = []
        parent = element.parent if element.name == "div" and "revue-main" in element.get("class", []) else element
        verso = parent.select_one("div.revue-verso")
        if verso:
            links = verso.select("a")
            for link in links:
                href = link.get("href")
                if href:
                    images.append(href)
        return images
