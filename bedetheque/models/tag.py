from sqlalchemy import String, Integer, Column, Table, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from bedetheque.db.database import Base

# Association table for Serie-Tag many-to-many relationship
serie_tags = Table(
    "serie_tags",
    Base.metadata,
    Column("serie_id", Integer, ForeignKey("series.identifiant"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True),
)


class Tag(Base):
    """
    SQLAlchemy model representing a tag/genre for series.

    Tags are normalized to allow efficient querying across series.

    Attributes
    ----------
    id : int
        Unique identifier for the tag.
    nome : str
        The tag text/label.
    """
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String, unique=True, nullable=False)

    def __repr__(self) -> str:
        return f"<Tag(id={self.id}, nome={self.nome})>"
