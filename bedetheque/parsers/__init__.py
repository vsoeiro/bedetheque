from .base import BaseParser
from .auteur import AuteurParser
from .listing import SerieListParser, AuteurListParser
from .serie import SerieParser
from .album import AlbumParser
from .revue import RevueParser

__all__ = [
    "BaseParser",
    "AuteurParser",
    "SerieListParser",
    "AuteurListParser",
    "SerieParser",
    "AlbumParser",
    "RevueParser"
]

