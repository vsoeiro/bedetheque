from pydantic import BaseModel


class Serie(BaseModel):
    identifiant: int
    titre: str
    genre: str
    origine: str
    langue: str
    statut: str  # "Série finie" / "En cours"
    tags: list[str]
    resume: str

    couverture: str | None = None
    url: str | None = None
