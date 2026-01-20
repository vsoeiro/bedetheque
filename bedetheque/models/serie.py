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
    SQLAlchemy model representing a single comic book album.

    Attributes
    ----------
    identifiant : int
        Unique identifier for the album.
    identifiant_serie : int
        Foreign key referencing the parent series.
    titre : str
        Album title.
    numero : str, optional
        Album number in the series (e.g., "1", "INT01", "HS1").
    auteurs : List[AlbumAuteur]
        Relationship to author associations with roles.
    depot_legal : str, optional
        Legal deposit date in MM/YYYY format.
    achev_impr : str, optional
        Print completion date.
    estimation : str, optional
        Estimated value.
    editeur : str, optional
        Publisher name.
    format : str, optional
        Album format description.
    isbn : str, optional
        ISBN number.
    planches : int, optional
        Number of pages/plates.
    poids : str, optional
        Weight of the album.
    cycle : str, optional
        Story cycle/arc name.
    infos : List[Info]
        Relationship to additional info tags.
    info_edition : str, optional
        Edition information.
    cree_le : str, optional
        Creation date.
    modifie_le : str, optional
        Last modification date.
    collection : str, optional
        Collection name.
    couverture : str, optional
        Cover image URL.
    albums_composants : List[Album]
        Self-referencing relationship for integral albums containing other albums.
    serie : Serie
        Back-reference to the parent series.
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


# Import here to avoid circular dependency
from bedetheque.models.album_auteur import AlbumAuteur  # noqa: E402, F401
from bedetheque.models.tag import Tag  # noqa: E402, F401
from bedetheque.models.album_info import Info  # noqa: E402, F401

