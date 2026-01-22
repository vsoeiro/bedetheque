"""
Scraper for author pages on bedetheque.com.
"""
from bedetheque.http import BedethequeSession
from bedetheque.schemas import AuteurSchema
from bedetheque.parsers import AuteurParser
from bedetheque.db.repositories.auteur import AuteurRepository

from .base import BaseScraper, SupportsGetById


class AuteurScraper(BaseScraper[AuteurSchema], SupportsGetById[AuteurSchema]):
    """
    Scraper for author pages on bedetheque.com.
    """

    BASE_URL = "https://www.bedetheque.com"

    def __init__(self, session: BedethequeSession, repo: AuteurRepository | None = None):
        super().__init__(session, AuteurParser())
        self._repo = repo

    async def get_by_id(self, id: int) -> AuteurSchema:
        """
        Fetch author by ID and save if repository is provided.

        Parameters
        ----------
        id : int
            The unique identifier of the author.

        Returns
        -------
        AuteurSchema
            The fetched and optionally persisted author data.
        """
        url = f"{self.BASE_URL}/auteur-{id}-BD-.html"
        schema = await self.scrape(url)
        if self._repo:
            # Create ORM model from schema for saving
            from bedetheque.models.auteur import Auteur
            auteur = Auteur(
                identifiant=schema.identifiant,
                nom=schema.nom,
                prenom=schema.prenom,
                naissance=schema.naissance,
                nationalite=schema.nationalite,
                biographie=schema.biographie,
                photo=schema.photo,
                url=schema.url
            )
            await self._repo.save(auteur)
        return schema

    async def get_by_url(self, url: str) -> AuteurSchema:
        """
        Fetch author by full URL and save if repository is provided.

        Parameters
        ----------
        url : str
            The full URL to the author's page.

        Returns
        -------
        AuteurSchema
            The fetched and optionally persisted author data.
        """
        schema = await self.scrape(url)
        if self._repo:
            from bedetheque.models.auteur import Auteur
            auteur = Auteur(
                identifiant=schema.identifiant,
                nom=schema.nom,
                prenom=schema.prenom,
                naissance=schema.naissance,
                nationalite=schema.nationalite,
                biographie=schema.biographie,
                photo=schema.photo,
                url=schema.url
            )
            await self._repo.save(auteur)
        return schema
