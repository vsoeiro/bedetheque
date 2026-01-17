from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):
    """
    Base repository interface for CRUD operations.

    Generic abstract class defining the standard interface for
    data persistence operations.
    """

    @abstractmethod
    def save(self, entity: T) -> None:
        """
        Save or update an entity.

        Parameters
        ----------
        entity : T
            The entity to save or update.
        """
        ...

    @abstractmethod
    def get_by_id(self, id: int) -> T | None:
        """
        Get entity by ID.

        Parameters
        ----------
        id : int
            The unique identifier of the entity.

        Returns
        -------
        T or None
            The entity if found, None otherwise.
        """
        ...

    @abstractmethod
    def get_all(self) -> list[T]:
        """
        Get all entities.

        Returns
        -------
        list[T]
            List of all entities.
        """
        ...

    @abstractmethod
    def delete(self, id: int) -> bool:
        """
        Delete entity by ID.

        Parameters
        ----------
        id : int
            The unique identifier of the entity to delete.

        Returns
        -------
        bool
            True if the entity was deleted, False otherwise.
        """
        ...
