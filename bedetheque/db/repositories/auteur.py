from typing import List, Optional
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from bedetheque.models.auteur import Auteur
from .base import BaseRepository

class AuteurRepository(BaseRepository[Auteur]):
    """
    SQLAlchemy repository for Auteur entities.
    
    Provides asynchronous CRUD operations for author data persistence.
    """

    async def save(self, entity: Auteur) -> None:
        """
        Save or update an auteur (upsert).
        
        Parameters
        ----------
        entity : Auteur
            The auteur entity to save.
        """
        await self._session.merge(entity)
        await self._session.commit()

    async def get_by_id(self, id: int) -> Optional[Auteur]:
        """
        Get auteur by ID.
        
        Parameters
        ----------
        id : int
            The unique identifier of the auteur.
            
        Returns
        -------
        Optional[Auteur]
            The auteur if found, None otherwise.
        """
        result = await self._session.get(Auteur, id)
        return result

    async def get_all(self) -> List[Auteur]:
        """
        Get all auteurs.
        
        Returns
        -------
        List[Auteur]
            List of all auteurs.
        """
        result = await self._session.execute(select(Auteur).order_by(Auteur.nom))
        return list(result.scalars().all())

    async def delete(self, id: int) -> bool:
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
        result = await self._session.execute(delete(Auteur).where(Auteur.identifiant == id))
        await self._session.commit()
        return result.rowcount > 0
