from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy import String, Integer, Text, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from bedetheque.db.database import Base

class Revue(Base):
    """
    Model representing a magazine (revue) from bedetheque.com.
    """
    __tablename__ = "revues"

    titre: Mapped[str] = mapped_column(String, nullable=False)
    editeur: Mapped[str | None] = mapped_column(String, nullable=True)
    periodicite: Mapped[str | None] = mapped_column(String, nullable=True)
    url: Mapped[str] = mapped_column(String, primary_key=True)

    # Relationship to issues
    numeros_list: Mapped[List["RevueNumero"]] = relationship(back_populates="revue", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Revue(titre={self.titre}, url={self.url})>"


class RevueListItem(BaseModel):
    """
    Model representing a revue item in a listing.
    Keep as Pydantic for non-persistent listings.
    """
    titre: str
    url: str
    nb_numeros: int


class RevueNumero(Base):
    """
    Model representing a single issue of a revue.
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
    revue: Mapped["Revue"] = relationship(back_populates="numeros_list")

    def __repr__(self) -> str:
        return f"<RevueNumero(id={self.identifiant}, titre={self.titre})>"
