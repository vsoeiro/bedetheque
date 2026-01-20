from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from bedetheque.models.revue import Revue, RevueNumero
from .base import BaseRepository


class RevueRepository(BaseRepository[Revue]):
    """
    SQLAlchemy repository for Revue entities.
    """
    model_class = Revue

    async def get_by_id(self, id: str) -> Optional[Revue]:
        """
        Fetch revue by its URL (acting as ID).
        """
        stmt = select(Revue).where(Revue.url == id).options(selectinload(Revue.numeros))
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_url(self, url: str) -> Optional[Revue]:
        """Fetch revue by its URL."""
        return await self.get_by_id(url)

    async def get_all(self) -> List[Revue]:
        """Fetch all revues ordered by title."""
        result = await self._session.execute(select(Revue).order_by(Revue.titre))
        return list(result.scalars().all())


class RevueNumeroRepository(BaseRepository[RevueNumero]):
    """
    SQLAlchemy repository for RevueNumero data.
    """
    model_class = RevueNumero

    async def get_by_revue(self, revue_url: str) -> List[RevueNumero]:
        """Fetch all issues for a given revue."""
        stmt = select(RevueNumero).where(RevueNumero.identifiant_revue == revue_url).order_by(RevueNumero.identifiant)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_all(self) -> List[RevueNumero]:
        """Fetch all revue issues."""
        result = await self._session.execute(select(RevueNumero).order_by(RevueNumero.identifiant))
        return list(result.scalars().all())

