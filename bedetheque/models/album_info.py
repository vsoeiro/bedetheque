"""
SQLAlchemy model for Info entity.
"""
from sqlalchemy import String, Integer, Column, Table, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from bedetheque.db.database import Base

# Association table for Album-Info many-to-many relationship
album_infos = Table(
    "album_infos",
    Base.metadata,
    Column("album_identifiant", Integer, ForeignKey("albums.identifiant"), primary_key=True),
    Column("info_identifiant", Integer, ForeignKey("infos.identifiant"), primary_key=True),
)


class Info(Base):
    """
    SQLAlchemy model representing an info/status for albums.

    Infos are normalized to allow efficient querying across albums.
    Examples: "Cette fiche est complète", "Edition originale".

    Attributes
    ----------
    identifiant : int
        Unique identifier for the info.
    nom : str
        The info text/label.
    """
    __tablename__ = "infos"

    identifiant: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nom: Mapped[str] = mapped_column(String, unique=True, nullable=False)

    def __repr__(self) -> str:
        return f"<Info(id={self.identifiant}, nom={self.nom})>"
