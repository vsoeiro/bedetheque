"""
HTML extraction utilities for bedetheque parsers.

This module provides reusable functions for extracting common data patterns
from HTML content, reducing code duplication across parsers.
"""
import re
from typing import Optional
from bs4 import BeautifulSoup, Tag


def extract_id_from_url(url: str, entity_type: str) -> int:
    """
    Extract entity ID from bedetheque URL pattern.

    Parameters
    ----------
    url : str
        The URL containing the entity ID.
    entity_type : str
        The entity type prefix (e.g., "auteur", "serie", "revue").

    Returns
    -------
    int
        The extracted entity ID.

    Raises
    ------
    ValueError
        If the ID cannot be extracted from the URL.

    Examples
    --------
    >>> extract_id_from_url("https://bedetheque.com/auteur-123-Name.html", "auteur")
    123
    >>> extract_id_from_url("https://bedetheque.com/serie-456-Title.html", "serie")
    456
    """
    match = re.search(rf"{entity_type}-(\d+)-", url)
    if match:
        return int(match.group(1))
    raise ValueError(f"Could not extract {entity_type} ID from {url}")


def extract_canonical_url(soup: BeautifulSoup) -> Optional[str]:
    """
    Extract canonical URL from HTML meta tags.

    Checks both <link rel="canonical"> and <meta property="og:url">.

    Parameters
    ----------
    soup : BeautifulSoup
        Parsed HTML content.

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


def extract_og_image(soup: BeautifulSoup) -> Optional[str]:
    """
    Extract OpenGraph image URL from meta tags.

    Parameters
    ----------
    soup : BeautifulSoup
        Parsed HTML content.

    Returns
    -------
    str or None
        The og:image URL if found, None otherwise.
    """
    og_img = soup.find("meta", property="og:image")
    if og_img and og_img.get("content"):
        return og_img["content"]
    return None


def extract_labeled_fields(
    element: Tag | BeautifulSoup,
    selector: str = "ul.infos li"
) -> dict[str, str]:
    """
    Extract key-value pairs from labeled list items.

    Parses elements with a <label> followed by text content,
    commonly used in bedetheque info sections.

    Parameters
    ----------
    element : Tag or BeautifulSoup
        The HTML element to search within.
    selector : str, optional
        CSS selector for the list items, by default "ul.infos li".

    Returns
    -------
    dict[str, str]
        Dictionary mapping field labels to their values.

    Examples
    --------
    For HTML like:
        <ul class="infos">
            <li><label>Editeur :</label> Dargaud</li>
        </ul>
    
    Returns: {"Editeur": "Dargaud"}
    """
    infos = {}
    info_list = element.select(selector)
    for li in info_list:
        label = li.find("label")
        if label:
            key = label.get_text(strip=True).replace(" :", "").replace(":", "")
            value = li.get_text(strip=True).replace(label.get_text(strip=True), "").strip()
            if key and value:
                infos[key] = value
    return infos


def parse_dates(raw_date: Optional[str]) -> tuple[Optional[str], Optional[str]]:
    """
    Parse creation and modification dates from raw string.

    Handles format: "DD/MM/YYYY (modifié le DD/MM/YYYY HH:MM)"

    Parameters
    ----------
    raw_date : str or None
        Raw date string from HTML.

    Returns
    -------
    tuple[str | None, str | None]
        Tuple of (created_date, modified_date). Date-only format for modifie_le.

    Examples
    --------
    >>> parse_dates("01/01/2020 (modifié le 15/06/2021 14:30)")
    ("01/01/2020", "15/06/2021")
    >>> parse_dates("01/01/2020")
    ("01/01/2020", None)
    """
    if not raw_date:
        return None, None

    cree_le, modifie_le = raw_date, None
    if "(modifié le " in raw_date:
        parts = raw_date.split("(modifié le ")
        cree_le = parts[0].strip()
        modifie_le_raw = parts[1].replace(")", "").strip()
        # Remove time portion
        modifie_le = modifie_le_raw.split(" ")[0]

    return cree_le, modifie_le
