from typing import List, Optional
from sqlalchemy import select, delete, insert
from sqlalchemy.orm import selectinload

from bedetheque.models.serie import Serie, Album
from bedetheque.models.auteur import Auteur
from bedetheque.models.tag import Tag, serie_tags
from bedetheque.models.album_auteur import AlbumAuteur
from bedetheque.parsers.serie import ParsedSerieData
from .base import BaseRepository


class SerieRepository(BaseRepository[Serie]):
    """
    SQLAlchemy repository for Serie entities.
    
    Handles persistence of Serie with related albums, authors, and tags.
    """
    model_class = Serie

    async def get_by_id(self, id: int) -> Optional[Serie]:
        """
        Get serie by ID, including its albums and tags.
        """
        stmt = (
            select(Serie)
            .where(Serie.identifiant == id)
            .options(selectinload(Serie.albums), selectinload(Serie.tags))
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self) -> List[Serie]:
        """
        Get all series.
        """
        result = await self._session.execute(select(Serie).order_by(Serie.titre))
        return list(result.scalars().all())

    async def save_with_albums(self, parsed_data: ParsedSerieData) -> Serie:
        """
        Save a serie with all its related data (tags, albums, authors).
        
        Parameters
        ----------
        parsed_data : ParsedSerieData
            The parsed data containing serie, tag names, and albums with authors.
            
        Returns
        -------
        Serie
            The saved serie entity.
        """
        serie = parsed_data.serie
        
        # 1. Save the serie first
        merged_serie = await self._session.merge(serie)
        await self._session.flush()
        serie_id = merged_serie.identifiant
        
        # 2. Handle tags using direct SQL (avoid lazy loading)
        # Delete existing tag associations
        await self._session.execute(
            delete(serie_tags).where(serie_tags.c.serie_id == serie_id)
        )
        
        # Add new tag associations
        for tag_name in parsed_data.tag_names:
            tag = await self._get_or_create_tag(tag_name)
            await self._session.execute(
                insert(serie_tags).values(serie_id=serie_id, tag_id=tag.id)
            )
        
        # 3. Save albums with their authors
        for album, auteurs_by_role in parsed_data.albums:
            # Ensure album has correct serie ID
            album.identifiant_serie = serie_id
            
            # Merge album
            merged_album = await self._session.merge(album)
            await self._session.flush()
            album_id = merged_album.identifiant
            
            # Clear existing author associations for this album
            await self._session.execute(
                delete(AlbumAuteur).where(AlbumAuteur.album_id == album_id)
            )
            
            # Add new author associations
            for role, auteurs in auteurs_by_role.items():
                for auteur in auteurs:
                    # Merge auteur to ensure it exists
                    await self._session.merge(auteur)
                    await self._session.flush()
                    
                    # Create association
                    assoc = AlbumAuteur(
                        album_id=album_id,
                        auteur_id=auteur.identifiant,
                        role=role
                    )
                    self._session.add(assoc)
        
        await self._session.commit()
        return merged_serie

    async def _get_or_create_tag(self, tag_name: str) -> Tag:
        """Get existing tag or create new one."""
        stmt = select(Tag).where(Tag.nome == tag_name)
        result = await self._session.execute(stmt)
        tag = result.scalar_one_or_none()
        
        if not tag:
            tag = Tag(nome=tag_name)
            self._session.add(tag)
            await self._session.flush()
        
        return tag
