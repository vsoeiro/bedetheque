import json
from bedetheque.db.database import Database
from bedetheque.models.revue import Revue, RevueNumero


class RevueRepository:
    """
    Repository for Revue data persistence.
    """

    def __init__(self, db: Database):
        self.db = db

    def save(self, entity: Revue) -> None:
        """
        Save or update a Revue in the database.
        """
        cursor = self.db.connection.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO revues 
            (url, titre, editeur, periodicite, date_debut, date_fin, nb_numeros)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entity.url,
                entity.titre,
                entity.editeur,
                entity.periodicite,
                entity.date_debut,
                entity.date_fin,
                entity.nb_numeros,
            ),
        )
        self.db.connection.commit()

    def get_by_url(self, url: str) -> Revue | None:
        """
        Retrieve a Revue by its URL.
        """
        cursor = self.db.connection.cursor()
        cursor.execute("SELECT * FROM revues WHERE url = ?", (url,))
        row = cursor.fetchone()
        if not row:
            return None

        return Revue(
            url=row["url"],
            titre=row["titre"],
            editeur=row["editeur"],
            periodicite=row["periodicite"],
            date_debut=row["date_debut"],
            date_fin=row["date_fin"],
            nb_numeros=row["nb_numeros"],
        )


class RevueNumeroRepository:
    """
    Repository for RevueNumero data persistence.
    """

    def __init__(self, db: Database):
        self.db = db

    def save(self, entity: RevueNumero) -> None:
        """
        Save or update a RevueNumero in the database.
        """
        cursor = self.db.connection.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO revue_numeros 
            (identifiant, identifiant_revue, titre, numero, parution, editeur, 
             periodicite, nb_pages, reliure, prix, estimation, cree_le, 
             modifie_le, sommaire, couverture)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entity.identifiant,
                entity.identifiant_revue,
                entity.titre,
                entity.numero,
                entity.parution,
                entity.editeur,
                entity.periodicite,
                entity.nb_pages,
                entity.reliure,
                entity.prix,
                entity.estimation,
                entity.cree_le,
                entity.modifie_le,
                entity.sommaire,
                entity.couverture,
            ),
        )
        self.db.connection.commit()

    def get_by_id(self, identifiant: int) -> RevueNumero | None:
        """
        Retrieve a RevueNumero by its ID.
        """
        cursor = self.db.connection.cursor()
        cursor.execute("SELECT * FROM revue_numeros WHERE identifiant = ?", (identifiant,))
        row = cursor.fetchone()
        if not row:
            return None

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
        )
