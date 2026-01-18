from .base import BaseParser
from .auteur import AuteurParser
from .listing import SerieListParser, AuteurListParser
from .serie import SerieParser
from .album import AlbumParser

__all__ = ["BaseParser", "AuteurParser", "SerieListParser", "AuteurListParser", "SerieParser", "AlbumParser"]

