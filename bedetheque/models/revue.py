from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy import String, Integer, Text, ForeignKey, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from bedetheque.db.database import Base


# Associative table for RevueIssue additional images
revue_issue_images = Table(
    "revue_issue_images",
    Base.metadata,
    Column("revue_issue_id", Integer, ForeignKey("revue_issues.identifiant"), primary_key=True),
    Column("image_url", String, primary_key=True)
)


class Revue(Base):
    """
    SQLAlchemy model representing a magazine (revue) from bedetheque.com.

    Attributes
    ----------
    id : str
        Primary key, extracted from URL as slug (e.g., 'revue-En-Direct-du-Baxter').
    titre : str
        Magazine title.
    editeur : str, optional
        Publisher name.
    periodicite : str, optional
        Publication frequency.
    url : str
        URL to the magazine page.
    issues : List[RevueIssue]
        Relationship to magazine issues.
    """
    __tablename__ = "revues"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    titre: Mapped[str] = mapped_column(String, nullable=False)
    editeur: Mapped[str | None] = mapped_column(String, nullable=True)
    periodicite: Mapped[str | None] = mapped_column(String, nullable=True)
    url: Mapped[str] = mapped_column(String, unique=True, nullable=False)

    # Relationship to issues
    issues: Mapped[List["RevueIssue"]] = relationship(back_populates="revue", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Revue(id={self.id}, titre={self.titre})>"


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
    nb_issues : int
        Number of issues.
    """
    titre: str
    url: str
    nb_issues: int


class RevueIssue(Base):
    """
    SQLAlchemy model representing a single issue of a magazine.

    Attributes
    ----------
    identifiant : int
        Unique identifier for the issue.
    revue_id : str
        Foreign key to the parent magazine ID (slug).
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
    sommaire : str, optional
        Table of contents.
    couverture : str, optional
        Cover image URL.
    revue : Revue
        Back-reference to the parent magazine.
    """
    __tablename__ = "revue_issues"

    identifiant: Mapped[int] = mapped_column(Integer, primary_key=True)
    revue_id: Mapped[str] = mapped_column(ForeignKey("revues.id"))
    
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
    
    sommaire: Mapped[str | None] = mapped_column(Text, nullable=True)
    couverture: Mapped[str | None] = mapped_column(String, nullable=True)

    # Relationship back to revue
    revue: Mapped["Revue"] = relationship(back_populates="issues")

    def __repr__(self) -> str:
        return f"<RevueIssue(id={self.identifiant}, titre={self.titre})>"
