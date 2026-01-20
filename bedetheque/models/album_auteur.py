from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from bedetheque.db.database import Base


class AlbumAuteur(Base):
    """
    SQLAlchemy model for album-author association with role.

    Represents the many-to-many relationship between albums and authors,
    with a role column indicating the author's contribution type
    (scenario, dessin, couleurs, lettrage, couverture).

    Attributes
    ----------
    album_id : int
        Foreign key to the album.
    auteur_id : int
        Foreign key to the author.
    role : str
        Role of the author (e.g., "scenario", "dessin", "couleurs").
    album : Album
        Relationship to the associated album.
    auteur : Auteur
        Relationship to the associated author.
    """
    __tablename__ = "album_auteurs"

    album_id: Mapped[int] = mapped_column(
        ForeignKey("albums.identifiant"), primary_key=True
    )
    auteur_id: Mapped[int] = mapped_column(
        ForeignKey("auteurs.identifiant"), primary_key=True
    )
    role: Mapped[str] = mapped_column(String, primary_key=True)

    # Relationships
    album: Mapped["Album"] = relationship(back_populates="auteurs")
    auteur: Mapped["Auteur"] = relationship()

    def __repr__(self) -> str:
        return f"<AlbumAuteur(album={self.album_id}, auteur={self.auteur_id}, role={self.role})>"
