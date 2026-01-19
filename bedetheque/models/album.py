from pydantic import BaseModel

from .auteur import Auteur


class Album(BaseModel):
    model_config = {"arbitrary_types_allowed": True}

    identifiant: int
    identifiant_serie: int

    titre: str
    numero: str | None = None

    scenario: list[Auteur] | None = None
    dessin: list[Auteur] | None = None
    couleurs: list[Auteur] | None = None
    lettrage: list[Auteur] | None = None

    depot_legal: str | None = None
    achev_impr: str | None = None

    estimation: str | None = None
    editeur: str | None = None
    format: str | None = None
    isbn: str | None = None
    planches: int | None = None
    poids: str | None = None
    autres_infos: list[str] | None = None

    info_edition: str | None = None

    cree_le: str | None = None
    modifie_le: str | None = None

    collection: str | None = None
    couverture: str | None = None

    albums_composants: list[int] | None = None
