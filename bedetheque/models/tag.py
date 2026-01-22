"""
SQLAlchemy model for Tag entity.
"""
from sqlalchemy import String, Integer, Column, Table, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from bedetheque.db.database import Base

# Association table for Serie-Tag many-to-many relationship
serie_tags = Table(
    "serie_tags",
    Base.metadata,
    Column("serie_identifiant", Integer, ForeignKey("series.identifiant"), primary_key=True),
    Column("tag_identifiant", Integer, ForeignKey("tags.identifiant"), primary_key=True),
)


class Tag(Base):
    """
    SQLAlchemy model representing a tag/genre for series.

    Tags are normalized to allow efficient querying across series.

    Attributes
    ----------
    identifiant : int
        Unique identifier for the tag.
    nom : str
        The tag text/label.
    """
    __tablename__ = "tags"

    identifiant: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nom: Mapped[str] = mapped_column(String, unique=True, nullable=False)

    def __repr__(self) -> str:
        return f"<Tag(id={self.identifiant}, nom={self.nom})>"
