from sqlalchemy import select
from typing import List, Dict

from bedetheque.models.serie import Album
from bedetheque.models.album_auteur import AlbumAuteur
from bedetheque.models.auteur import Auteur
from .base import BaseRepository


class AlbumRepository(BaseRepository[Album]):
    """
    Repository for managing Album entities.
    """
    model_class = Album

    async def get_by_serie_id(self, serie_id: int) -> List[Album]:
        """
        Fetch all albums for a given series ID.

        Parameters
        ----------
        serie_id : int
            The ID of the series.

        Returns
        -------
        List[Album]
            List of albums belonging to the series.
        """
        stmt = select(Album).where(Album.identifiant_serie == serie_id).order_by(Album.numero)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def save_with_auteurs(
        self,
        album: Album,
        auteurs_by_role: Dict[str, List[Auteur]]
    ) -> Album:
        """
        Save an album with its author associations.

        Parameters
        ----------
        album : Album
            The album entity to save.
        auteurs_by_role : Dict[str, List[Auteur]]
            Dictionary mapping role names (scenario, dessin, couleurs, lettrage)
            to lists of Auteur objects.

        Returns
        -------
        Album
            The saved album.
        """
        # Save or update the album
        merged_album = await self._session.merge(album)
        await self._session.flush()

        # Clear existing associations for this album
        existing = await self._session.execute(
            select(AlbumAuteur).where(AlbumAuteur.album_id == merged_album.identifiant)
        )
        for assoc in existing.scalars().all():
            await self._session.delete(assoc)

        # Add new associations
        for role, auteurs in auteurs_by_role.items():
            if auteurs:
                for auteur in auteurs:
                    # Ensure auteur exists
                    await self._session.merge(auteur)
                    assoc = AlbumAuteur(
                        album_id=merged_album.identifiant,
                        auteur_id=auteur.identifiant,
                        role=role
                    )
                    self._session.add(assoc)

        await self._session.commit()
        return merged_album
