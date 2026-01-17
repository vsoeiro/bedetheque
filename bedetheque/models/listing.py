from pydantic import BaseModel


class SerieListItem(BaseModel):
    identifiant: int
    titre: str
    url: str


class AuteurListItem(BaseModel):
    identifiant: int
    nom: str
    url: str
