from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from bedetheque.models.serie import Serie
from .base import BaseRepository

class SerieRepository(BaseRepository[Serie]):
    """
    SQLAlchemy repository for Serie entities.
    """
    model_class = Serie

    async def get_by_id(self, id: int) -> Optional[Serie]:
        """
        Get serie by ID, including its albums.
        """
        stmt = select(Serie).where(Serie.identifiant == id).options(selectinload(Serie.albums))
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self) -> List[Serie]:
        """
        Get all series.
        """
        result = await self._session.execute(select(Serie).order_by(Serie.titre))
        return list(result.scalars().all())

