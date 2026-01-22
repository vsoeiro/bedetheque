"""
Data Transfer Objects (DTOs) for parser output.

These dataclasses serve as containers for parsed data before
database persistence, decoupling parsers from repositories.
"""
from dataclasses import dataclass
from typing import List, Tuple, Dict

from bedetheque.models.serie import Serie, Album
from bedetheque.models.auteur import Auteur


@dataclass
class ParsedSerieData:
    """
    Container for parsed series data before database persistence.

    Parameters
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
