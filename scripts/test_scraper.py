#!/usr/bin/env python
"""
Test script for scraping and saving entities to the database.

Usage:
    uv run python scripts/test_scraper.py
    uv run python scripts/test_scraper.py --auteur-url "https://www.bedetheque.com/auteur-69-BD-Goscinny-Rene.html"
    
Note: Use full URLs from bedetheque.com to avoid redirect issues.
"""

import asyncio
import argparse
import logging
import sys
import os
import re

sys.path.append(os.getcwd())

from bs4 import BeautifulSoup
from bedetheque.http.session import BedethequeSession
from bedetheque.db.database import Database
from bedetheque.db.repositories.auteur import AuteurRepository
from bedetheque.scraper.auteur import AuteurScraper
from bedetheque.parsers.album import AlbumParser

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
        logger.info(f"  Nationalité: {auteur.nationalite or 'N/A'}")
        logger.info(f"  Naissance: {auteur.naissance or 'N/A'}")
        
        # Verify saved
        saved = await repo.get_by_id(auteur.identifiant)
        if saved:
            logger.info(f"✓ Verified in database: {saved.nom}")
        
        return auteur


async def test_scrape_serie_url(session: BedethequeSession, url: str):
    """
    Test scraping a series by URL.
    
    Note: Uses direct HTML parsing to avoid SQLAlchemy/Pydantic mismatch issue.
    """
    logger.info(f"=== Testing Serie Scraping ===")
    logger.info(f"URL: {url}")
    
    html = await session.fetch_page(url)
    soup = BeautifulSoup(html, "lxml")
    
    # Extract basic serie info directly
    title_tag = soup.find("title")
    titre = title_tag.get_text().split(" - ")[0].strip() if title_tag else "Unknown"
    
    # Extract ID
    og_url = soup.find("meta", property="og:url")
    serie_id = 0
    if og_url and og_url.get("content"):
        match = re.search(r"serie-(\d+)-", og_url["content"])
        if match:
            serie_id = int(match.group(1))
    
    logger.info(f"✓ Parsed Serie: {titre} (ID: {serie_id})")
    
    # Parse albums using AlbumParser
    album_parser = AlbumParser()
    albums = []
    album_list_ul = soup.select_one("ul.liste-albums")
    
    if album_list_ul:
        album_elements = album_list_ul.find_all("li", recursive=False)
        for el in album_elements[:5]:  # Limit to first 5 for test
            try:
                album = album_parser.parse_element(el, serie_id)
                albums.append(album)
            except Exception as e:
                logger.debug(f"Skipping album: {e}")
                continue
    
    logger.info(f"  Álbuns encontrados: {len(albums)}")
    
    # Show albums with authors
    for album in albums[:3]:
        logger.info(f"\n  Album: {album.numero or '?'}. {album.titre}")
        if album.scenario:
            names = [f"{a.prenom or ''} {a.nom}".strip() for a in album.scenario]
            logger.info(f"    Scénario: {', '.join(names)}")
        if album.dessin:
            names = [f"{a.prenom or ''} {a.nom}".strip() for a in album.dessin]
            logger.info(f"    Dessin: {', '.join(names)}")
        if album.couleurs:
            names = [f"{a.prenom or ''} {a.nom}".strip() for a in album.couleurs]
            logger.info(f"    Couleurs: {', '.join(names)}")
    
    return {"titre": titre, "id": serie_id, "albums": albums}


async def main():
    parser = argparse.ArgumentParser(description="Test scraper with database save")
    parser.add_argument("--serie-url", type=str, default=DEFAULT_SERIE_URL,
                        help="Serie URL to scrape")
    parser.add_argument("--auteur-url", type=str, default=None,
                        help="Auteur URL to scrape and save to database")
    args = parser.parse_args()
    
    db = Database()
    await db.init_schema()
    logger.info("✓ Database schema initialized")
    
    try:
        async with BedethequeSession() as session:
            if args.auteur_url:
                await test_scrape_auteur_url(session, db, args.auteur_url)
            
            result = await test_scrape_serie_url(session, args.serie_url)
            
            logger.info(f"\n✓ Scraping test completed!")
            logger.info(f"  Serie: {result['titre']} with {len(result['albums'])} albums parsed")
            
    except Exception as e:
        logger.error(f"Test failed: {e}")
        raise
    finally:
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())
