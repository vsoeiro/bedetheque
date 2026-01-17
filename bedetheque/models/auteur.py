from pydantic import BaseModel


class Auteur(BaseModel):
    identifiant: int
    nom: str
    prenom: str | None = None

    naissance: str | None = None  # Birth year
    nationalite: str | None = None  # Birth country/nationality
    deces: str | None = None

    biographie: str | None = None

    photo: str | None = None
    url: str | None = None
