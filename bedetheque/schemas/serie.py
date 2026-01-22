"""Pydantic schema for series data."""
from pydantic import BaseModel

from .album import AlbumSchema


class SerieSchema(BaseModel):
    """
    Schema for parsed series data.

    Attributes
    ----------
    identifiant : int
        Unique series identifier.
    titre : str
        Series title.
    genre : str
        Genre classification.
    origine : str
        Country of origin.
    langue : str
        Language.
    statut : str
        Publication status.
    resume : str
        Synopsis/summary.
    couverture : str, optional
        Cover image URL.
    url : str, optional
        Canonical page URL.
    tag_names : list[str]
        Tag labels to be converted to Tag objects.
    albums : list[AlbumSchema]
        Parsed album data.
    """

    identifiant: int
    titre: str
    genre: str = "Inconnu"
    origine: str = "Inconnu"
    langue: str = "Français"
    statut: str = "Inconnu"
    resume: str = ""
    couverture: str | None = None
    url: str | None = None
    tag_names: list[str] = []
    albums: list[AlbumSchema] = []

    model_config = {"frozen": True}
