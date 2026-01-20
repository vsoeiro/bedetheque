from typing import List
from sqlalchemy import select
from bedetheque.models.auteur import Auteur
from .base import BaseRepository


class AuteurRepository(BaseRepository[Auteur]):
    """
    SQLAlchemy repository for Auteur entities.
    
    Provides asynchronous CRUD operations for author data persistence.
    """
    model_class = Auteur

    async def get_all(self) -> List[Auteur]:
        """
        Get all auteurs ordered by name.

        Returns
        -------
        List[Auteur]
            List of all authors ordered alphabetically by last name.
        """
        result = await self._session.execute(select(Auteur).order_by(Auteur.nom))
        return list(result.scalars().all())

