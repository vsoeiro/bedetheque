"""
Bedetheque models module.

This module exports all SQLAlchemy ORM models and Pydantic DTOs.
"""
from .album import Album
from .serie import Serie
from .auteur import Auteur
from .album_auteur import AlbumAuteur
from .tag import Tag
from .album_info import Info
from .listing import SerieListItem, AuteurListItem
from .revue import Revue, RevueIssue, RevueListItem
from .jobs import ScrapingJob, JobStatus, EntityType

__all__ = [
    # SQLAlchemy Models
    "Album",
    "Serie",
    "Auteur",
    "AlbumAuteur",
    "Tag",
    "Info",
    "Revue",
    "RevueIssue",
    "ScrapingJob",
    "JobStatus",
    "EntityType",
    # Pydantic DTOs
    "SerieListItem",
    "AuteurListItem",
    "RevueListItem",
]