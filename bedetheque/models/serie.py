from typing import List, Optional
from sqlalchemy import String, Integer, Text, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from bedetheque.db.database import Base

class Album(Base):
    """
    Model representing a single comic book album.
    """
    __tablename__ = "albums"

    identifiant: Mapped[int] = mapped_column(Integer, primary_key=True)
    identifiant_serie: Mapped[int] = mapped_column(ForeignKey("series.identifiant"))

    titre: Mapped[str] = mapped_column(String, nullable=False)
    numero: Mapped[str | None] = mapped_column(String, nullable=True)

    # Simplified author storage for now (JSON or many-to-many later if needed)
    # Storing names/roles as JSON to match current scraper output easily
    scenario: Mapped[Optional[List[dict]]] = mapped_column(JSON, nullable=True)
    dessin: Mapped[Optional[List[dict]]] = mapped_column(JSON, nullable=True)
    couleurs: Mapped[Optional[List[dict]]] = mapped_column(JSON, nullable=True)
    lettrage: Mapped[Optional[List[dict]]] = mapped_column(JSON, nullable=True)

    depot_legal: Mapped[str | None] = mapped_column(String, nullable=True)
    achev_impr: Mapped[str | None] = mapped_column(String, nullable=True)
    estimation: Mapped[str | None] = mapped_column(String, nullable=True)
    editeur: Mapped[str | None] = mapped_column(String, nullable=True)
    format: Mapped[str | None] = mapped_column(String, nullable=True)
    isbn: Mapped[str | None] = mapped_column(String, nullable=True)
    planches: Mapped[int | None] = mapped_column(Integer, nullable=True)
    poids: Mapped[str | None] = mapped_column(String, nullable=True)
    
    autres_infos: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)
    info_edition: Mapped[str | None] = mapped_column(String, nullable=True)
    
    cree_le: Mapped[str | None] = mapped_column(String, nullable=True)
    modifie_le: Mapped[str | None] = mapped_column(String, nullable=True)
    
    collection: Mapped[str | None] = mapped_column(String, nullable=True)
    couverture: Mapped[str | None] = mapped_column(String, nullable=True)
    
    albums_composants: Mapped[Optional[List[int]]] = mapped_column(JSON, nullable=True)

    # Relationship back to series
    serie: Mapped["Serie"] = relationship(back_populates="albums_list")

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
    
    tags: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)
    resume: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    couverture: Mapped[str | None] = mapped_column(String, nullable=True)
    url: Mapped[str | None] = mapped_column(String, nullable=True)

    # Relationship to albums
    # Renamed to avoid name collision with Pydantic-like behavior if any
    albums_list: Mapped[List["Album"]] = relationship(back_populates="serie", cascade="all, delete-orphan")

    @property
    def albums(self) -> List["Album"]:
        return self.albums_list

    def __repr__(self) -> str:
        return f"<Serie(id={self.identifiant}, titre={self.titre})>"
