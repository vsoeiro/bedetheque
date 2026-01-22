"""
SQLAlchemy model for Serie entity.
"""
from __future__ import annotations
from typing import List, TYPE_CHECKING
from sqlalchemy import String, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from bedetheque.db.database import Base

if TYPE_CHECKING:
    from bedetheque.models.tag import Tag

# Import Album for re-export compatibility (many modules import from serie.py)
from bedetheque.models.album import Album, album_composants  # noqa: F401


class Serie(Base):
    """
    SQLAlchemy model representing a comic book series.

    Attributes
    ----------
    identifiant : int
        Unique identifier for the series.
    titre : str
        Series title.
    genre : str, optional
        Genre of the series.
    origine : str, optional
        Country of origin.
    langue : str, optional
        Language of the series.
    statut : str, optional
        Publication status (e.g., "En cours", "Série finie").
    tags : List[Tag]
        Relationship to associated tags.
    resume : str, optional
        Series synopsis/summary.
    couverture : str, optional
        Cover image URL.
    url : str, optional
        URL to the series' bedetheque page.
    albums : List[Album]
        Relationship to albums in this series.
    """
    __tablename__ = "series"

    identifiant: Mapped[int] = mapped_column(Integer, primary_key=True)
    titre: Mapped[str] = mapped_column(String, nullable=False)
    genre: Mapped[str | None] = mapped_column(String, nullable=True)
    origine: Mapped[str | None] = mapped_column(String, nullable=True)
    langue: Mapped[str | None] = mapped_column(String, nullable=True)
    statut: Mapped[str | None] = mapped_column(String, nullable=True)
    
    # Tags via association table
    tags: Mapped[List["Tag"]] = relationship(secondary="serie_tags")
    resume: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    couverture: Mapped[str | None] = mapped_column(String, nullable=True)
    url: Mapped[str | None] = mapped_column(String, nullable=True)

    # Relationship to albums
    albums: Mapped[List["Album"]] = relationship(back_populates="serie", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Serie(id={self.identifiant}, titre={self.titre})>"


# Import here to register models with SQLAlchemy metadata
from bedetheque.models.album_auteur import AlbumAuteur  # noqa: E402, F401
from bedetheque.models.tag import Tag  # noqa: E402, F401
from bedetheque.models.album_info import Info  # noqa: E402, F401
