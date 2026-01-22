import re
from bs4 import BeautifulSoup, Tag
from typing import Dict, List, Tuple

from bedetheque.models.serie import Album
from bedetheque.models.auteur import Auteur
from bedetheque.utils import extract_labeled_fields, parse_dates

from .base import BaseParser, SupportsParseElement


class AlbumParser(BaseParser[Album], SupportsParseElement[Tuple[Album, Dict[str, List[Auteur]], List[str], List[int]]]):
    """
    Parser for individual album blocks within a series page on bedetheque.com.
    
    Returns Album (SQLAlchemy), a dict of authors by role, and a list of info strings
    for separate persistence.
    """

    def parse(self, html: str) -> Tuple[Album, Dict[str, List[Auteur]], List[str], List[int]]:
        """
        Parse raw HTML of a single album block.
        
        Returns
        -------
        Tuple[Album, Dict[str, List[Auteur]], List[str], List[int]]
            The album, a dictionary of authors by role, list of info strings,
            and list of component album IDs (for integral albums).
        """
        soup = BeautifulSoup(html, "lxml")
        element = soup.find("li", class_=lambda x: x and "album" in x) or soup.body
        return self.parse_element(element, 0)

    def parse_element(self, element: Tag, identifiant_serie: int) -> Tuple[Album, Dict[str, List[Auteur]], List[str], List[int]]:
        """
        Parse a BeautifulSoup Tag representing an album block.

        Parameters
        ----------
        element : Tag
            The BeautifulSoup Tag of the album (usually an <li>).
        identifiant_serie : int
            The ID of the series this album belongs to.

        Returns
        -------
        Tuple[Album, Dict[str, List[Auteur]], List[str], List[int]]
            The album, a dictionary of authors by role (scenario, dessin, couleurs, lettrage),
            list of info strings (e.g., "Edition originale", "Cette fiche est complète"),
            and list of component album IDs (for integral albums).
        """
        identifiant = self._extract_id(element)
        titre, numero = self._extract_titre_numero(element)
        
        infos = extract_labeled_fields(element)
        
        auteurs_by_role = {
            "scenario": self._extract_authors(element, "Scénario") or [],
            "dessin": self._extract_authors(element, "Dessin") or [],
            "couleurs": self._extract_authors(element, "Couleurs") or [],
            "lettrage": self._extract_authors(element, "Lettrage") or [],
            "couverture": self._extract_authors(element, "Couverture") or [],
        }

        cree_le_raw = infos.get("Créé le")
        cree_le, modifie_le = parse_dates(cree_le_raw)

        info_strings = self._extract_info_strings(element)
        cycle = self._extract_cycle(infos)
        depot_legal = self._clean_depot_legal(infos.get("Dépot légal"))
        composants_ids = self._extract_composants_ids(element)

        album = Album(
            identifiant=identifiant,
            identifiant_serie=identifiant_serie,
            titre=titre,
            numero=numero,
            depot_legal=depot_legal,
            achev_impr=infos.get("Achev. impr."),
            estimation=infos.get("Estimation"),
            editeur=infos.get("Editeur"),
            format=infos.get("Format"),
            isbn=infos.get("ISBN"),
            planches=int(infos.get("Planches")) if infos.get("Planches") and infos.get("Planches").isdigit() else None,
            poids=infos.get("Poids"),
            cycle=cycle,
            info_edition=infos.get("Info édition"),
            cree_le=cree_le,
            modifie_le=modifie_le,
            collection=infos.get("Collection"),
            couverture=self._extract_couverture(element),
        )

        return album, auteurs_by_role, info_strings, composants_ids

    def _extract_id(self, element: Tag) -> int:
        """Extract album ID from the element.

        Returns
        -------
        int
            The album's unique identifier.

        Raises
        ------
        ValueError
            If the album ID cannot be extracted.
        """
        anchor = element.find("a", attrs={"name": True})
        if anchor:
            return int(anchor["name"])

        identifiant_label = element.find("label", string=re.compile("Identifiant", re.I))
        if identifiant_label:
            text = identifiant_label.next_sibling
            if text:
                match = re.search(r"(\d+)", text.get_text())
                if match:
                    return int(match.group(1))

        raise ValueError("Could not extract album ID")

    def _extract_titre_numero(self, element: Tag) -> tuple[str, str | None]:
        """Extract title and number from album element.

        Returns
        -------
        tuple[str, str | None]
            Tuple of (title, number). Number may be None if not found.
        """
        titre_link = element.select_one(".album-main h3 a.titre span[itemprop='name']")
        if not titre_link:
            titre_link = element.select_one("h3")

        full_text = titre_link.get_text(strip=True)
        match = re.match(r"(INT\d*|HS\d*|\d+)\s*\.\s*(.*)", full_text, re.S)
        if match:
            numero = match.group(1).strip()
            titre = re.sub(r"\s+", " ", match.group(2)).strip()
            return titre, numero

        cleaned_text = re.sub(r"\s+", " ", full_text).strip()
        return cleaned_text, None

    def _clean_depot_legal(self, raw: str | None) -> str | None:
        """Clean depot_legal to extract only MM/YYYY format.

        Parameters
        ----------
        raw : str or None
            Raw depot legal string.

        Returns
        -------
        str or None
            Cleaned MM/YYYY format or original if pattern not found.
        """
        if not raw:
            return None
        match = re.match(r"(\d{2}/\d{4})", raw)
        return match.group(1) if match else raw

    def _extract_cycle(self, infos: dict[str, str]) -> str | None:
        """Extract cycle information from infos dictionary.

        Parameters
        ----------
        infos : dict[str, str]
            Dictionary of extracted field values.

        Returns
        -------
        str or None
            The cycle value if found.
        """
        cycle_raw = infos.get("Cycle")
        if cycle_raw:
            return cycle_raw.strip()
        return None

    def _extract_eo(self, element: Tag) -> bool:
        """Check if album is an Edition Originale.

        Returns
        -------
        bool
            True if the album is an Edition Originale, False otherwise.
        """
        if element.select_one(".icon-eo"):
            return True
        for a in element.find_all("a", href=re.compile("RechEO=1")):
            return True
        return False

    def _extract_info_strings(self, element: Tag) -> List[str]:
        """Extract info strings from icons and EO status.

        Returns
        -------
        List[str]
            List of info strings like "Edition originale", "Cette fiche est complète".
        """
        info_strings = []

        if self._extract_eo(element):
            info_strings.append("Edition originale")

        for icon in element.select("i[title], span[title]"):
            title = icon.get("title", "").strip()
            if title and title not in info_strings:
                if title != "Edition originale" or "Edition originale" not in info_strings:
                    info_strings.append(title)

        if element.select_one(".icon-check, .icon-complete"):
            complete_msg = "Cette fiche est complète"
            if complete_msg not in info_strings:
                info_strings.append(complete_msg)
        
        return info_strings

    def _extract_authors(self, element: Tag, role: str) -> List[Auteur]:
        """
        Extract authors for a given role, returning SQLAlchemy Auteur objects.
        
        Issue 4: Handles multiple authors per role. Authors can appear either:
        1. Multiple <a> links within the same <li> element
        2. Consecutive <li> elements where subsequent ones have empty labels
        """
        authors = []
        info_items = element.select("ul.infos li")
        found_role = False
        
        for li in info_items:
            label = li.find("label")
            label_text = label.get_text(strip=True) if label else ""
            
            # Check if this li starts the role section
            if role in label_text:
                found_role = True
            elif found_role and label_text and label_text not in ["", " "]:
                # We've hit a new role, stop collecting authors
                break
            elif not found_role:
                continue
            
            # If we're in the role section, extract all author links
            for author_link in li.find_all("a"):
                href = author_link.get("href", "")
                match = re.search(r"auteur-(\d+)-", href)
                if match:
                    identifiant = int(match.group(1))
                    full_name = author_link.get_text(strip=True)
                    if "," in full_name:
                        parts = full_name.split(",", 1)
                        nom, prenom = parts[0].strip(), parts[1].strip()
                    else:
                        nom, prenom = full_name, None
                    
                    # Avoid duplicates
                    if not any(a.identifiant == identifiant for a in authors):
                        authors.append(Auteur(
                            identifiant=identifiant,
                            nom=nom,
                            prenom=prenom,
                            url=href if href.startswith("http") else f"https://www.bedetheque.com{href}"
                        ))
        
        return authors

    def _extract_couverture(self, element: Tag) -> str | None:
        """Extract album cover image URL.

        Returns
        -------
        str or None
            The cover image URL if found, None otherwise.
        """
        img = element.select_one(".couv img")
        if img:
            return img.get("src")
        return None

    def _extract_composants_ids(self, element: Tag) -> List[int]:
        """
        Extract component album IDs for integral albums.
        
        Integral albums contain a section with text "Albums composant l'intégrale :"
        followed by links to the component albums. The album ID is extracted from
        the href URL pattern like "/BD-...-959.html".
        
        Returns
        -------
        List[int]
            List of component album IDs, empty if not an integral album.
        """
        composants_ids = []
        
        # Look for the "Albums composant l'intégrale :" text
        em_tag = element.find("em", string=re.compile("Albums composant l'intégrale", re.I))
        if not em_tag:
            return composants_ids
        
        # Get the parent paragraph containing the component links
        parent = em_tag.parent
        if not parent:
            return composants_ids
        
        # Find all links that look like album links
        for link in parent.find_all("a", href=True):
            href = link.get("href", "")
            # Album URLs end with "-{id}.html" pattern
            match = re.search(r"-(\d+)\.html$", href)
            if match:
                album_id = int(match.group(1))
                if album_id not in composants_ids:
                    composants_ids.append(album_id)
        
        return composants_ids
