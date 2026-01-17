import json

from bedetheque.db.database import Database
from bedetheque.models import Serie

from .base import BaseRepository


class SerieRepository(BaseRepository[Serie]):
    """SQLite repository for Serie entities."""

    def __init__(self, db: Database):
        self._db = db

    def save(self, entity: Serie) -> None:
        """Save or update a serie (upsert)."""
        cursor = self._db.connection.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO series 
            (identifiant, titre, genre, origine, langue, statut, tags, resume, couverture, url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entity.identifiant,
                entity.titre,
                entity.genre,
                entity.origine,
                entity.langue,
                entity.statut,
                json.dumps(entity.tags),  # Store as JSON
                entity.resume,
                entity.couverture,
                entity.url,
            ),
        )
        self._db.connection.commit()

    def get_by_id(self, id: int) -> Serie | None:
        """Get serie by ID."""
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM series WHERE identifiant = ?", (id,))
        row = cursor.fetchone()
        if row is None:
            return None
        return self._row_to_serie(row)

    def get_all(self) -> list[Serie]:
        """Get all series."""
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT * FROM series ORDER BY titre")
        return [self._row_to_serie(row) for row in cursor.fetchall()]

    def delete(self, id: int) -> bool:
        """Delete serie by ID."""
        cursor = self._db.connection.cursor()
        cursor.execute("DELETE FROM series WHERE identifiant = ?", (id,))
        self._db.connection.commit()
        return cursor.rowcount > 0

    def _row_to_serie(self, row) -> Serie:
        return Serie(
            identifiant=row["identifiant"],
            titre=row["titre"],
            genre=row["genre"],
            origine=row["origine"],
            langue=row["langue"],
            statut=row["statut"],
            tags=json.loads(row["tags"]) if row["tags"] else [],
            resume=row["resume"],
            couverture=row["couverture"],
            url=row["url"],
        )
