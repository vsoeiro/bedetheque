"""Pydantic schema for album data."""
from pydantic import BaseModel

from .auteur import AuteurSchema


class AlbumSchema(BaseModel):
    """
    Schema for parsed album data.

    Attributes
    ----------
    identifiant : int
        Unique album identifier.
    identifiant_serie : int
        Parent series identifier.
    titre : str
        Album title.
    numero : str, optional
        Album number (e.g., "1", "INT01", "HS2").
    depot_legal : str, optional
        Legal deposit date (MM/YYYY).
    achev_impr : str, optional
        Print completion date.
    estimation : str, optional
        Value estimation.
    editeur : str, optional
        Publisher name.
    format : str, optional
        Physical format.
    isbn : str, optional
        ISBN number.
    planches : int, optional
        Number of pages/plates.
    poids : str, optional
        Weight.
    cycle : str, optional
        Story cycle.
    info_edition : str, optional
        Edition information.
    cree_le : str, optional
        Creation date.
    modifie_le : str, optional
        Last modification date.
    collection : str, optional
        Collection name.
    couverture : str, optional
        Cover image URL.
    auteurs_by_role : dict
        Authors grouped by role (scenario, dessin, couleurs, lettrage, couverture).
    info_strings : list[str]
        Additional info like "Edition originale".
    composants_ids : list[int]
        IDs of component albums (for integral albums).
    """

    identifiant: int
    identifiant_serie: int
    titre: str
    numero: str | None = None
    depot_legal: str | None = None
    achev_impr: str | None = None
    estimation: str | None = None
    editeur: str | None = None
    format: str | None = None
    isbn: str | None = None
    planches: int | None = None
    poids: str | None = None
    cycle: str | None = None
    info_edition: str | None = None
    cree_le: str | None = None
    modifie_le: str | None = None
    collection: str | None = None
    couverture: str | None = None
    auteurs_by_role: dict[str, list[AuteurSchema]] = {}
    info_strings: list[str] = []
    composants_ids: list[int] = []

    model_config = {"frozen": True}
