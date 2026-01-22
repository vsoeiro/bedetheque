from typing import List, Optional
from sqlalchemy import select, delete, insert
from sqlalchemy.orm import selectinload

from bedetheque.models.serie import Serie, Album, album_composants
from bedetheque.models.auteur import Auteur
from bedetheque.models.tag import Tag, serie_tags
from bedetheque.models.album_auteur import AlbumAuteur
from bedetheque.models.album_info import Info, album_infos
from bedetheque.parsers.serie import ParsedSerieData
from .base import BaseRepository


class SerieRepository(BaseRepository[Serie]):
    """
    SQLAlchemy repository for Serie entities.
    
    Handles persistence of Serie with related albums, authors, tags, and infos.
    """
    model_class = Serie

    async def get_by_id(self, id: int) -> Optional[Serie]:
        """
        Get series by ID, including its albums and tags.

        Parameters
        ----------
        id : int
            The unique identifier of the series.

        Returns
        -------
        Optional[Serie]
            The series if found with eager-loaded albums and tags, None otherwise.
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
        Get all series ordered by title.

        Returns
        -------
        List[Serie]
            List of all series ordered alphabetically by title.
        """
        result = await self._session.execute(select(Serie).order_by(Serie.titre))
        return list(result.scalars().all())

    async def save_with_albums(self, parsed_data: ParsedSerieData) -> Serie:
        """
        Save a serie with all its related data (tags, albums, authors, infos).
        
        Parameters
        ----------
        parsed_data : ParsedSerieData
            The parsed data containing serie, tag names, and albums with authors and infos.
            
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
            delete(serie_tags).where(serie_tags.c.serie_identifiant == serie_id)
        )
        
        # Add new tag associations
        for tag_name in parsed_data.tag_names:
            tag = await self._get_or_create_tag(tag_name)
            await self._session.execute(
                insert(serie_tags).values(serie_identifiant=serie_id, tag_identifiant=tag.identifiant)
            )
        
        # 3. Save albums with their authors, infos, and composants
        # First pass: save all albums
        album_composants_to_save = []  # Store (integral_id, composant_ids) for second pass
        for album, auteurs_by_role, info_names, composants_ids in parsed_data.albums:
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
            
            # Handle info associations
            await self._session.execute(
                delete(album_infos).where(album_infos.c.album_identifiant == album_id)
            )
            
            for info_name in info_names:
                info = await self._get_or_create_info(info_name)
                await self._session.execute(
                    insert(album_infos).values(album_identifiant=album_id, info_identifiant=info.identifiant)
                )
            
            # Store composants for second pass (after all albums are saved)
            if composants_ids:
                album_composants_to_save.append((album_id, composants_ids))
        
        # Second pass: save album_composants associations after all albums exist
        for integral_id, composant_ids in album_composants_to_save:
            # Clear existing composants
            await self._session.execute(
                delete(album_composants).where(album_composants.c.integral_id == integral_id)
            )
            # Add new composants
            for composant_id in composant_ids:
                try:
                    await self._session.execute(
                        insert(album_composants).values(integral_id=integral_id, album_id=composant_id)
                    )
                except Exception:
                    # Skip if component album doesn't exist
                    pass
        
        await self._session.commit()
        return merged_serie

    async def _get_or_create_tag(self, tag_name: str) -> Tag:
        """Get existing tag or create new one."""
        stmt = select(Tag).where(Tag.nom == tag_name)
        result = await self._session.execute(stmt)
        tag = result.scalar_one_or_none()
        
        if not tag:
            tag = Tag(nom=tag_name)
            self._session.add(tag)
            await self._session.flush()
        
        return tag

    async def _get_or_create_info(self, info_name: str) -> Info:
        """Get existing info or create new one."""
        stmt = select(Info).where(Info.nom == info_name)
        result = await self._session.execute(stmt)
        info = result.scalar_one_or_none()
        
        if not info:
            info = Info(nom=info_name)
            self._session.add(info)
            await self._session.flush()
        
        return info
