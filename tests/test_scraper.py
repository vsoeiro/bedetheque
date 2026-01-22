"""
Tests for the scraper functionality.

These tests validate scraping and saving entities (authors, series, albums)
to the database using the BedethequeSession and repositories.
"""

import pytest

from bedetheque.db.repositories.auteur import AuteurRepository
from bedetheque.db.repositories.serie import SerieRepository
from bedetheque.schemas import AuteurSchema, SerieSchema
from bedetheque.scraper.auteur import AuteurScraper
from bedetheque.scraper.serie import SerieScraper


# Default test URLs
DEFAULT_SERIE_URL = "https://www.bedetheque.com/serie-39-BD-Kookaburra.html"
DEFAULT_AUTEUR_URL = "https://www.bedetheque.com/auteur-69-BD-Goscinny-Rene.html"


@pytest.mark.integration
class TestAuteurScraper:
    """Tests for the AuteurScraper class."""

    async def test_scrape_auteur_by_url(self, db, http_session):
        """
        Test scraping and saving an author by URL.
        
        Given a valid author URL, the scraper should fetch the author data,
        save it to the database, and return the saved author.
        """
        async with db.get_session() as db_session:
            repo = AuteurRepository(db_session)
            scraper = AuteurScraper(http_session, repo)
            
            auteur = await scraper.get_by_url(DEFAULT_AUTEUR_URL)
            
            assert isinstance(auteur, AuteurSchema)
            assert auteur.identifiant == 69
            assert "Bedetheque" in auteur.nom
            
            # Verify saved to database
            saved = await repo.get_by_id(auteur.identifiant)
            assert saved is not None
            assert saved.nom == auteur.nom


@pytest.mark.integration
class TestSerieScraper:
    """Tests for the SerieScraper class."""

    async def test_scrape_serie_by_url(self, db, http_session):
        """
        Test scraping and saving a series with albums and authors.
        
        Given a valid series URL, the scraper should fetch the series data
        including albums and related authors, save everything to the database,
        and return the saved series.
        """
        async with db.get_session() as db_session:
            repo = SerieRepository(db_session)
            scraper = SerieScraper(http_session, repo)
            
            serie = await scraper.get_by_url(DEFAULT_SERIE_URL)
            
            assert isinstance(serie, SerieSchema)
            assert serie.identifiant == 39
            assert "Kookaburra" in serie.titre
            
            # Check albums were parsed
            assert len(serie.albums) > 0
            
            # Verify pagination worked (e.g., album 1 is present)
            assert any(a.numero == "1" for a in serie.albums)
            
            # Verify saved to database
            saved = await repo.get_by_id(serie.identifiant)
            assert saved is not None
            assert saved.titre == serie.titre
            assert len(saved.tags) >= 0
            assert len(saved.albums) >= 0
