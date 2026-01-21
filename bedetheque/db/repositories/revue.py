from typing import List, Optional
from sqlalchemy import select, insert, delete
from sqlalchemy.orm import selectinload
from bedetheque.models.revue import Revue, RevueIssue, revue_issue_images
from .base import BaseRepository


class RevueRepository(BaseRepository[Revue]):
    """
    SQLAlchemy repository for Revue entities.
    """
    model_class = Revue

    async def get_by_id(self, id: str) -> Optional[Revue]:
        """
        Fetch revue by its ID.

        Parameters
        ----------
        id : str
            The ID (slug) of the revue to fetch.

        Returns
        -------
        Optional[Revue]
            The revue if found, None otherwise.
        """
        stmt = select(Revue).where(Revue.id == id).options(selectinload(Revue.issues))
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_url(self, url: str) -> Optional[Revue]:
        """
        Fetch revue by its URL.

        Parameters
        ----------
        url : str
            The URL of the revue to fetch.

        Returns
        -------
        Optional[Revue]
            The revue if found, None otherwise.
        """
        stmt = select(Revue).where(Revue.url == url).options(selectinload(Revue.issues))
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self) -> List[Revue]:
        """
        Fetch all revues ordered by title.

        Returns
        -------
        List[Revue]
            List of all revues ordered alphabetically by title.
        """
        result = await self._session.execute(select(Revue).order_by(Revue.titre))
        return list(result.scalars().all())


class RevueIssueRepository(BaseRepository[RevueIssue]):
    """
    SQLAlchemy repository for RevueIssue entities.
    """
    model_class = RevueIssue

    async def get_by_revue(self, revue_id: str) -> List[RevueIssue]:
        """
        Fetch all issues for a given revue.

        Parameters
        ----------
        revue_id : str
            The ID (slug) of the parent revue.

        Returns
        -------
        List[RevueIssue]
            List of issues for the revue.
        """
        stmt = select(RevueIssue).where(RevueIssue.revue_id == revue_id).order_by(RevueIssue.identifiant)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_all(self) -> List[RevueIssue]:
        """
        Fetch all revue issues.

        Returns
        -------
        List[RevueIssue]
            List of all revue issues.
        """
        result = await self._session.execute(select(RevueIssue).order_by(RevueIssue.identifiant))
        return list(result.scalars().all())

    async def save_images(self, issue_id: int, images: List[str]) -> None:
        """
        Save additional images for a revue issue.

        Parameters
        ----------
        issue_id : int
            The ID of the revue issue.
        images : List[str]
            List of image URLs to save.
        """
        # Delete existing images first
        await self._session.execute(
            delete(revue_issue_images).where(
                revue_issue_images.c.revue_issue_id == issue_id
            )
        )
        
        # Insert new images
        if images:
            for image_url in images:
                await self._session.execute(
                    insert(revue_issue_images).values(
                        revue_issue_id=issue_id,
                        image_url=image_url
                    )
                )

    async def get_images(self, issue_id: int) -> List[str]:
        """
        Get additional images for a revue issue.

        Parameters
        ----------
        issue_id : int
            The ID of the revue issue.

        Returns
        -------
        List[str]
            List of image URLs.
        """
        stmt = select(revue_issue_images.c.image_url).where(
            revue_issue_images.c.revue_issue_id == issue_id
        )
        result = await self._session.execute(stmt)
        return [row[0] for row in result.fetchall()]
