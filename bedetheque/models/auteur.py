from sqlalchemy import String, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column
from bedetheque.db.database import Base


class Auteur(Base):
    """
    SQLAlchemy model representing a comic book author.

    Attributes
    ----------
    identifiant : int
        Unique identifier for the author.
    nom : str
        Author's last name.
    prenom : str, optional
        Author's first name.
    naissance : str, optional
        Birth year or date.
    nationalite : str, optional
        Author's nationality.
    deces : str, optional
        Death year or date if applicable.
    biographie : str, optional
        Author's biography text.
    photo : str, optional
        URL to the author's photo.
    url : str, optional
        URL to the author's bedetheque page.
    """
    __tablename__ = "auteurs"

    identifiant: Mapped[int] = mapped_column(Integer, primary_key=True)
    nom: Mapped[str] = mapped_column(String, nullable=False)
    prenom: Mapped[str | None] = mapped_column(String, nullable=True)
    naissance: Mapped[str | None] = mapped_column(String, nullable=True)
    nationalite: Mapped[str | None] = mapped_column(String, nullable=True)
    deces: Mapped[str | None] = mapped_column(String, nullable=True)
    biographie: Mapped[str | None] = mapped_column(Text, nullable=True)
    photo: Mapped[str | None] = mapped_column(String, nullable=True)
    url: Mapped[str | None] = mapped_column(String, nullable=True)

    def __repr__(self) -> str:
        return f"<Auteur(id={self.identifiant}, nom={self.nom})>"
