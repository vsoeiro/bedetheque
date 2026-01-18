import re
from bs4 import BeautifulSoup, Tag
from bedetheque.models import Album, Auteur
from .base import BaseParser

class AlbumParser(BaseParser[Album]):
    """
    Parser for individual album blocks within a series page on bedetheque.com.
    """

    def parse(self, html: str) -> Album:
        """
        Parse raw HTML of a single album block.
        """
        soup = BeautifulSoup(html, "lxml")
        # If the input is a full page, this might not work as expected, 
        # but usually we'll call parse_element instead.
        element = soup.find("li", class_=lambda x: x and "album" in x) or soup.body
        return self.parse_element(element, 0) # identifiant_serie=0 as default

    def parse_element(self, element: Tag, identifiant_serie: int) -> Album:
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
        Album
            The parsed album data.
        """
        identifiant = self._extract_id(element)
        titre, numero = self._extract_titre_numero(element)
        
        infos = self._extract_infos_dict(element)
        
        scenario = self._extract_authors(element, "Scénario")
        dessin = self._extract_authors(element, "Dessin")
        couleurs = self._extract_authors(element, "Couleurs")
        lettrage = self._extract_authors(element, "Lettrage")

        # Extract dates
        cree_le_raw = infos.get("Créé le")
        cree_le, modifie_le = self._extract_dates(cree_le_raw)

        # Extraction of albums composing an integral
        albums_composants = self._extract_albums_composants(element)

        # EO Status
        eo = self._extract_eo(element)
        
        # Clean and filter autres_infos
        autres_infos = [v for k, v in infos.items() if k not in ["Identifiant", "Scénario", "Dessin", "Couleurs", "Lettrage", "Dépot légal", "Achev. impr.", "Estimation", "Editeur", "Format", "ISBN", "Planches", "Poids", "Créé le", "Modifié le"] and v and v.strip()]
        if eo:
            autres_infos.insert(0, "Edition originale")

        # Create Album object
        return Album(
            identifiant=identifiant,
            identifiant_serie=identifiant_serie,
            titre=titre,
            numero=numero,
            scenario=scenario,
            dessin=dessin,
            couleurs=couleurs,
            lettrage=lettrage,
            depot_legal=infos.get("Dépot légal"),
            achev_impr=infos.get("Achev. impr."),
            estimation=infos.get("Estimation"),
            editeur=infos.get("Editeur"),
            format=infos.get("Format"),
            isbn=infos.get("ISBN"),
            planches=int(infos.get("Planches")) if infos.get("Planches") and infos.get("Planches").isdigit() else None,
            poids=infos.get("Poids"),
            autres_infos=autres_infos,
            info_edition=infos.get("Info édition"),
            cree_le=cree_le,
            modifie_le=modifie_le,
            collection=infos.get("Collection"),
            couverture=self._extract_couverture(element),
            albums_composants=albums_composants,
        )

    def _extract_id(self, element: Tag) -> int:
        anchor = element.find("a", attrs={"name": True})
        if anchor:
            return int(anchor["name"])
        
        # Try finding in text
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
        # Handle cases like "1. Title" or "INT01 . Cycle 1" or "INT . Title"
        # Regex to capture potential INT prefix
        match = re.match(r"(INT\d*|\d+)\s*\.\s*(.*)", full_text, re.S)
        if match:
            numero = match.group(1).strip()
            titre = re.sub(r"\s+", " ", match.group(2)).strip()
            return titre, numero
        
        # Fallback cleaning
        cleaned_text = re.sub(r"\s+", " ", full_text).strip()
        return cleaned_text, None

    def _extract_dates(self, raw_date: str | None) -> tuple[str | None, str | None]:
        if not raw_date:
            return None, None
        
        # Example: "31/05/2001(modifié le 20/04/2020 14:21)"
        cree_le, modifie_le = raw_date, None
        if "(modifié le " in raw_date:
            parts = raw_date.split("(modifié le ")
            cree_le = parts[0].strip()
            modifie_le = parts[1].replace(")", "").strip()
        
        return cree_le, modifie_le

    def _extract_eo(self, element: Tag) -> bool:
        # Check for icon-eo
        if element.select_one(".icon-eo"):
            return True
        # Check for RechEO=1 in links (common in collection links for EO)
        for a in element.find_all("a", href=re.compile("RechEO=1")):
            return True
        return False

    def _extract_albums_composants(self, element: Tag) -> list[int] | None:
        # Preferred method: look for links with images of class 'integrale'
        ids = []
        for img in element.select("img.integrale"):
            a = img.find_parent("a")
            if a:
                href = a.get("href", "")
                match = re.search(r"-(\d+)\.html$", href)
                if match:
                    ids.append(int(match.group(1)))
        
        if ids:
            return list(dict.fromkeys(ids)) # Remove duplicates while preserving order
            
        # Fallback: search for text "Albums composant l'intégrale"
        # Using a more flexible regex for potential encoding/whitespace issues
        target_li = None
        for li in element.find_all(["li", "div"]):
            if re.search(r"Albums composant l'.*nt.grale", li.get_text(), re.I):
                target_li = li
                break

        if target_li:
            for a in target_li.find_all("a"):
                href = a.get("href", "")
                match = re.search(r"-(\d+)\.html$", href)
                if match and int(match.group(1)) not in ids:
                    ids.append(int(match.group(1)))
        
        return ids if ids else None

    def _extract_infos_dict(self, element: Tag) -> dict[str, str]:
        infos = {}
        info_list = element.select("ul.infos li")
        for li in info_list:
            label = li.find("label")
            if label:
                key = label.get_text(strip=True).replace(" :", "").replace(":", "")
                # Get text after label
                value = li.get_text(strip=True).replace(label.get_text(strip=True), "").strip()
                infos[key] = value
        return infos

    def _extract_authors(self, element: Tag, role: str) -> list[Auteur] | None:
        authors = []
        author_li = None
        for li in element.select("ul.infos li"):
            label = li.find("label")
            if label and role in label.get_text():
                author_li = li
                break
        
        if not author_li:
            return None
        
        for author_link in author_li.find_all("a"):
            href = author_link.get("href", "")
            match = re.search(r"auteur-(\d+)-", href)
            if match:
                identifiant = int(match.group(1))
                full_name = author_link.get_text(strip=True)
                # Split Name, Prenom if possible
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
        
        return authors if authors else None

    def _extract_couverture(self, element: Tag) -> str | None:
        img = element.select_one(".couv img")
        if img:
            return img.get("src")
        return None
