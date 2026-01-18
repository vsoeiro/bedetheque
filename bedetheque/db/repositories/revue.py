import json
from typing import List, Optional
from bedetheque.models.revue import Revue, RevueNumero
from bedetheque.db.database import Database
from .base import BaseRepository


class RevueRepository(BaseRepository[Revue]):
    """
    Repository for Revue data.
    """

    def __init__(self, db: Database):
        self._db = db

    def save(self, revue: Revue) -> None:
        """
        Save a revue to the database.
        """
        cursor = self._db.connection.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO revues (titre, editeur, periodicite, url)
            VALUES (?, ?, ?, ?)
            """,
            (revue.titre, revue.editeur, revue.periodicite, revue.url),
        )
        self._db.connection.commit()

    def get_by_id(self, id: int) -> Optional[Revue]:
        # Revues use URL as ID in DB, so this might need adaptation or use a different method
        return self.get_by_url(str(id))

    def get_by_url(self, url: str) -> Optional[Revue]:
        """Fetch revue by its URL."""
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM revues WHERE url = ?", (url,))
        row = cursor.fetchone()
        if row:
            return self._row_to_revue(row)
        return None

    def get_all(self) -> List[Revue]:
        """Fetch all revues."""
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM revues")
        return [self._row_to_revue(row) for row in cursor.fetchall()]

    def delete(self, id: int) -> None:
        """Delete revue by its URL (passed as id)."""
        cursor = self._db.connection.cursor()
        cursor.execute("DELETE FROM revues WHERE url = ?", (str(id),))
        self._db.connection.commit()

    def _row_to_revue(self, row: dict) -> Revue:
        return Revue(
            titre=row["titre"],
            editeur=row["editeur"],
            periodicite=row["periodicite"],
            url=row["url"],
        )


class RevueNumeroRepository(BaseRepository[RevueNumero]):
    """
    Repository for RevueNumero data.
    """

    def __init__(self, db: Database):
        self._db = db

    def save(self, numero: RevueNumero) -> None:
        """
        Save a revue issue to the database.
        """
        cursor = self._db.connection.cursor()
        images_json = json.dumps(numero.images_supplementaires)
        cursor.execute(
            """
            INSERT OR REPLACE INTO revue_numeros (
                identifiant, identifiant_revue, titre, numero, parution, 
                editeur, periodicite, nb_pages, reliure, prix, 
                estimation, cree_le, modifie_le, sommaire, couverture,
                images_supplementaires
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                numero.identifiant,
                numero.identifiant_revue,
                numero.titre,
                numero.numero,
                numero.parution,
                numero.editeur,
                numero.periodicite,
                numero.nb_pages,
                numero.reliure,
                numero.prix,
                numero.estimation,
                numero.cree_le,
                numero.modifie_le,
                numero.sommaire,
                numero.couverture,
                images_json,
            ),
        )
        self._db.connection.commit()

    def get_by_id(self, id: int) -> Optional[RevueNumero]:
        """Fetch issue by its ID."""
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM revue_numeros WHERE identifiant = ?", (id,))
        row = cursor.fetchone()
        if row:
            return self._row_to_numero(row)
        return None

    def get_by_revue(self, identifiant_revue: str) -> List[RevueNumero]:
        """Fetch all issues for a given revue."""
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM revue_numeros WHERE identifiant_revue = ?", (identifiant_revue,))
        return [self._row_to_numero(row) for row in cursor.fetchall()]

    def get_all(self) -> List[RevueNumero]:
        """Fetch all revue issues."""
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM revue_numeros")
        return [self._row_to_numero(row) for row in cursor.fetchall()]

    def delete(self, id: int) -> None:
        """Delete issue by its ID."""
        cursor = self._db.connection.cursor()
        cursor.execute("DELETE FROM revue_numeros WHERE identifiant = ?", (id,))
        self._db.connection.commit()

    def _row_to_numero(self, row: dict) -> RevueNumero:
        images_json = row.get("images_supplementaires")
        images = json.loads(images_json) if images_json else []
        
        return RevueNumero(
            identifiant=row["identifiant"],
            identifiant_revue=row["identifiant_revue"],
            titre=row["titre"],
            numero=row["numero"],
            parution=row["parution"],
            editeur=row["editeur"],
            periodicite=row["periodicite"],
            nb_pages=row["nb_pages"],
            reliure=row["reliure"],
            prix=row["prix"],
            estimation=row["estimation"],
            cree_le=row["cree_le"],
            modifie_le=row["modifie_le"],
            sommaire=row["sommaire"],
            couverture=row["couverture"],
            images_supplementaires=images,
        )
