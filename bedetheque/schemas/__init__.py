"""
Pydantic schemas for bedetheque scraping.

This module provides data transfer objects for parsed HTML content.
Schemas are immutable and validated, serving as the contract between
parsers and repositories.
"""
from .auteur import AuteurSchema
from .album import AlbumSchema
from .serie import SerieSchema
from .revue import RevueSchema, RevueIssueSchema
from .listing import SerieListItem, AuteurListItem, RevueListItem

__all__ = [
    "AuteurSchema",
    "AlbumSchema",
    "SerieSchema",
    "RevueSchema",
    "RevueIssueSchema",
    "SerieListItem",
    "AuteurListItem",
    "RevueListItem",
]
