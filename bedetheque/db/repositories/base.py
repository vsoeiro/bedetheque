from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional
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

    def __init__(self, session: AsyncSession):
        self._session = session

    @abstractmethod
    async def save(self, entity: T) -> None:
        """
        Save or update an entity.

        Parameters
        ----------
        entity : T
            The entity to save or update.
        """
        ...

    @abstractmethod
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
        ...

    @abstractmethod
    async def get_all(self) -> List[T]:
        """
        Get all entities.

        Returns
        -------
        List[T]
            List of all entities.
        """
        ...

    @abstractmethod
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
        ...
