from pydantic import BaseModel


class Auteur(BaseModel):
    identifiant: int
    nom: str
    prenom: str | None = None
    naissance: str | None = None
    pays_naissance: str | None = None

    deces: str | None = None
    nationalite: str | None = None
    biographie: str | None = None
    biographie_abregee: str | None = None
