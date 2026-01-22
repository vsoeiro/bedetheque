"""Pydantic schemas for listing pages."""
from pydantic import BaseModel


class SerieListItem(BaseModel):
    """
    Schema for a series item in a listing page.

    Attributes
    ----------
    identifiant : int
        Unique identifier for the series.
    titre : str
        Series title.
    url : str
        URL to the series page.
    """

    identifiant: int
    titre: str
    url: str

    model_config = {"frozen": True}


class AuteurListItem(BaseModel):
    """
    Schema for an author item in a listing page.

    Attributes
    ----------
    identifiant : int
        Unique identifier for the author.
    nom : str
        Author's name.
    url : str
        URL to the author's page.
    """

    identifiant: int
    nom: str
    url: str

    model_config = {"frozen": True}


class RevueListItem(BaseModel):
    """
    Schema for a revue item in a listing page.

    Attributes
    ----------
    titre : str
        Revue title.
    url : str
        URL to the revue page.
    nb_issues : int
        Number of issues.
    """

    titre: str
    url: str
    nb_issues: int = 0

    model_config = {"frozen": True}
