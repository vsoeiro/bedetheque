"""Pydantic schema for author data."""
from pydantic import BaseModel


class AuteurSchema(BaseModel):
    """
    Schema for parsed author data.

    Attributes
    ----------
    identifiant : int
        Unique identifier from bedetheque.
    nom : str
        Author's last name.
    prenom : str, optional
        Author's first name.
    naissance : str, optional
        Birth year.
    nationalite : str, optional
        Nationality or birthplace.
    biographie : str, optional
        Biography text.
    photo : str, optional
        Photo URL.
    url : str, optional
        Canonical page URL.
    """

    identifiant: int
    nom: str
    prenom: str | None = None
    naissance: str | None = None
    nationalite: str | None = None
    biographie: str | None = None
    photo: str | None = None
    url: str | None = None

    model_config = {"frozen": True}
