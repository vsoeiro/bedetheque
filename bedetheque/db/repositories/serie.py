from typing import List, Optional
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from bedetheque.models.serie import Serie, Album
from .base import BaseRepository

class SerieRepository(BaseRepository[Serie]):
    """
    SQLAlchemy repository for Serie entities.
    """

    async def save(self, entity: Serie) -> None:
        """
        Save or update a serie (upsert).
        Also saves associated albums via relationship cascade.
        """
        await self._session.merge(entity)
        await self._session.commit()

    async def get_by_id(self, id: int) -> Optional[Serie]:
        """
        Get serie by ID, including its albums.
        """
        stmt = select(Serie).where(Serie.identifiant == id).options(selectinload(Serie.albums_list))
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self) -> List[Serie]:
        """
        Get all series.
        """
        result = await self._session.execute(select(Serie).order_by(Serie.titre))
        return list(result.scalars().all())

    async def delete(self, id: int) -> bool:
        """
        Delete serie by ID.
        """
        result = await self._session.execute(delete(Serie).where(Serie.identifiant == id))
        await self._session.commit()
        return result.rowcount > 0


class AlbumRepository(BaseRepository[Album]):
    """
    SQLAlchemy repository for Album entities.
    """

    async def save(self, entity: Album) -> None:
        """
        Save or update an album.
        """
        await self._session.merge(entity)
        await self._session.commit()

    async def get_by_id(self, id: int) -> Optional[Album]:
        """
        Get album by ID.
        """
        return await self._session.get(Album, id)

    async def get_by_serie(self, serie_id: int) -> List[Album]:
        """
        Get all albums for a given series.
        """
        stmt = select(Album).where(Album.identifiant_serie == serie_id).order_by(Album.numero)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_all(self) -> List[Album]:
        """
        Get all albums.
        """
        result = await self._session.execute(select(Album).order_by(Album.identifiant_serie, Album.numero))
        return list(result.scalars().all())

    async def delete(self, id: int) -> bool:
        """
        Delete album by ID.
        """
        result = await self._session.execute(delete(Album).where(Album.identifiant == id))
        await self._session.commit()
        return result.rowcount > 0
