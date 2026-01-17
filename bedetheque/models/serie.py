from pydantic import BaseModel


class Serie(BaseModel):
    identifiant: int
    titre: str
    genre: str
    origine: str
    langue: str
    parution: str
    tags: list[str]
    resume: str
