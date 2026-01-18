from pydantic import BaseModel


class Revue(BaseModel):
    """
    Model representing a magazine (revue) from bedetheque.com.
    """
    titre: str
    editeur: str | None = None
    periodicite: str | None = None
    url: str | None = None


class RevueListItem(BaseModel):
    """
    Model representing a revue item in a listing.
    """
    titre: str
    url: str
    nb_numeros: int


class RevueNumero(BaseModel):
    """
    Model representing a single issue of a revue.
    """
    identifiant: int
    identifiant_revue: str  # Slug
    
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
    modifie_le: str | None = None
    
    sommaire: str | None = None
    couverture: str | None = None
    images_supplementaires: list[str] = []
