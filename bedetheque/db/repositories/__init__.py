from .base import BaseRepository
from .auteur import AuteurRepository
from .serie import SerieRepository
from .album import AlbumRepository
from .revue import RevueRepository, RevueNumeroRepository

__all__ = [
    "BaseRepository",
    "AuteurRepository",
    "SerieRepository",
    "AlbumRepository",
    "RevueRepository",
    "RevueNumeroRepository"
]
