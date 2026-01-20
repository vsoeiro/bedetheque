from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy import String, Integer, Text, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from bedetheque.db.database import Base


class Revue(Base):
    """
    SQLAlchemy model representing a magazine (revue) from bedetheque.com.

    Attributes
    ----------
    titre : str
        Magazine title.
    editeur : str, optional
        Publisher name.
    periodicite : str, optional
        Publication frequency.
    url : str
        Primary key, URL to the magazine page.
    numeros : List[RevueNumero]
        Relationship to magazine issues.
    """
    __tablename__ = "revues"

    titre: Mapped[str] = mapped_column(String, nullable=False)
    editeur: Mapped[str | None] = mapped_column(String, nullable=True)
    periodicite: Mapped[str | None] = mapped_column(String, nullable=True)
    url: Mapped[str] = mapped_column(String, primary_key=True)

    # Relationship to issues
    numeros: Mapped[List["RevueNumero"]] = relationship(back_populates="revue", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Revue(titre={self.titre}, url={self.url})>"


class RevueListItem(BaseModel):
    """
    Pydantic model representing a revue item in a listing.

    Used for non-persistent data during scraping operations.

    Attributes
    ----------
    titre : str
        Magazine title.
    url : str
        URL to the magazine page.
    nb_numeros : int
        Number of issues.
    """
    titre: str
    url: str
    nb_numeros: int


class RevueNumero(Base):
    """
    SQLAlchemy model representing a single issue of a magazine.

    Attributes
    ----------
    identifiant : int
        Unique identifier for the issue.
    identifiant_revue : str
        Foreign key to the parent magazine URL.
    titre : str
        Issue title.
    numero : str, optional
        Issue number.
    parution : str, optional
        Publication date.
    editeur : str, optional
        Publisher name.
    periodicite : str, optional
        Publication frequency.
    nb_pages : int, optional
        Number of pages.
    reliure : str, optional
        Binding type.
    prix : str, optional
        Price.
    estimation : str, optional
        Estimated value.
    cree_le : str, optional
        Creation date.
    modifie_le : str, optional
        Last modification date.
    sommaire : str, optional
        Table of contents.
    couverture : str, optional
        Cover image URL.
    images_supplementaires : List[str]
        Additional image URLs.
    revue : Revue
        Back-reference to the parent magazine.
    """
    __tablename__ = "revue_numeros"

    identifiant: Mapped[int] = mapped_column(Integer, primary_key=True)
    identifiant_revue: Mapped[str] = mapped_column(ForeignKey("revues.url"))
    
    titre: Mapped[str] = mapped_column(String, nullable=False)
    numero: Mapped[str | None] = mapped_column(String, nullable=True)
    
    parution: Mapped[str | None] = mapped_column(String, nullable=True)
    editeur: Mapped[str | None] = mapped_column(String, nullable=True)
    periodicite: Mapped[str | None] = mapped_column(String, nullable=True)
    nb_pages: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reliure: Mapped[str | None] = mapped_column(String, nullable=True)
    prix: Mapped[str | None] = mapped_column(String, nullable=True)
    estimation: Mapped[str | None] = mapped_column(String, nullable=True)
    
    cree_le: Mapped[str | None] = mapped_column(String, nullable=True)
    modifie_le: Mapped[str | None] = mapped_column(String, nullable=True)
    
    sommaire: Mapped[str | None] = mapped_column(Text, nullable=True)
    couverture: Mapped[str | None] = mapped_column(String, nullable=True)
    images_supplementaires: Mapped[List[str]] = mapped_column(JSON, default=list)

    # Relationship back to revue
    revue: Mapped["Revue"] = relationship(back_populates="numeros")

    def __repr__(self) -> str:
        return f"<RevueNumero(id={self.identifiant}, titre={self.titre})>"
