from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):
    """Base repository interface for CRUD operations."""

    @abstractmethod
    def save(self, entity: T) -> None:
        """Save or update an entity."""
        ...

    @abstractmethod
    def get_by_id(self, id: int) -> T | None:
        """Get entity by ID."""
        ...

    @abstractmethod
    def get_all(self) -> list[T]:
        """Get all entities."""
        ...

    @abstractmethod
    def delete(self, id: int) -> bool:
        """Delete entity by ID. Returns True if deleted."""
        ...
