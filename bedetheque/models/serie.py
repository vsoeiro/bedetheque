from typing import List, Optional
from sqlalchemy import String, Integer, Text, ForeignKey, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from bedetheque.db.database import Base

# Association table for Album self-referencing (integrals contain albums)
album_composants = Table(
    "album_composants",
    Base.metadata,
    Column("integral_id", Integer, ForeignKey("albums.identifiant"), primary_key=True),
    Column("album_id", Integer, ForeignKey("albums.identifiant"), primary_key=True),
)


class Album(Base):
    """
    Model representing a single comic book album.
    """
    __tablename__ = "albums"

    identifiant: Mapped[int] = mapped_column(Integer, primary_key=True)
    identifiant_serie: Mapped[int] = mapped_column(ForeignKey("series.identifiant"))

    titre: Mapped[str] = mapped_column(String, nullable=False)
    numero: Mapped[str | None] = mapped_column(String, nullable=True)

    # Author relationships via association table
    auteurs: Mapped[List["AlbumAuteur"]] = relationship(
        back_populates="album", cascade="all, delete-orphan"
    )

    depot_legal: Mapped[str | None] = mapped_column(String, nullable=True)
    achev_impr: Mapped[str | None] = mapped_column(String, nullable=True)
    estimation: Mapped[str | None] = mapped_column(String, nullable=True)
    editeur: Mapped[str | None] = mapped_column(String, nullable=True)
    format: Mapped[str | None] = mapped_column(String, nullable=True)
    isbn: Mapped[str | None] = mapped_column(String, nullable=True)
    planches: Mapped[int | None] = mapped_column(Integer, nullable=True)
    poids: Mapped[str | None] = mapped_column(String, nullable=True)
    cycle: Mapped[str | None] = mapped_column(String, nullable=True)
    
    # Autres infos via association table
    infos: Mapped[List["Info"]] = relationship(secondary="album_infos")
    info_edition: Mapped[str | None] = mapped_column(String, nullable=True)
    
    cree_le: Mapped[str | None] = mapped_column(String, nullable=True)
    modifie_le: Mapped[str | None] = mapped_column(String, nullable=True)
    
    collection: Mapped[str | None] = mapped_column(String, nullable=True)
    couverture: Mapped[str | None] = mapped_column(String, nullable=True)
    
    # Self-referencing: albums that compose this integral
    albums_composants: Mapped[List["Album"]] = relationship(
        "Album",
        secondary=album_composants,
        primaryjoin="Album.identifiant == album_composants.c.integral_id",
        secondaryjoin="Album.identifiant == album_composants.c.album_id",
    )

    # Relationship back to series
    serie: Mapped["Serie"] = relationship(back_populates="albums")

    def __repr__(self) -> str:
        return f"<Album(id={self.identifiant}, titre={self.titre})>"


class Serie(Base):
    """
    Model representing a comic book series.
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


# Import here to avoid circular dependency
from bedetheque.models.album_auteur import AlbumAuteur  # noqa: E402, F401
from bedetheque.models.tag import Tag  # noqa: E402, F401
from bedetheque.models.album_info import Info  # noqa: E402, F401

