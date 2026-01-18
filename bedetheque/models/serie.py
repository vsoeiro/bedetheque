from pydantic import BaseModel

from .album import Album


class Serie(BaseModel):
    identifiant: int
    titre: str
    genre: str
    origine: str
    langue: str
    statut: str  # "Série finie" / "En cours"
    tags: list[str]
    resume: str

    albums: list[Album] = []
    couverture: str | None = None
    url: str | None = None
