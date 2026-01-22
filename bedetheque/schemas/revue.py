"""Pydantic schemas for revue data."""
from pydantic import BaseModel


class RevueIssueSchema(BaseModel):
    """
    Schema for parsed revue issue data.

    Attributes
    ----------
    identifiant : int
        Unique issue identifier.
    revue_id : str
        Parent revue slug ID.
    titre : str
        Issue title.
    numero : str, optional
        Issue number.
    parution : str, optional
        Publication date.
    editeur : str, optional
        Publisher.
    periodicite : str, optional
        Publication frequency.
    nb_pages : int, optional
        Page count.
    reliure : str, optional
        Binding type.
    prix : str, optional
        Price.
    estimation : str, optional
        Value estimation.
    cree_le : str, optional
        Creation date.
    sommaire : str, optional
        Table of contents.
    couverture : str, optional
        Cover image URL.
    images_supplementaires : list[str]
        Additional image URLs.
    """

    identifiant: int
    revue_id: str
    titre: str
    numero: str | None = None
    parution: str | None = None
    editeur: str | None = None
    periodicite: str | None = None
    nb_pages: int | None = None
    reliure: str | None = None
    prix: str | None = None
    estimation: str | None = None
    cree_le: str | None = None
    sommaire: str | None = None
    couverture: str | None = None
    images_supplementaires: list[str] = []

    model_config = {"frozen": True}


class RevueSchema(BaseModel):
    """
    Schema for parsed revue data.

    Attributes
    ----------
    id : str
        Revue slug ID.
    titre : str
        Revue title.
    editeur : str, optional
        Publisher.
    periodicite : str, optional
        Publication frequency.
    url : str, optional
        Canonical page URL.
    issues : list[RevueIssueSchema]
        Parsed issues.
    """

    id: str = ""
    titre: str
    editeur: str | None = None
    periodicite: str | None = None
    url: str | None = None
    issues: list[RevueIssueSchema] = []

    model_config = {"frozen": True}
