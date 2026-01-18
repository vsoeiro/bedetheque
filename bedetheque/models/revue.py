from pydantic import BaseModel


class Revue(BaseModel):
    """
    Model representing a comic book magazine/revue.
    """
    titre: str
    editeur: str | None = None
    periodicite: str | None = None
    date_debut: str | None = None
    date_fin: str | None = None
    url: str
    nb_numeros: int = 0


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
    identifiant_revue: str  # We use the slug as ID for now since there's no numeric ID for the revue itself
    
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
