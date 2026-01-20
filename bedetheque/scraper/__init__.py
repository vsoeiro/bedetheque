from .base import BaseScraper
from .auteur import AuteurScraper
from .listing import SerieListScraper, AuteurListScraper
from .serie import SerieScraper
from .revue import RevueScraper

__all__ = [
    "BaseScraper",
    "AuteurScraper",
    "SerieListScraper",
    "AuteurListScraper",
    "SerieScraper",
    "RevueScraper"
]
