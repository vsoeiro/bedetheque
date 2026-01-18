import json
from bedetheque.db.database import Database
from bedetheque.models import Album, Auteur
from .base import BaseRepository
from .auteur import AuteurRepository

class AlbumRepository(BaseRepository[Album]):
    """
    SQLite repository for Album entities.

    Provides CRUD operations for album data persistence.
    """

    def __init__(self, db: Database):
        self._db = db
        self._auteur_repo = AuteurRepository(db)

    def save(self, entity: Album) -> None:
        """
        Save or update an album (upsert).
        Also saves associated authors and relationships.

        Parameters
        ----------
        entity : Album
            The album entity to save.
        """
        cursor = self._db.connection.cursor()
        
        # Save the album itself
        cursor.execute(
            """
            INSERT OR REPLACE INTO albums 
            (identifiant, identifiant_serie, titre, numero, depot_legal, achev_impr, 
             estimation, editeur, format, isbn, planches, poids, autres_infos, 
             info_edition, cree_le, modifie_le, collection, couverture, albums_composants)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entity.identifiant,
                entity.identifiant_serie,
                entity.titre,
                entity.numero,
                entity.depot_legal,
                entity.achev_impr,
                entity.estimation,
                entity.editeur,
                entity.format,
                entity.isbn,
                entity.planches,
                entity.poids,
                json.dumps(entity.autres_infos) if entity.autres_infos else None,
                entity.info_edition,
                entity.cree_le,
                entity.modifie_le,
                entity.collection,
                entity.couverture,
                json.dumps(entity.albums_composants) if entity.albums_composants else None,
            ),
        )

        # Handle authors and relationships
        # Clear existing relationships for this album to avoid duplicates or orphaned roles
        cursor.execute("DELETE FROM album_auteurs WHERE album_id = ?", (entity.identifiant,))

        roles = {
            "Scénario": entity.scenario,
            "Dessin": entity.dessin,
            "Couleurs": entity.couleurs,
            "Lettrage": entity.lettrage
        }

        for role_name, authors in roles.items():
            if authors:
                for author in authors:
                    # Save author (partial info if necessary)
                    # We use INSERT OR IGNORE for the author entry to avoid overwriting existing bio/photo
                    # but we might want to update the name.
                    cursor.execute(
                        "INSERT OR IGNORE INTO auteurs (identifiant, nom, prenom) VALUES (?, ?, ?)",
                        (author.identifiant, author.nom, author.prenom)
                    )
                    # For existing authors, we might want to update prenom if it was null
                    if author.prenom:
                        cursor.execute(
                            "UPDATE auteurs SET prenom = ? WHERE identifiant = ? AND prenom IS NULL",
                            (author.prenom, author.identifiant)
                        )

                    # Save relationship
                    cursor.execute(
                        "INSERT OR REPLACE INTO album_auteurs (album_id, auteur_id, role) VALUES (?, ?, ?)",
                        (entity.identifiant, author.identifiant, role_name)
                    )

        self._db.connection.commit()

    def get_by_id(self, id: int) -> Album | None:
        """
        Get album by ID.
        """
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM albums WHERE identifiant = ?", (id,))
        row = cursor.fetchone()
        if row is None:
            return None
        return self._row_to_album(row)

    def get_all(self) -> list[Album]:
        """
        Get all albums.
        """
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM albums ORDER BY identifiant_serie, numero")
        return [self._row_to_album(row) for row in cursor.fetchall()]

    def get_by_serie(self, serie_id: int) -> list[Album]:
        """
        Get all albums for a given series.
        """
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM albums WHERE identifiant_serie = ? ORDER BY numero", (serie_id,))
        return [self._row_to_album(row) for row in cursor.fetchall()]

    def delete(self, id: int) -> bool:
        """
        Delete album by ID.
        """
        cursor = self._db.connection.cursor()
        cursor.execute("DELETE FROM album_auteurs WHERE album_id = ?", (id,))
        cursor.execute("DELETE FROM albums WHERE identifiant = ?", (id,))
        self._db.connection.commit()
        return cursor.rowcount > 0

    def _row_to_album(self, row) -> Album:
        album_id = row["identifiant"]
        
        # Fetch authors
        cursor = self._db.connection.cursor()
        cursor.execute(
            """
            SELECT a.*, r.role 
            FROM auteurs a
            JOIN album_auteurs r ON a.identifiant = r.auteur_id
            WHERE r.album_id = ?
            """,
            (album_id,)
        )
        
        author_rows = cursor.fetchall()
        scenario, dessin, couleurs, lettrage = [], [], [], []
        
        for ar in author_rows:
            auteur = Auteur(
                identifiant=ar["identifiant"],
                nom=ar["nom"],
                prenom=ar["prenom"],
                naissance=ar["naissance"],
                nationalite=ar["nationalite"],
                deces=ar["deces"],
                biographie=ar["biographie"],
                photo=ar["photo"],
                url=ar["url"]
            )
            role = ar["role"]
            if role == "Scénario": scenario.append(auteur)
            elif role == "Dessin": dessin.append(auteur)
            elif role == "Couleurs": couleurs.append(auteur)
            elif role == "Lettrage": lettrage.append(auteur)

        return Album(
            identifiant=row["identifiant"],
            identifiant_serie=row["identifiant_serie"],
            titre=row["titre"],
            numero=row["numero"],
            scenario=scenario if scenario else None,
            dessin=dessin if dessin else None,
            couleurs=couleurs if couleurs else None,
            lettrage=lettrage if lettrage else None,
            depot_legal=row["depot_legal"],
            achev_impr=row["achev_impr"],
            estimation=row["estimation"],
            editeur=row["editeur"],
            format=row["format"],
            isbn=row["isbn"],
            planches=row["planches"],
            poids=row["poids"],
            autres_infos=json.loads(row["autres_infos"]) if row["autres_infos"] else None,
            info_edition=row["info_edition"],
            cree_le=row["cree_le"],
            modifie_le=row["modifie_le"],
            collection=row["collection"],
            couverture=row["couverture"],
            albums_composants=json.loads(row["albums_composants"]) if row["albums_composants"] else None
        )
