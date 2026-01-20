#!/usr/bin/env python
"""
Test script for scraping and saving entities to the database.

Usage:
    uv run python scripts/test_scraper.py
    uv run python scripts/test_scraper.py --serie-url "https://www.bedetheque.com/serie-39-BD-Kookaburra.html"
    uv run python scripts/test_scraper.py --auteur-url "https://www.bedetheque.com/auteur-69-BD-Goscinny-Rene.html"
"""

import asyncio
import argparse
import logging
import sys
import os

sys.path.append(os.getcwd())

from bedetheque.http.session import BedethequeSession
from bedetheque.db.database import Database
from bedetheque.db.repositories.auteur import AuteurRepository
from bedetheque.db.repositories.serie import SerieRepository
from bedetheque.scraper.auteur import AuteurScraper
from bedetheque.scraper.serie import SerieScraper

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Default test URL
DEFAULT_SERIE_URL = "https://www.bedetheque.com/serie-39-BD-Kookaburra.html"


async def test_scrape_auteur_url(session: BedethequeSession, db: Database, url: str):
    """Test scraping and saving an author by URL."""
    logger.info(f"=== Testing Auteur Scraping ===")
    logger.info(f"URL: {url}")
    
    async with db.get_session() as db_session:
        repo = AuteurRepository(db_session)
        scraper = AuteurScraper(session, repo)
        
        auteur = await scraper.get_by_url(url)
        
        logger.info(f"✓ Scraped and saved: {auteur.prenom or ''} {auteur.nom}")
        logger.info(f"  ID: {auteur.identifiant}")
        
        # Verify saved
        saved = await repo.get_by_id(auteur.identifiant)
        if saved:
            logger.info(f"✓ Verified in database: {saved.nom}")
        
        return auteur


async def test_scrape_serie_url(session: BedethequeSession, db: Database, url: str):
    """Test scraping and saving a series with albums and authors."""
    logger.info(f"=== Testing Serie Scraping ===")
    logger.info(f"URL: {url}")
    
    async with db.get_session() as db_session:
        repo = SerieRepository(db_session)
        scraper = SerieScraper(session, repo)
        
        serie = await scraper.get_by_url(url)
        
        logger.info(f"✓ Scraped and saved: {serie.titre}")
        logger.info(f"  ID: {serie.identifiant}")
        logger.info(f"  Genre: {serie.genre}")
        
        # Verify saved - use freshly loaded object to access relationships
        saved = await repo.get_by_id(serie.identifiant)
        if saved:
            logger.info(f"✓ Verified in database: {saved.titre}")
            logger.info(f"  Tags in DB: {len(saved.tags)}")
            logger.info(f"  Albums in DB: {len(saved.albums)}")
        
        return saved


async def main():
    parser = argparse.ArgumentParser(description="Test scraper with database save")
    parser.add_argument("--serie-url", type=str, default=DEFAULT_SERIE_URL,
                        help="Serie URL to scrape and save")
    parser.add_argument("--auteur-url", type=str, default=None,
                        help="Auteur URL to scrape and save")
    args = parser.parse_args()
    
    db = Database()
    await db.init_schema()
    logger.info("✓ Database schema initialized")
    
    try:
        async with BedethequeSession() as session:
            if args.auteur_url:
                await test_scrape_auteur_url(session, db, args.auteur_url)
            
            await test_scrape_serie_url(session, db, args.serie_url)
            
            logger.info("\n✓ All tests completed!")
            
    except Exception as e:
        logger.error(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())
