from abc import ABC
from typing import Generic, TypeVar, List, Optional, Type
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):
    """
    Base repository interface for asynchronous CRUD operations using SQLAlchemy.

    Parameters
    ----------
    session : AsyncSession
        The SQLAlchemy asynchronous session.
    """

    model_class: Type[T] = None

    def __init__(self, session: AsyncSession):
        self._session = session

    async def save(self, entity: T) -> None:
        """
        Save or update an entity (upsert).

        Parameters
        ----------
        entity : T
            The entity to save or update.
        """
        await self._session.merge(entity)
        await self._session.commit()

    async def get_by_id(self, id: int | str) -> Optional[T]:
        """
        Get entity by ID.

        Parameters
        ----------
        id : int or str
            The unique identifier of the entity.

        Returns
        -------
        Optional[T]
            The entity if found, None otherwise.
        """
        if self.model_class is None:
            raise NotImplementedError("model_class must be defined in subclass")
        
        # Primary key might not be named 'identifiant' in all models, 
        # but for this project it seems standard. 
        # However, session.get is safer if we know the PK.
        return await self._session.get(self.model_class, id)

    async def get_all(self) -> List[T]:
        """
        Get all entities.

        Returns
        -------
        List[T]
            List of all entities.
        """
        if self.model_class is None:
            raise NotImplementedError("model_class must be defined in subclass")
            
        stmt = select(self.model_class)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def delete(self, id: int | str) -> bool:
        """
        Delete entity by ID.

        Parameters
        ----------
        id : int or str
            The unique identifier of the entity to delete.

        Returns
        -------
        bool
            True if the entity was deleted, False otherwise.
        """
        if self.model_class is None:
            raise NotImplementedError("model_class must be defined in subclass")

        # We need to find the PK column. Assuming 'identifiant' or similar.
        # Most models here use 'identifiant'.
        # For a truly generic approach, we'd use inspect(self.model_class).primary_key
        # But let's stick to what's used in the project or use session.get + delete.
        
        entity = await self.get_by_id(id)
        if entity:
            await self._session.delete(entity)
            await self._session.commit()
            return True
        return False

