"""
SQLAlchemy repository for Album entities.
"""
from sqlalchemy import select
from typing import List

from bedetheque.models.serie import Album
from .base import BaseRepository


class AlbumRepository(BaseRepository[Album]):
    """
    Repository for managing Album entities.
    """
    model_class = Album

    async def get_by_serie_id(self, serie_id: int) -> List[Album]:
        """
        Fetch all albums for a given series ID.

        Parameters
        ----------
        serie_id : int
            The ID of the series.

        Returns
        -------
        List[Album]
            List of albums belonging to the series.
        """
        stmt = select(Album).where(Album.identifiant_serie == serie_id).order_by(Album.numero)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())
