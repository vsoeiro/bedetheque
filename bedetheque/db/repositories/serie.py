from typing import List, Optional
from sqlalchemy import select, delete, insert
from sqlalchemy.orm import selectinload

from bedetheque.models.serie import Serie, Album, album_composants
from bedetheque.models.auteur import Auteur
from bedetheque.models.tag import Tag, serie_tags
from bedetheque.models.album_auteur import AlbumAuteur
from bedetheque.models.album_info import Info, album_infos
from bedetheque.models.album_info import Info, album_infos
from bedetheque.schemas import SerieSchema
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

    async def save_with_albums(self, schema: SerieSchema) -> Serie:
        """
        Save a serie with all its related data (tags, albums, authors, infos).
        
        Parameters
        ----------
        schema : SerieSchema
            The Pydantic schema containing serie data, albums, and authors.
            
        Returns
        -------
        Serie
            The saved serie entity (ORM model).
        """
        # 1. Convert Schema to ORM Model for Serie
        serie = Serie(
            identifiant=schema.identifiant,
            titre=schema.titre,
            genre=schema.genre,
            origine=schema.origine,
            langue=schema.langue,
            statut=schema.statut,
            resume=schema.resume,
            couverture=schema.couverture,
            url=schema.url
        )
        
        merged_serie = await self._session.merge(serie)
        await self._session.flush()
        serie_id = merged_serie.identifiant
        
        # 2. Handle tags
        await self._session.execute(
            delete(serie_tags).where(serie_tags.c.serie_identifiant == serie_id)
        )
        
        for tag_name in schema.tag_names:
            tag = await self._get_or_create_tag(tag_name)
            await self._session.execute(
                insert(serie_tags).values(serie_identifiant=serie_id, tag_identifiant=tag.identifiant)
            )
        
        # 3. Save albums
        album_composants_to_save = []
        
        for album_schema in schema.albums:
            # Convert AlbumSchema to Album ORM
            album = Album(
                identifiant=album_schema.identifiant,
                identifiant_serie=serie_id,
                titre=album_schema.titre,
                numero=album_schema.numero,
                depot_legal=album_schema.depot_legal,
                achev_impr=album_schema.achev_impr,
                estimation=album_schema.estimation,
                editeur=album_schema.editeur,
                format=album_schema.format,
                isbn=album_schema.isbn,
                planches=album_schema.planches,
                poids=album_schema.poids,
                cycle=album_schema.cycle,
                info_edition=album_schema.info_edition,
                cree_le=album_schema.cree_le,
                modifie_le=album_schema.modifie_le,
                collection=album_schema.collection,
                couverture=album_schema.couverture
            )
            
            merged_album = await self._session.merge(album)
            await self._session.flush()
            album_id = merged_album.identifiant
            
            # Clear existing authors
            await self._session.execute(
                delete(AlbumAuteur).where(AlbumAuteur.album_id == album_id)
            )
            
            # Handle authors
            for role, author_schemas in album_schema.auteurs_by_role.items():
                for author_schema in author_schemas:
                    author = Auteur(
                        identifiant=author_schema.identifiant,
                        nom=author_schema.nom,
                        prenom=author_schema.prenom,
                        url=author_schema.url,
                        # naive conversion, ideally handle birth info/bio if available or merge strictly
                    )
                    
                    await self._session.merge(author)
                    await self._session.flush()
                    
                    self._session.add(AlbumAuteur(
                        album_id=album_id,
                        auteur_id=author.identifiant,
                        role=role
                    ))
            
            # Handle infos
            await self._session.execute(
                delete(album_infos).where(album_infos.c.album_identifiant == album_id)
            )
            
            for info_name in album_schema.info_strings:
                info = await self._get_or_create_info(info_name)
                await self._session.execute(
                    insert(album_infos).values(album_identifiant=album_id, info_identifiant=info.identifiant)
                )
            
            if album_schema.composants_ids:
                album_composants_to_save.append((album_id, album_schema.composants_ids))
        
        # 4. Handle album composants
        for integral_id, composant_ids in album_composants_to_save:
            await self._session.execute(
                delete(album_composants).where(album_composants.c.integral_id == integral_id)
            )
            for composant_id in composant_ids:
                try:
                    async with self._session.begin_nested():
                        await self._session.execute(
                            insert(album_composants).values(integral_id=integral_id, album_id=composant_id)
                        )
                except Exception:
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
