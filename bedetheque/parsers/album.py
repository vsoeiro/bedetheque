import re
from bs4 import BeautifulSoup, Tag
from typing import Dict, List, Tuple

from bedetheque.models.serie import Album
from bedetheque.models.auteur import Auteur
from .base import BaseParser


class AlbumParser(BaseParser[Album]):
    """
    Parser for individual album blocks within a series page on bedetheque.com.
    
    Returns Album (SQLAlchemy) and a dict of authors by role for separate persistence.
    """

    def parse(self, html: str) -> Tuple[Album, Dict[str, List[Auteur]]]:
        """
        Parse raw HTML of a single album block.
        
        Returns
        -------
        Tuple[Album, Dict[str, List[Auteur]]]
            The album and a dictionary of authors by role.
        """
        soup = BeautifulSoup(html, "lxml")
        element = soup.find("li", class_=lambda x: x and "album" in x) or soup.body
        return self.parse_element(element, 0)

    def parse_element(self, element: Tag, identifiant_serie: int) -> Tuple[Album, Dict[str, List[Auteur]]]:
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
        Tuple[Album, Dict[str, List[Auteur]]]
            The album and a dictionary of authors by role (scenario, dessin, couleurs, lettrage).
        """
        identifiant = self._extract_id(element)
        titre, numero = self._extract_titre_numero(element)
        
        infos = self._extract_infos_dict(element)
        
        # Extract authors by role (to be saved separately via AlbumAuteur)
        auteurs_by_role = {
            "scenario": self._extract_authors(element, "Scénario") or [],
            "dessin": self._extract_authors(element, "Dessin") or [],
            "couleurs": self._extract_authors(element, "Couleurs") or [],
            "lettrage": self._extract_authors(element, "Lettrage") or [],
        }

        # Extract dates
        cree_le_raw = infos.get("Créé le")
        cree_le, modifie_le = self._extract_dates(cree_le_raw)

        # EO Status
        eo = self._extract_eo(element)
        
        # Clean and filter autres_infos
        exclude_keys = ["Identifiant", "Scénario", "Dessin", "Couleurs", "Lettrage", 
                        "Dépot légal", "Achev. impr.", "Estimation", "Editeur", 
                        "Format", "ISBN", "Planches", "Poids", "Créé le", "Modifié le"]
        autres_infos = [v for k, v in infos.items() if k not in exclude_keys and v and v.strip()]
        if eo:
            autres_infos.insert(0, "Edition originale")

        # Create SQLAlchemy Album (without author fields)
        album = Album(
            identifiant=identifiant,
            identifiant_serie=identifiant_serie,
            titre=titre,
            numero=numero,
            depot_legal=infos.get("Dépot légal"),
            achev_impr=infos.get("Achev. impr."),
            estimation=infos.get("Estimation"),
            editeur=infos.get("Editeur"),
            format=infos.get("Format"),
            isbn=infos.get("ISBN"),
            planches=int(infos.get("Planches")) if infos.get("Planches") and infos.get("Planches").isdigit() else None,
            poids=infos.get("Poids"),
            autres_infos=autres_infos if autres_infos else None,
            info_edition=infos.get("Info édition"),
            cree_le=cree_le,
            modifie_le=modifie_le,
            collection=infos.get("Collection"),
            couverture=self._extract_couverture(element),
        )

        return album, auteurs_by_role

    def _extract_id(self, element: Tag) -> int:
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
        titre_link = element.select_one(".album-main h3 a.titre span[itemprop='name']")
        if not titre_link:
            titre_link = element.select_one("h3")
            
        full_text = titre_link.get_text(strip=True)
        match = re.match(r"(INT\d*|\d+)\s*\.\s*(.*)", full_text, re.S)
        if match:
            numero = match.group(1).strip()
            titre = re.sub(r"\s+", " ", match.group(2)).strip()
            return titre, numero
        
        cleaned_text = re.sub(r"\s+", " ", full_text).strip()
        return cleaned_text, None

    def _extract_dates(self, raw_date: str | None) -> tuple[str | None, str | None]:
        if not raw_date:
            return None, None
        
        cree_le, modifie_le = raw_date, None
        if "(modifié le " in raw_date:
            parts = raw_date.split("(modifié le ")
            cree_le = parts[0].strip()
            modifie_le = parts[1].replace(")", "").strip()
        
        return cree_le, modifie_le

    def _extract_eo(self, element: Tag) -> bool:
        if element.select_one(".icon-eo"):
            return True
        for a in element.find_all("a", href=re.compile("RechEO=1")):
            return True
        return False

    def _extract_infos_dict(self, element: Tag) -> dict[str, str]:
        infos = {}
        info_list = element.select("ul.infos li")
        for li in info_list:
            label = li.find("label")
            if label:
                key = label.get_text(strip=True).replace(" :", "").replace(":", "")
                value = li.get_text(strip=True).replace(label.get_text(strip=True), "").strip()
                infos[key] = value
        return infos

    def _extract_authors(self, element: Tag, role: str) -> List[Auteur]:
        """Extract authors for a given role, returning SQLAlchemy Auteur objects."""
        authors = []
        author_li = None
        for li in element.select("ul.infos li"):
            label = li.find("label")
            if label and role in label.get_text():
                author_li = li
                break
        
        if not author_li:
            return authors
        
        for author_link in author_li.find_all("a"):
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
                
                authors.append(Auteur(
                    identifiant=identifiant,
                    nom=nom,
                    prenom=prenom,
                    url=href if href.startswith("http") else f"https://www.bedetheque.com{href}"
                ))
        
        return authors

    def _extract_couverture(self, element: Tag) -> str | None:
        img = element.select_one(".couv img")
        if img:
            return img.get("src")
        return None
