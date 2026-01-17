from bedetheque.db.database import Database
from bedetheque.models import Auteur

from .base import BaseRepository


class AuteurRepository(BaseRepository[Auteur]):
    """
    SQLite repository for Auteur entities.

    Provides CRUD operations for author data persistence.

    Parameters
    ----------
    db : Database
        The database connection manager.
    """

    def __init__(self, db: Database):
        self._db = db

    def save(self, entity: Auteur) -> None:
        """
        Save or update an auteur (upsert).

        Parameters
        ----------
        entity : Auteur
            The auteur entity to save.
        """
        cursor = self._db.connection.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO auteurs 
            (identifiant, nom, prenom, naissance, nationalite, deces, biographie, photo, url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entity.identifiant,
                entity.nom,
                entity.prenom,
                entity.naissance,
                entity.nationalite,
                entity.deces,
                entity.biographie,
                entity.photo,
                entity.url,
            ),
        )
        self._db.connection.commit()

    def get_by_id(self, id: int) -> Auteur | None:
        """
        Get auteur by ID.

        Parameters
        ----------
        id : int
            The unique identifier of the auteur.

        Returns
        -------
        Auteur or None
            The auteur if found, None otherwise.
        """
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM auteurs WHERE identifiant = ?", (id,))
        row = cursor.fetchone()
        if row is None:
            return None
        return self._row_to_auteur(row)

    def get_all(self) -> list[Auteur]:
        """
        Get all auteurs.

        Returns
        -------
        list[Auteur]
            List of all auteurs ordered by name.
        """
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM auteurs ORDER BY nom, prenom")
        return [self._row_to_auteur(row) for row in cursor.fetchall()]

    def delete(self, id: int) -> bool:
        """
        Delete auteur by ID.

        Parameters
        ----------
        id : int
            The unique identifier of the auteur to delete.

        Returns
        -------
        bool
            True if the auteur was deleted, False otherwise.
        """
        cursor = self._db.connection.cursor()
        cursor.execute("DELETE FROM auteurs WHERE identifiant = ?", (id,))
        self._db.connection.commit()
        return cursor.rowcount > 0

    def _row_to_auteur(self, row) -> Auteur:
        return Auteur(
            identifiant=row["identifiant"],
            nom=row["nom"],
            prenom=row["prenom"],
            naissance=row["naissance"],
            nationalite=row["nationalite"],
            deces=row["deces"],
            biographie=row["biographie"],
            photo=row["photo"],
            url=row["url"],
        )
